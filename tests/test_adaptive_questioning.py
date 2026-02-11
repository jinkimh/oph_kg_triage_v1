"""Adaptive Questioning 유틸/전략 로직 테스트."""

from src.adaptive_questioning import (
    apply_question_answer,
    classify_evidence_mode,
    choose_hypothesis,
    determine_stop_reason,
    pick_next_question,
    ranking_probabilities,
)
from src.models import (
    AQAnswerLog,
    AQAnswerValue,
    AQQuestionModel,
    ContributionItem,
    ObservationModel,
    RankingItem,
)


def _mk_ranking() -> list[RankingItem]:
    return [
        RankingItem(
            rank=1,
            disease="질환A",
            disease_en="Disease A",
            disease_uri="http://example.org/oph#Disease_A",
            score=10,
            triage_level="URGENT",
            contributions=[
                ContributionItem(finding="FindingX", weight=4, status="not_observed"),
                ContributionItem(finding="FindingY", weight=2, status="present"),
            ],
        ),
        RankingItem(
            rank=2,
            disease="질환B",
            disease_en="Disease B",
            disease_uri="http://example.org/oph#Disease_B",
            score=9,
            triage_level="ROUTINE",
            contributions=[
                ContributionItem(finding="FindingX", weight=1, status="not_observed"),
                ContributionItem(finding="FindingZ", weight=3, status="not_observed"),
            ],
        ),
    ]


def _mk_close_ranking() -> list[RankingItem]:
    return [
        RankingItem(
            rank=1,
            disease="질환A",
            disease_en="Disease A",
            disease_uri="http://example.org/oph#Disease_A",
            score=10,
            triage_level="URGENT",
            contributions=[ContributionItem(finding="FindingX", weight=2, status="present")],
        ),
        RankingItem(
            rank=2,
            disease="질환B",
            disease_en="Disease B",
            disease_uri="http://example.org/oph#Disease_B",
            score=9,
            triage_level="ROUTINE",
            contributions=[ContributionItem(finding="FindingY", weight=2, status="present")],
        ),
    ]


def test_ranking_probabilities_sum_to_one():
    ranking = _mk_ranking()
    probs = ranking_probabilities(ranking)
    assert len(probs) == 2
    assert abs(sum(probs.values()) - 1.0) < 1e-9


def test_pick_next_question_prefers_top1_nonoverlap_support_on_convergent():
    ranking = _mk_ranking()
    obs_map = {"FindingY": ObservationModel(entity="FindingY", status="present")}
    lexicon = {
        "FindingX": {"label_ko": "증세X"},
        "FindingY": {"label_ko": "증세Y"},
    }
    q = pick_next_question(
        ranking=ranking,
        hypothesis_key="http://example.org/oph#Disease_A",
        asked_q_ids=set(),
        observations_by_entity=obs_map,
        active_clusters=[],
        lexicon=lexicon,
        evidence_mode="convergent_evidence",
    )
    assert q is not None
    assert q.strategy == "top1_nonoverlap_support"
    assert q.selection_reason == "top1_nonoverlap_support"
    assert q.target_findings == ["FindingX"]


def test_choose_hypothesis_switches_on_consecutive_no():
    ranking = _mk_ranking()
    answers = [
        AQAnswerLog(
            q_id="q1",
            answer=AQAnswerValue.no,
            strategy="top1_nonoverlap_support",
            target_diseases=["http://example.org/oph#Disease_A"],
            target_findings=["FindingX"],
            expected_status="present",
        ),
        AQAnswerLog(
            q_id="q2",
            answer=AQAnswerValue.no,
            strategy="top1_nonoverlap_support",
            target_diseases=["http://example.org/oph#Disease_A"],
            target_findings=["FindingW"],
            expected_status="present",
        ),
    ]
    hyp, changed, reason = choose_hypothesis(
        previous_key="http://example.org/oph#Disease_A",
        ranking=ranking,
        answers=answers,
        switch_no_count=2,
    )
    assert changed is True
    assert reason == "top1_nonoverlap_support_no_threshold"
    assert hyp == "http://example.org/oph#Disease_B"


