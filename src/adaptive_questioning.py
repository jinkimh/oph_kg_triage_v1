"""Adaptive Questioning (AQ) 엔진 — 세션/질문 선택/가설 전환."""
from __future__ import annotations

import math
import threading
import uuid
from datetime import datetime
from typing import Optional

import yaml

from .case_manager import persist_case
from .config import (
    AQ_DELTA_STOP,
    AQ_LOW_INFO_THRESHOLD,
    AQ_MAX_Q,
    AQ_MIN_REFINEMENT_Q,
    AQ_MIN_SINGLE_SYMPTOM_Q,
    AQ_P_STOP,
    AQ_SWITCH_NO_COUNT,
    AQ_TAU,
    AQ_TAU_DIFF,
    DATA_DIR,
    LEXICON_PATH,
)
from .models import (
    AQAnswerLog,
    AQAnswerRequest,
    AQAnswerResponse,
    AQAnswerValue,
    AQFinalizeResponse,
    AQHypothesisChange,
    AQQuestionModel,
    AQSessionResponse,
    AQSnapshot,
    AQStartRequest,
    AQStartResponse,
    FinalTriage,
    ObservationModel,
    RankingItem,
    SafetyGateResponseItem,
    SafetyGateResult,
)
from .ranker import rank
from .safety_gate import TRIAGE_ORDER, get_questions_for_clusters, process_responses
from .patient_summary import summarize_patient_statement

TRIAGE_LABELS = {
    "ER_NOW": "즉시 응급실",
    "SAME_DAY": "당일 진료",
    "URGENT": "긴급",
    "ROUTINE": "일반",
    "SELF_CARE": "자가관리",
}


def disease_key(item: RankingItem) -> str:
    return item.disease_uri or item.disease


def ranking_probabilities(ranking: list[RankingItem], tau: float = AQ_TAU) -> dict[str, float]:
    """랭킹 점수를 softmax 확률로 변환."""
    if not ranking:
        return {}
    if len(ranking) == 1:
        return {disease_key(ranking[0]): 1.0}
    scores = [float(r.score) for r in ranking]
    max_score = max(scores)
    den = 0.0
    exp_scores: list[float] = []
    tau = tau if tau > 1e-9 else 1.0
    for s in scores:
        v = math.exp((s - max_score) / tau)
        exp_scores.append(v)
        den += v
    den = den or 1.0
    return {disease_key(r): exp_scores[i] / den for i, r in enumerate(ranking)}


def ranking_top_metrics(ranking: list[RankingItem]) -> tuple[float, float, float]:
    probs = ranking_probabilities(ranking)
    if not ranking:
        return 0.0, 0.0, 0.0
    top1 = probs.get(disease_key(ranking[0]), 0.0)
    top2 = probs.get(disease_key(ranking[1]), 0.0) if len(ranking) > 1 else 0.0
    return top1, top2, top1 - top2


def choose_hypothesis(
    previous_key: Optional[str],
    ranking: list[RankingItem],
    answers: list[AQAnswerLog],
    switch_no_count: int = AQ_SWITCH_NO_COUNT,
) -> tuple[Optional[str], bool, Optional[str]]:
    """현재 가설 질환 결정. top1_nonoverlap_support 불일치 누적 시 top2/top3로 전환."""
    if not ranking:
        return previous_key, False, None
    current_top = disease_key(ranking[0])
    if previous_key is None:
        return current_top, False, None

    no_count = 0
    for log in reversed(answers):
        if log.strategy != "top1_nonoverlap_support":
            break
        if previous_key not in log.target_diseases:
            break
        if log.answer == AQAnswerValue.no:
            no_count += 1
            continue
        break

    if no_count >= max(1, switch_no_count):
        for cand in ranking[1:3]:
            cand_key = disease_key(cand)
            if cand_key and cand_key != previous_key:
                return cand_key, True, "top1_nonoverlap_support_no_threshold"

    if current_top != previous_key:
        return current_top, True, "ranking_reordered"

    return previous_key, False, None


def apply_question_answer(
    observations_by_entity: dict[str, ObservationModel],
    question: AQQuestionModel,
    answer: AQAnswerValue,
    lexicon: dict,
) -> None:
    """질문 답변을 Observation 상태에 반영."""
    if not question.target_findings:
        return

    for finding in question.target_findings:
        if answer == AQAnswerValue.unknown:
            status = "unknown"
        elif answer == AQAnswerValue.yes:
            status = question.expected_status
        else:
            status = "absent" if question.expected_status == "present" else "present"

        if finding in observations_by_entity:
            obs = observations_by_entity[finding]
            obs.status = status
            obs.source_text = f"[AQ] {question.text}"
            continue

        info = lexicon.get(finding, {})
        observations_by_entity[finding] = ObservationModel(
            entity=finding,
            entity_uri=f"http://example.org/oph#{finding}",
            label_ko=info.get("label_ko"),
            label_en=info.get("label_en"),
            status=status,
            confidence=0.95,
            source_text=f"[AQ] {question.text}",
        )


