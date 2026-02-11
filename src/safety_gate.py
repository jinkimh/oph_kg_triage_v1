"""SafetyGate 엔진 — 클러스터별 질문 로드, 응답 처리, 라우팅 결정. DESIGN §3.2."""
import csv
from pathlib import Path
from typing import Optional

import yaml

from .config import SAFETY_GATE_QUESTIONS_PATH, CLUSTERS_PATH, DATA_DIR, DISEASE_LIST_PATH
from .models import (
    ActivatedClusterItem,
    SafetyGateQuestionItem,
    SafetyGateResponseItem,
    SafetyGateResult,
)

# 긴급도 순서 (낮을수록 긴급)
TRIAGE_ORDER = {"ER_NOW": 0, "SAME_DAY": 1, "URGENT": 2, "ROUTINE": 3, "SELF_CARE": 4}

_questions: Optional[list] = None
_clusters: Optional[dict] = None
_disease_names: Optional[dict[int, tuple[str, str]]] = None  # id -> (name_ko, name_en)


def _load_questions() -> list:
    global _questions
    if _questions is None:
        path = SAFETY_GATE_QUESTIONS_PATH if SAFETY_GATE_QUESTIONS_PATH.exists() else DATA_DIR / "safety_gate_questions.yaml"
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        _questions = data.get("questions", [])
    return _questions


def _load_clusters() -> dict:
    global _clusters
    if _clusters is None:
        path = CLUSTERS_PATH if CLUSTERS_PATH.exists() else DATA_DIR / "clusters.yaml"
        with open(path, "r", encoding="utf-8") as f:
            _clusters = yaml.safe_load(f)
    return _clusters


def _load_disease_names() -> dict[int, tuple[str, str]]:
    global _disease_names
    if _disease_names is None:
        _disease_names = {}
        path = DISEASE_LIST_PATH if DISEASE_LIST_PATH.exists() else DATA_DIR / "disease_list_v1.csv"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                r = csv.DictReader(f)
                for row in r:
                    did = int(row.get("id", 0))
                    _disease_names[did] = (row.get("name_ko", ""), row.get("name_en", ""))
    return _disease_names


def _get_routing_for_cluster(cluster_id: str) -> str:
    """클러스터 ID(서브 e.g. A1) 또는 상위(A)에 대한 routing_if_any_yes 반환."""
    clusters = _load_clusters()
    for top_key, top_val in clusters.get("clusters", {}).items():
        if top_key == cluster_id:
            return top_val.get("routing_if_any_yes") or "ROUTINE"
        for sub_id, sub_val in top_val.get("sub_clusters", {}).items():
            if sub_id == cluster_id:
                return sub_val.get("routing_if_any_yes") or "ROUTINE"
    return "ROUTINE"


def get_questions_for_clusters(activated_cluster_ids: list[str]) -> list[ActivatedClusterItem]:
    """활성 클러스터에 해당하는 질문 세트 반환 (OR-104 형식)."""
    questions = _load_questions()
    clusters = _load_clusters()
    disease_names = _load_disease_names()

    by_cluster: dict[str, list[dict]] = {}
    for q in questions:
        cid = q.get("cluster_id", "")
        if cid not in activated_cluster_ids:
            continue
        if cid not in by_cluster:
            by_cluster[cid] = []
        by_cluster[cid].append(q)

    result: list[ActivatedClusterItem] = []
    for cid in activated_cluster_ids:
        if cid not in by_cluster:
            continue
        qs = by_cluster[cid]
        # 클러스터 라벨
        label_ko = label_en = routing = None
        for top_key, top_val in clusters.get("clusters", {}).items():
            for sub_id, sub_val in top_val.get("sub_clusters", {}).items():
                if sub_id == cid:
                    label_ko = sub_val.get("label_ko")
                    label_en = sub_val.get("label_en")
                    routing = sub_val.get("routing_if_any_yes")
                    break
        items = []
        for q in qs:
            risk = []
            for did in q.get("if_yes_risk_diseases", []):
                ko, en = disease_names.get(did, ("", ""))
                risk.append({"id": did, "name_ko": ko, "name_en": en})
            items.append(SafetyGateQuestionItem(q_id=q["q_id"], text=q.get("text_ko", ""), if_yes_risk=risk))
        result.append(
            ActivatedClusterItem(
                cluster_id=cid,
                cluster_label_ko=label_ko,
                cluster_label_en=label_en,
                routing_if_any_yes=routing,
                questions=items,
            )
        )
    return result


def process_responses(
    activated_cluster_items: list[ActivatedClusterItem],
    responses: list[SafetyGateResponseItem],
) -> SafetyGateResult:
    """Yes 응답이 있으면 최고 긴급도로 라우팅 결정 (OR-105)."""
    yes_by_q: set[str] = set()
    for r in responses:
        if r.answer:
            yes_by_q.add(r.q_id)

    if not yes_by_q:
        return SafetyGateResult(safety_gate_triggered=False)

    triggered = []
    max_priority = 99
    routing_level = "ROUTINE"
    for cluster_item in activated_cluster_items:
        r = cluster_item.routing_if_any_yes or "ROUTINE"
        prio = TRIAGE_ORDER.get(r, 99)
        for q in cluster_item.questions:
            if q.q_id in yes_by_q:
                triggered.append({
                    "q_id": q.q_id,
                    "text": q.text,
                    "answer": True,
                    "risk_diseases": q.if_yes_risk,
                    "triage_level": r,
                })
                if prio < max_priority:
                    max_priority = prio
                    routing_level = r

    return SafetyGateResult(
        safety_gate_triggered=True,
        routing_decision=routing_level,
        triggered_questions=triggered,
        overrides_scoring=True,
    )