def test_apply_question_answer_creates_observation():
    obs_map: dict[str, ObservationModel] = {}
    q = AQQuestionModel(
        q_id="aq_1",
        text="증세X 있나요?",
        strategy="top1_nonoverlap_support",
        target_findings=["FindingX"],
        expected_status="present",
    )
    lexicon = {"FindingX": {"label_ko": "증세X", "label_en": "Symptom X"}}
    apply_question_answer(obs_map, q, AQAnswerValue.yes, lexicon)
    assert "FindingX" in obs_map
    assert obs_map["FindingX"].status == "present"
    apply_question_answer(obs_map, q, AQAnswerValue.no, lexicon)
    assert obs_map["FindingX"].status == "absent"


def test_classify_evidence_mode_divergent_when_two_findings_split_top1_top2():
    ranking = _mk_ranking()
    observations = [
        ObservationModel(entity="FindingX", status="present"),
        ObservationModel(entity="FindingZ", status="present"),
    ]
    mode = classify_evidence_mode(ranking, observations)
    assert mode == "divergent_evidence"


def test_pick_next_question_prefers_pairwise_on_divergent():
    ranking = _mk_ranking()
    # FindingX는 이미 입력됨 -> 비중복 감별로는 FindingY/FindingZ 중 선택
    obs_map = {"FindingX": ObservationModel(entity="FindingX", status="present")}
    lexicon = {
        "FindingX": {"label_ko": "증세X", "category": "Pain"},
        "FindingY": {"label_ko": "증세Y", "category": "VisualSymptom"},
        "FindingZ": {"label_ko": "증세Z", "category": "RetinalSymptom"},
    }
    q = pick_next_question(
        ranking=ranking,
        hypothesis_key="http://example.org/oph#Disease_A",
        asked_q_ids=set(),
        observations_by_entity=obs_map,
        active_clusters=[],
        lexicon=lexicon,
        evidence_mode="divergent_evidence",
    )
    assert q is not None
    assert q.strategy == "pairwise_nonoverlap_disambiguation"
    assert q.selection_reason == "pairwise_nonoverlap_disambiguation"
    assert q.target_disease_pair == [
        "http://example.org/oph#Disease_A",
        "http://example.org/oph#Disease_B",
    ]


def test_low_info_mode_does_not_stop_early_on_gap():
    ranking = _mk_ranking()
    reason = determine_stop_reason(
        ranking=ranking,
        asked_count=0,
        max_q=7,
        low_info_mode=True,
        min_refinement_q=2,
    )
    assert reason is None


def test_determine_stop_reason_respects_custom_thresholds():
    ranking = _mk_close_ranking()
    strict = determine_stop_reason(
        ranking=ranking,
        asked_count=0,
        max_q=7,
        p_stop=0.80,
        delta_stop=0.50,
    )
    loose = determine_stop_reason(
        ranking=ranking,
        asked_count=0,
        max_q=7,
        p_stop=0.50,
        delta_stop=0.01,
    )
    assert strict is None
    assert loose in {"confidence_reached", "gap_reached"}


def test_single_symptom_mode_blocks_early_stop_until_min_questions():
    ranking = _mk_ranking()
    reason = determine_stop_reason(
        ranking=ranking,
        asked_count=0,
        max_q=7,
        single_symptom_mode=True,
        min_single_symptom_q=2,
        p_stop=0.50,
        delta_stop=0.01,
    )
    assert reason is None


def test_pick_next_question_uses_single_symptom_fallback_when_no_candidates():
    obs_map = {"Glare": ObservationModel(entity="Glare", status="present")}
    lexicon = {
        "Glare": {"label_ko": "눈부심", "category": "OpticalSymptom"},
        "Halo": {"label_ko": "빛 번짐(무지개)", "category": "OpticalSymptom"},
        "Blur": {"label_ko": "시야 흐림", "category": "VisualSymptom"},
        "NightWorse": {"label_ko": "야간 시력 악화", "category": "OpticalSymptom"},
    }
    q = pick_next_question(
        ranking=[],
        hypothesis_key=None,
        asked_q_ids=set(),
        observations_by_entity=obs_map,
        active_clusters=[],
        lexicon=lexicon,
        evidence_mode="convergent_evidence",
        single_symptom_mode=True,
    )
    assert q is not None
    assert q.strategy == "single_symptom_refinement"
    assert q.selection_reason == "single_symptom_refinement"