def _sanitize(v: str) -> str:
    out = []
    for ch in v:
        if ch.isalnum() or ch in ("_", "-"):
            out.append(ch)
        else:
            out.append("_")
    return "".join(out)


def _status_of(entity: str, observations_by_entity: dict[str, ObservationModel]) -> str:
    obs = observations_by_entity.get(entity)
    return obs.status if obs else "not_observed"


def _finding_label(entity: str, lexicon: dict) -> str:
    return lexicon.get(entity, {}).get("label_ko") or entity


def _finding_axis(entity: str, lexicon: dict) -> str:
    info = lexicon.get(entity, {})
    axis = info.get("parent") or info.get("category")
    if axis:
        return str(axis)
    e = entity.lower()
    if "pain" in e:
        return "Pain"
    if "blur" in e or "vision" in e or "scotom" in e:
        return "VisualSymptom"
    if "float" in e or "flash" in e or "curtain" in e:
        return "RetinalSymptom"
    if "glare" in e or "halo" in e or "ghost" in e:
        return "OpticalSymptom"
    return "Other"


def _observed_info_count(observations: list[ObservationModel]) -> int:
    return sum(1 for o in observations if o.status in {"present", "absent", "unknown"})


def _preferred_axes_from_observations(observations: list[ObservationModel], lexicon: dict) -> set[str]:
    axes: set[str] = set()
    for obs in observations:
        if obs.status not in {"present", "absent", "unknown"}:
            continue
        axes.add(_finding_axis(obs.entity, lexicon))
    return axes


def _clamp_float(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _clamp_int(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def _resolve_sensitivity(req: AQStartRequest) -> dict[str, float | int | str]:
    profile = req.sensitivity_profile or "balanced"
    profiles = {
        "aggressive": {
            "p_stop": 0.70,
            "delta_stop": 0.16,
            "low_info_threshold": 1,
            "min_refinement_q": 1,
        },
        "balanced": {
            "p_stop": AQ_P_STOP,
            "delta_stop": AQ_DELTA_STOP,
            "low_info_threshold": AQ_LOW_INFO_THRESHOLD,
            "min_refinement_q": AQ_MIN_REFINEMENT_Q,
        },
        "conservative": {
            "p_stop": 0.85,
            "delta_stop": 0.30,
            "low_info_threshold": max(AQ_LOW_INFO_THRESHOLD, 3),
            "min_refinement_q": max(AQ_MIN_REFINEMENT_Q, 3),
        },
    }
    base = profiles.get(profile, profiles["balanced"])
    p_stop = float(req.p_stop) if req.p_stop is not None else float(base["p_stop"])
    delta_stop = float(req.delta_stop) if req.delta_stop is not None else float(base["delta_stop"])
    low_info_threshold = int(req.low_info_threshold) if req.low_info_threshold is not None else int(base["low_info_threshold"])
    min_refinement_q = int(req.min_refinement_q) if req.min_refinement_q is not None else int(base["min_refinement_q"])
    return {
        "profile": profile,
        "p_stop": _clamp_float(p_stop, 0.50, 0.99),
        "delta_stop": _clamp_float(delta_stop, 0.01, 0.95),
        "low_info_threshold": _clamp_int(low_info_threshold, 1, 10),
        "min_refinement_q": _clamp_int(min_refinement_q, 0, 12),
    }


def _pair_key(disease_a: str, disease_b: str) -> str:
    a, b = sorted([disease_a, disease_b])
    return f"{a}|{b}"


def _expected_status_from_polarity(polarity: Optional[str]) -> str:
    if polarity in {"required_absent", "negative"}:
        return "absent"
    return "present"


def _best_finding_weight(contributions, finding: str) -> tuple[float, Optional[str]]:
    best = None
    for c in contributions:
        if c.finding != finding:
            continue
        if best is None or abs(float(c.weight)) > abs(float(best.weight)):
            best = c
    if best is None:
        return 0.0, None
    return float(best.weight), best.polarity


def classify_evidence_mode(ranking: list[RankingItem], observations: list[ObservationModel]) -> str:
    """
    초기/라운드 증세를 top1/top2 기준으로 분류한다.
    - convergent_evidence: 증세 지지가 top1으로 수렴
    - divergent_evidence: 증세 지지가 top1/top2로 분기
    """
    if len(ranking) < 2:
        return "convergent_evidence"

    obs_list = [o for o in observations if o.status in {"present", "absent"}]
    if len(obs_list) < 2:
        return "convergent_evidence"

    top1 = ranking[0]
    top2 = ranking[1]
    top1_key = disease_key(top1)
    top2_key = disease_key(top2)
    votes = {top1_key: 0, top2_key: 0}

    for obs in obs_list:
        w1, p1 = _best_finding_weight(top1.contributions, obs.entity)
        w2, p2 = _best_finding_weight(top2.contributions, obs.entity)
        if w1 == 0.0 and w2 == 0.0:
            continue

        # 각 질환이 해당 관찰을 얼마나 지지하는지 계산.
        s1 = 0.0
        s2 = 0.0
        if obs.status == "present":
            if _expected_status_from_polarity(p1) == "present":
                s1 = abs(w1)
            if _expected_status_from_polarity(p2) == "present":
                s2 = abs(w2)
        elif obs.status == "absent":
            if _expected_status_from_polarity(p1) == "absent":
                s1 = abs(w1)
            if _expected_status_from_polarity(p2) == "absent":
                s2 = abs(w2)

        if s1 > s2 and s1 > 0:
            votes[top1_key] += 1
        elif s2 > s1 and s2 > 0:
            votes[top2_key] += 1

    if votes[top1_key] >= 1 and votes[top2_key] >= 1:
        return "divergent_evidence"
    return "convergent_evidence"


def _build_safety_candidates(active_clusters: list[str], asked_q_ids: set[str]) -> list[tuple[float, AQQuestionModel]]:
    out: list[tuple[float, AQQuestionModel]] = []
    for cluster in get_questions_for_clusters(active_clusters):
        routing = cluster.routing_if_any_yes or "ROUTINE"
        urgency = 100.0 - TRIAGE_ORDER.get(routing, 99) * 10.0
        for q in cluster.questions:
            if q.q_id in asked_q_ids:
                continue
            target_d = []
            for d in q.if_yes_risk:
                if d.get("name_ko"):
                    target_d.append(d["name_ko"])
            out.append(
                (
                    urgency,
                    AQQuestionModel(
                        q_id=q.q_id,
                        text=q.text,
                        strategy="safety_gate",
                        selection_reason="safety_gate",
                        target_diseases=target_d,
                        target_findings=[],
                        expected_status="present",
                    ),
                )
            )
    return out


def _build_top1_support_candidates(
    ranking: list[RankingItem],
    hypothesis_key: Optional[str],
    asked_q_ids: set[str],
    observations_by_entity: dict[str, ObservationModel],
    lexicon: dict,
    evidence_mode: str,
    preferred_axes: Optional[set[str]] = None,
) -> list[tuple[float, AQQuestionModel]]:
    if not ranking:
        return []
    top_item = None
    if hypothesis_key:
        for it in ranking:
            if disease_key(it) == hypothesis_key:
                top_item = it
                break
    if top_item is None:
        top_item = ranking[0]

    candidates: list[tuple[float, AQQuestionModel]] = []
    for c in sorted(top_item.contributions, key=lambda x: abs(x.weight), reverse=True):
        finding = c.finding
        if not finding:
            continue
        # 비중복 질문: 이미 관찰된 finding은 재질문하지 않음.
        if _status_of(finding, observations_by_entity) != "not_observed":
            continue
        expected = _expected_status_from_polarity(c.polarity)
        q_id = f"AQ_top1_{_sanitize(disease_key(top_item))}_{_sanitize(finding)}_{expected}"
        if q_id in asked_q_ids:
            continue
        axis = _finding_axis(finding, lexicon)
        label = _finding_label(finding, lexicon)
        text = f"`{label}` 증상이 있나요?" if expected == "present" else f"`{label}` 증상은 없나요?"
        axis_boost = 5.0 if preferred_axes and axis in preferred_axes else 0.0
        candidates.append(
            (
                abs(float(c.weight)) + 20.0 + axis_boost,
                AQQuestionModel(
                    q_id=q_id,
                    text=text,
                    strategy="top1_nonoverlap_support",
                    evidence_mode=evidence_mode,
                    selection_reason="top1_nonoverlap_support",
                    target_diseases=[disease_key(top_item)],
                    target_disease_pair=[],
                    target_findings=[finding],
                    finding_axis=axis,
                    expected_status=expected,
                ),
            )
        )
    return candidates


def _build_disambiguation_candidates(
    ranking: list[RankingItem],
    hypothesis_key: Optional[str],
    asked_q_ids: set[str],
    observations_by_entity: dict[str, ObservationModel],
    lexicon: dict,
    evidence_mode: str,
    tau_diff: float,
    avoid_axis_by_pair: Optional[dict[str, str]] = None,
    preferred_axes: Optional[set[str]] = None,
) -> list[tuple[float, AQQuestionModel]]:
    if len(ranking) < 2:
        return []

    top_item = None
    if hypothesis_key:
        for it in ranking:
            if disease_key(it) == hypothesis_key:
                top_item = it
                break
    if top_item is None:
        top_item = ranking[0]
    comp_item = ranking[1] if ranking[1] != top_item else (ranking[2] if len(ranking) > 2 else None)
    if comp_item is None:
        return []

    pair = [disease_key(top_item), disease_key(comp_item)]
    pair_key = _pair_key(pair[0], pair[1])
    avoid_axis = (avoid_axis_by_pair or {}).get(pair_key)

    top_findings = {c.finding for c in top_item.contributions if c.finding}
    comp_findings = {c.finding for c in comp_item.contributions if c.finding}
    candidates: list[tuple[float, AQQuestionModel]] = []
    for finding in top_findings | comp_findings:
        if not finding:
            continue
        # 비중복 질문: 이미 관찰된 finding은 재질문하지 않음.
        if _status_of(finding, observations_by_entity) != "not_observed":
            continue

        w1, p1 = _best_finding_weight(top_item.contributions, finding)
        w2, p2 = _best_finding_weight(comp_item.contributions, finding)
        diff = abs(w1 - w2)
        if diff < max(0.0, tau_diff):
            continue
        # top1 가설 관점 expected status 설정.
        if w1 >= w2:
            expected = _expected_status_from_polarity(p1)
        else:
            # top2가 강한 finding이면 top1 지지 여부 확인을 위해 반대 상태를 질문
            expected = "absent" if _expected_status_from_polarity(p2) == "present" else "present"

        axis = _finding_axis(finding, lexicon)
        if avoid_axis and axis == avoid_axis:
            continue
        q_id = f"AQ_dis_{_sanitize(disease_key(top_item))}_{_sanitize(disease_key(comp_item))}_{_sanitize(finding)}_{expected}"
        if q_id in asked_q_ids:
            continue
        label = _finding_label(finding, lexicon)
        if expected == "present":
            text = f"`{label}` 증상이 있나요? ({top_item.disease} vs {comp_item.disease} 감별)"
        else:
            text = f"`{label}` 증상은 없나요? ({top_item.disease} vs {comp_item.disease} 감별)"
        axis_boost = 5.0 if preferred_axes and axis in preferred_axes else 0.0
        candidates.append(
            (
                diff + 10.0 + axis_boost,
                AQQuestionModel(
                    q_id=q_id,
                    text=text,
                    strategy="pairwise_nonoverlap_disambiguation",
                    evidence_mode=evidence_mode,
                    selection_reason="pairwise_nonoverlap_disambiguation",
                    target_diseases=pair,
                    target_disease_pair=pair,
                    target_findings=[finding],
                    finding_axis=axis,
                    expected_status=expected,
                ),
            )
        )
    return candidates


def _build_single_symptom_fallback_candidates(
    asked_q_ids: set[str],
    observations_by_entity: dict[str, ObservationModel],
    lexicon: dict,
    evidence_mode: str,
) -> list[tuple[float, AQQuestionModel]]:
    observed = [o for o in observations_by_entity.values() if o.status in {"present", "absent", "unknown"}]
    if len(observed) != 1:
        return []

    seed = observed[0].entity
    seed_axis = _finding_axis(seed, lexicon)
    axis_plan: dict[str, list[str]] = {
        "OpticalSymptom": ["Halo", "Blur", "NightWorse", "PainSevere", "NauseaVom"],
        "RetinalSymptom": ["Curtain", "Flashes", "Floaters", "Blur", "PainSevere"],
        "Pain": ["PainSevere", "Redness", "Photophobia", "Discharge", "Blur"],
        "VisualSymptom": ["Blur", "Halo", "PainSevere", "NauseaVom", "Curtain"],
    }
    default_plan = ["PainSevere", "Curtain", "Blur", "NauseaVom", "Redness", "Photophobia", "Halo"]
    plan = axis_plan.get(seed_axis, default_plan)

    candidates: list[tuple[float, AQQuestionModel]] = []
    for idx, finding in enumerate(plan):
        if finding == seed:
            continue
        if finding not in lexicon:
            continue
        if _status_of(finding, observations_by_entity) != "not_observed":
            continue

        q_id = f"AQ_single_refine_{_sanitize(seed)}_{_sanitize(finding)}"
        if q_id in asked_q_ids:
            continue
        label = _finding_label(finding, lexicon)
        axis = _finding_axis(finding, lexicon)
        axis_bonus = 3.0 if axis == seed_axis else 0.0
        priority = 40.0 - float(idx) + axis_bonus
        candidates.append(
            (
                priority,
                AQQuestionModel(
                    q_id=q_id,
                    text=f"`{label}` 증상이 있나요? (단독 증세 세분화)",
                    strategy="single_symptom_refinement",
                    evidence_mode=evidence_mode,
                    selection_reason="single_symptom_refinement",
                    target_diseases=[],
                    target_disease_pair=[],
                    target_findings=[finding],
                    finding_axis=axis,
                    expected_status="present",
                ),
            )
        )
    return candidates


def pick_next_question(
    ranking: list[RankingItem],
    hypothesis_key: Optional[str],
    asked_q_ids: set[str],
    observations_by_entity: dict[str, ObservationModel],
    active_clusters: list[str],
    lexicon: dict,
    evidence_mode: str,
    avoid_axis_by_pair: Optional[dict[str, str]] = None,
    tau_diff: float = AQ_TAU_DIFF,
    include_safety: bool = True,
    preferred_axes: Optional[set[str]] = None,
    single_symptom_mode: bool = False,
) -> Optional[AQQuestionModel]:
    """다음 질문 1개 선택."""
    if include_safety:
        safety_candidates = _build_safety_candidates(active_clusters, asked_q_ids)
        if safety_candidates:
            safety_candidates.sort(key=lambda x: x[0], reverse=True)
            q = safety_candidates[0][1]
            if not q.evidence_mode:
                q.evidence_mode = evidence_mode
            return q

    support_candidates = _build_top1_support_candidates(
        ranking=ranking,
        hypothesis_key=hypothesis_key,
        asked_q_ids=asked_q_ids,
        observations_by_entity=observations_by_entity,
        lexicon=lexicon,
        evidence_mode=evidence_mode,
        preferred_axes=preferred_axes,
    )
    dis_candidates = _build_disambiguation_candidates(
        ranking=ranking,
        hypothesis_key=hypothesis_key,
        asked_q_ids=asked_q_ids,
        observations_by_entity=observations_by_entity,
        lexicon=lexicon,
        evidence_mode=evidence_mode,
        tau_diff=tau_diff,
        avoid_axis_by_pair=avoid_axis_by_pair,
        preferred_axes=preferred_axes,
    )

    candidates: list[tuple[float, AQQuestionModel]] = []
    if evidence_mode == "divergent_evidence":
        # 분기 모드에서는 질환쌍 감별을 우선 적용한다.
        candidates.extend(dis_candidates or support_candidates)
    else:
        # 수렴 모드에서는 top1 확증 질문을 우선 적용한다.
        candidates.extend(support_candidates or dis_candidates)
    if not candidates:
        if single_symptom_mode:
            fallback = _build_single_symptom_fallback_candidates(
                asked_q_ids=asked_q_ids,
                observations_by_entity=observations_by_entity,
                lexicon=lexicon,
                evidence_mode=evidence_mode,
            )
            if not fallback:
                return None
            fallback.sort(key=lambda x: x[0], reverse=True)
            return fallback[0][1]
        return None
    candidates.sort(key=lambda x: x[0], reverse=True)
    return candidates[0][1]


def determine_stop_reason(
    ranking: list[RankingItem],
    asked_count: int,
    max_q: int,
    safety_gate_result: Optional[SafetyGateResult] = None,
    low_info_mode: bool = False,
    min_refinement_q: int = AQ_MIN_REFINEMENT_Q,
    single_symptom_mode: bool = False,
    min_single_symptom_q: int = AQ_MIN_SINGLE_SYMPTOM_Q,
    p_stop: float = AQ_P_STOP,
    delta_stop: float = AQ_DELTA_STOP,
) -> Optional[str]:
    if safety_gate_result and safety_gate_result.routing_decision == "ER_NOW":
        return "safety_gate_er_now"
    # 저정보/단독 입력은 최소 세분화 질문 수를 채우기 전까지 confidence/gap 조기 종료를 막는다.
    forced_min = 0
    if low_info_mode:
        forced_min = max(forced_min, max(0, min_refinement_q))
    if single_symptom_mode:
        forced_min = max(forced_min, max(0, min_single_symptom_q))
    if asked_count < forced_min:
        if asked_count >= max_q:
            return "max_questions_reached"
        return None
    top1_prob, top2_prob, gap = ranking_top_metrics(ranking)
    if ranking and top1_prob >= p_stop:
        return "confidence_reached"
    if len(ranking) > 1 and gap >= delta_stop:
        return "gap_reached"
    if asked_count >= max_q:
        return "max_questions_reached"
    return None


class AdaptiveQuestioningEngine:
    def __init__(self):
        self._sessions: dict[str, dict] = {}
        self._lock = threading.Lock()

    @staticmethod
    def _load_lexicon() -> dict:
        path = LEXICON_PATH if LEXICON_PATH.exists() else DATA_DIR / "lexicon.yaml"
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return data.get("tokens", {})

    @staticmethod
    def _clusters_from_observations(observations: list[ObservationModel], lexicon: dict) -> list[str]:
        out: set[str] = set()
        for obs in observations:
            for cid in lexicon.get(obs.entity, {}).get("cluster", []):
                out.add(cid)
        return sorted(out)

    @staticmethod
    def _obs_map(observations: list[ObservationModel]) -> dict[str, ObservationModel]:
        return {o.entity: o for o in observations}

    @staticmethod
    def _final_triage(ranking: list[RankingItem], safety_gate_result: Optional[SafetyGateResult]) -> FinalTriage:
        triage_level = "ROUTINE"
        primary_concern = None
        if safety_gate_result and safety_gate_result.routing_decision:
            triage_level = safety_gate_result.routing_decision
            if safety_gate_result.triggered_questions:
                primary_concern = safety_gate_result.triggered_questions[0].get("risk_diseases", [{}])[0].get("name_ko")
        elif ranking:
            triage_level = ranking[0].triage_level
            primary_concern = ranking[0].disease
        return FinalTriage(
            level=triage_level,
            label_ko=TRIAGE_LABELS.get(triage_level),
            source="safety_gate" if (safety_gate_result and safety_gate_result.safety_gate_triggered) else "scoring",
            primary_concern=primary_concern,
        )

    @staticmethod
    def _safe_rank(case_id: str, observations: list[ObservationModel], top_k: int) -> tuple[list[RankingItem], Optional[str]]:
        warning = None
        ranking: list[RankingItem] = []
        if not observations:
            return ranking, warning
        try:
            persist_case(case_id, observations)
            ranking = rank(case_id, top_k=top_k, include_evidence=True)
        except Exception:
            warning = (
                "Fuseki 연결 또는 인증 실패로 순위를 계산하지 못했습니다. "
                "Fuseki 기동 후 scripts/init_data.sh 로 데이터 적재하고, "
                "API 실행 시 FUSEKI_URL=http://localhost:3030, FUSEKI_PASSWORD=admin 을 설정하세요."
            )
        return ranking, warning

    @staticmethod
    def _get_case_id(session_id: str, step: int) -> str:
        now = datetime.now().strftime("%Y%m%d_%H%M%S")
        sid = session_id.replace("AQ_", "")
        return f"Case_AQ_{sid}_{step}_{now}"

    @staticmethod
    def _update_pair_unknown_state(session: dict, question: AQQuestionModel, answer: AQAnswerValue) -> None:
        if question.strategy != "pairwise_nonoverlap_disambiguation":
            return
        pair = question.target_disease_pair or question.target_diseases
        if len(pair) < 2:
            return
        key = _pair_key(pair[0], pair[1])
        state = session.setdefault("pair_unknown_state", {})
        prev = state.get(key, {"count": 0, "last_axis": None})
        axis = question.finding_axis or "Other"
        if answer == AQAnswerValue.unknown:
            if prev.get("last_axis") == axis:
                count = int(prev.get("count", 0)) + 1
            else:
                count = 1
            state[key] = {"count": count, "last_axis": axis}
            return
        state[key] = {"count": 0, "last_axis": axis}

    @staticmethod
    def _build_avoid_axis_by_pair(session: dict) -> dict[str, str]:
        out: dict[str, str] = {}
        for pair_key, info in (session.get("pair_unknown_state") or {}).items():
            if int(info.get("count", 0)) >= 2 and info.get("last_axis"):
                out[pair_key] = str(info["last_axis"])
        return out

    def start(self, req: AQStartRequest, observations: list[ObservationModel], active_clusters: list[str]) -> AQStartResponse:
        top_k = max(1, req.top_k)
        max_q = max(1, req.max_q or AQ_MAX_Q)
        sensitivity = _resolve_sensitivity(req)
        min_refinement_q = min(max_q, int(sensitivity["min_refinement_q"]))
        session_id = f"AQ_{uuid.uuid4().hex[:12]}"
        lexicon = self._load_lexicon()
        obs_map = self._obs_map(observations)
        case_id = self._get_case_id(session_id, 0)
        ranking, warning = self._safe_rank(case_id, list(obs_map.values()), top_k)
        hypothesis_key = disease_key(ranking[0]) if ranking else None
        probs = ranking_probabilities(ranking)
        hypothesis_prob = probs.get(hypothesis_key, 0.0) if hypothesis_key else 0.0
        evidence_mode = classify_evidence_mode(ranking, list(obs_map.values()))
        observed_count = _observed_info_count(list(obs_map.values()))
        single_symptom_mode = observed_count == 1
        # low_info는 임계값 "이하"를 포함한다. (예: 증세 2개도 저정보로 간주)
        low_info_mode = observed_count <= int(sensitivity["low_info_threshold"])
        min_single_symptom_q = min(max_q, AQ_MIN_SINGLE_SYMPTOM_Q)
        preferred_axes = _preferred_axes_from_observations(list(obs_map.values()), lexicon)

        next_question = pick_next_question(
            ranking=ranking,
            hypothesis_key=hypothesis_key,
            asked_q_ids=set(),
            observations_by_entity=obs_map,
            active_clusters=active_clusters,
            lexicon=lexicon,
            evidence_mode=evidence_mode,
            avoid_axis_by_pair={},
            include_safety=True,
            preferred_axes=preferred_axes,
            single_symptom_mode=single_symptom_mode,
        )
        stop_reason = determine_stop_reason(
            ranking=ranking,
            asked_count=0,
            max_q=max_q,
            safety_gate_result=None,
            low_info_mode=low_info_mode,
            min_refinement_q=min_refinement_q,
            single_symptom_mode=single_symptom_mode,
            min_single_symptom_q=min_single_symptom_q,
            p_stop=float(sensitivity["p_stop"]),
            delta_stop=float(sensitivity["delta_stop"]),
        )
        if not stop_reason and next_question is None:
            stop_reason = "no_more_questions"

        snapshot = AQSnapshot(step=0, top1_prob=ranking_top_metrics(ranking)[0], top2_prob=ranking_top_metrics(ranking)[1], gap=ranking_top_metrics(ranking)[2], ranking=ranking)
        final_triage = self._final_triage(ranking, None)
        patient_summary = summarize_patient_statement(req.text, session_observations := list(obs_map.values()))

        session = {
            "session_id": session_id,
            "status": "finalized" if stop_reason else "active",
            "input_text": req.text,
            "current_step": 0,
            "max_q": max_q,
            "sensitivity_profile": str(sensitivity["profile"]),
            "p_stop": float(sensitivity["p_stop"]),
            "delta_stop": float(sensitivity["delta_stop"]),
            "low_info_threshold": int(sensitivity["low_info_threshold"]),
            "min_refinement_q": min_refinement_q,
            "single_symptom_mode": single_symptom_mode,
            "min_single_symptom_q": min_single_symptom_q,
            "observations": session_observations,
            "active_clusters": active_clusters,
            "ranking": ranking,
            "hypothesis_key": hypothesis_key,
            "evidence_mode": evidence_mode,
            "low_info_mode": low_info_mode,
            "preferred_axes": sorted(preferred_axes),
            "next_question": None if stop_reason else next_question,
            "answers": [],
            "snapshots": [snapshot],
            "hypothesis_changes": [],
            "pair_unknown_state": {},
            "warning": warning,
            "top_k": top_k,
            "final_triage": final_triage,
            "patient_summary": patient_summary,
        }
        with self._lock:
            self._sessions[session_id] = session

        hyp_item = next((r for r in ranking if disease_key(r) == hypothesis_key), ranking[0] if ranking else None)
        return AQStartResponse(
            session_id=session_id,
            extracted_observations=session["observations"],
            activated_clusters=active_clusters,
            initial_ranking=ranking,
            hypothesis_disease=hyp_item.disease if hyp_item else None,
            hypothesis_disease_uri=hyp_item.disease_uri if hyp_item else None,
            hypothesis_prob=hypothesis_prob,
            evidence_mode=evidence_mode,
            next_question=session["next_question"],
            stop_reason=stop_reason,
            final_triage=final_triage,
            patient_summary=patient_summary,
            warning=warning,
        )

    def answer(self, req: AQAnswerRequest) -> AQAnswerResponse:
        with self._lock:
            session = self._sessions.get(req.session_id)
        if not session:
            raise KeyError("AQ session not found")
        if session["status"] != "active":
            raise RuntimeError("AQ session already finalized")
        current_q: Optional[AQQuestionModel] = session.get("next_question")
        if not current_q:
            raise RuntimeError("No pending AQ question")
        if req.q_id != current_q.q_id:
            raise ValueError(f"Expected q_id '{current_q.q_id}'")

        lexicon = self._load_lexicon()
        obs_map = self._obs_map(session["observations"])

        answer_log = AQAnswerLog(
            q_id=current_q.q_id,
            answer=req.answer,
            strategy=current_q.strategy,
            evidence_mode=current_q.evidence_mode,
            selection_reason=current_q.selection_reason,
            target_diseases=current_q.target_diseases,
            target_disease_pair=current_q.target_disease_pair,
            target_findings=current_q.target_findings,
            finding_axis=current_q.finding_axis,
            expected_status=current_q.expected_status,
        )
        session["answers"].append(answer_log)
        self._update_pair_unknown_state(session, current_q, req.answer)

        if current_q.strategy != "safety_gate":
            apply_question_answer(obs_map, current_q, req.answer, lexicon)

        session["observations"] = list(obs_map.values())
        session["patient_summary"] = summarize_patient_statement(session.get("input_text"), session["observations"])
        session["active_clusters"] = self._clusters_from_observations(session["observations"], lexicon)

        step = int(session["current_step"]) + 1
        case_id = self._get_case_id(req.session_id, step)
        ranking, warning = self._safe_rank(case_id, session["observations"], int(session["top_k"]))
        session["ranking"] = ranking
        session["warning"] = warning

        # SafetyGate yes/no 응답을 모아 최종 라우팅 계산
        sg_responses = []
        for a in session["answers"]:
            if a.strategy != "safety_gate":
                continue
            if a.answer == AQAnswerValue.unknown:
                continue
            sg_responses.append(SafetyGateResponseItem(q_id=a.q_id, answer=(a.answer == AQAnswerValue.yes)))
        safety_gate_result = None
        if sg_responses:
            cluster_items = get_questions_for_clusters(session["active_clusters"])
            safety_gate_result = process_responses(cluster_items, sg_responses)

        prev_hyp_key = session.get("hypothesis_key")
        hyp_key, hyp_changed, reason = choose_hypothesis(prev_hyp_key, ranking, session["answers"])
        session["hypothesis_key"] = hyp_key
        if hyp_changed and reason:
            from_name = None
            to_name = None
            for r in ranking:
                if disease_key(r) == prev_hyp_key:
                    from_name = r.disease
                if disease_key(r) == hyp_key:
                    to_name = r.disease
            session["hypothesis_changes"].append(
                AQHypothesisChange(
                    from_disease=from_name or prev_hyp_key,
                    to_disease=to_name or hyp_key,
                    reason=reason,
                    step=step,
                )
            )

        evidence_mode = classify_evidence_mode(ranking, session["observations"])
        session["evidence_mode"] = evidence_mode
        preferred_axes = _preferred_axes_from_observations(session["observations"], lexicon)
        session["preferred_axes"] = sorted(preferred_axes)
        low_info_mode = bool(session.get("low_info_mode", False))
        min_refinement_q = int(session.get("min_refinement_q", AQ_MIN_REFINEMENT_Q))
        single_symptom_mode = bool(session.get("single_symptom_mode", False))
        min_single_symptom_q = int(session.get("min_single_symptom_q", AQ_MIN_SINGLE_SYMPTOM_Q))
        p_stop = float(session.get("p_stop", AQ_P_STOP))
        delta_stop = float(session.get("delta_stop", AQ_DELTA_STOP))

        asked = {a.q_id for a in session["answers"]}
        has_safety_answer = any(a.strategy == "safety_gate" for a in session["answers"])
        next_question = pick_next_question(
            ranking=ranking,
            hypothesis_key=hyp_key,
            asked_q_ids=asked,
            observations_by_entity=obs_map,
            active_clusters=session["active_clusters"],
            lexicon=lexicon,
            evidence_mode=evidence_mode,
            avoid_axis_by_pair=self._build_avoid_axis_by_pair(session),
            include_safety=(not has_safety_answer),
            preferred_axes=preferred_axes,
            single_symptom_mode=single_symptom_mode,
        )
        stop_reason = determine_stop_reason(
            ranking=ranking,
            asked_count=len(session["answers"]),
            max_q=int(session["max_q"]),
            safety_gate_result=safety_gate_result,
            low_info_mode=low_info_mode,
            min_refinement_q=min_refinement_q,
            single_symptom_mode=single_symptom_mode,
            min_single_symptom_q=min_single_symptom_q,
            p_stop=p_stop,
            delta_stop=delta_stop,
        )
        if not stop_reason and next_question is None:
            stop_reason = "no_more_questions"

        session["next_question"] = None if stop_reason else next_question
        session["status"] = "finalized" if stop_reason else "active"
        session["current_step"] = step
        final_triage = self._final_triage(ranking, safety_gate_result)
        session["final_triage"] = final_triage
        top1_prob, top2_prob, gap = ranking_top_metrics(ranking)
        session["snapshots"].append(AQSnapshot(step=step, top1_prob=top1_prob, top2_prob=top2_prob, gap=gap, ranking=ranking))

        with self._lock:
            self._sessions[req.session_id] = session

        probs = ranking_probabilities(ranking)
        hyp_item = next((r for r in ranking if disease_key(r) == hyp_key), ranking[0] if ranking else None)
        return AQAnswerResponse(
            session_id=req.session_id,
            updated_ranking=ranking,
            hypothesis_disease=hyp_item.disease if hyp_item else None,
            hypothesis_disease_uri=hyp_item.disease_uri if hyp_item else None,
            hypothesis_prob=probs.get(disease_key(hyp_item), 0.0) if hyp_item else 0.0,
            hypothesis_changed=hyp_changed,
            evidence_mode=evidence_mode,
            selection_reason=(session["next_question"].selection_reason if session["next_question"] else None),
            target_disease_pair=(session["next_question"].target_disease_pair if session["next_question"] else []),
            next_question=session["next_question"],
            stop_reason=stop_reason,
            final_triage=final_triage,
            patient_summary=session.get("patient_summary"),
            warning=warning,
        )

    def get_session(self, session_id: str) -> AQSessionResponse:
        with self._lock:
            session = self._sessions.get(session_id)
        if not session:
            raise KeyError("AQ session not found")
        hyp_key = session.get("hypothesis_key")
        hyp_item = next((r for r in session["ranking"] if disease_key(r) == hyp_key), session["ranking"][0] if session["ranking"] else None)
        return AQSessionResponse(
            session_id=session_id,
            status=session["status"],
            input_text=session.get("input_text"),
            current_step=session.get("current_step", 0),
            max_q=session.get("max_q", AQ_MAX_Q),
            sensitivity_profile=session.get("sensitivity_profile"),
            p_stop=session.get("p_stop"),
            delta_stop=session.get("delta_stop"),
            low_info_threshold=session.get("low_info_threshold"),
            min_refinement_q=session.get("min_refinement_q"),
            single_symptom_mode=session.get("single_symptom_mode"),
            min_single_symptom_q=session.get("min_single_symptom_q"),
            evidence_mode=session.get("evidence_mode"),
            extracted_observations=session.get("observations", []),
            activated_clusters=session.get("active_clusters", []),
            ranking=session.get("ranking", []),
            hypothesis_disease=hyp_item.disease if hyp_item else None,
            hypothesis_disease_uri=hyp_item.disease_uri if hyp_item else None,
            next_question=session.get("next_question"),
            answers=session.get("answers", []),
            snapshots=session.get("snapshots", []),
            hypothesis_changes=session.get("hypothesis_changes", []),
            patient_summary=session.get("patient_summary"),
            warning=session.get("warning"),
        )

    def finalize(self, session_id: str) -> AQFinalizeResponse:
        with self._lock:
            session = self._sessions.get(session_id)
        if not session:
            raise KeyError("AQ session not found")
        session["status"] = "finalized"
        session["next_question"] = None
        with self._lock:
            self._sessions[session_id] = session
        return AQFinalizeResponse(
            session_id=session_id,
            status=session["status"],
            ranking=session.get("ranking", []),
            final_triage=session.get("final_triage"),
            answers=session.get("answers", []),
            snapshots=session.get("snapshots", []),
            hypothesis_changes=session.get("hypothesis_changes", []),
            warning=session.get("warning"),
        )


aq_engine = AdaptiveQuestioningEngine()
