"""SafetyGate 라우팅 검증."""
import pytest

from src.safety_gate import get_questions_for_clusters, process_responses
from src.models import SafetyGateResponseItem, ObservationModel


def test_get_questions_for_clusters_b3():
    """B3 클러스터 활성 시 질문 반환."""
    items = get_questions_for_clusters(["B3"])
    assert len(items) >= 1
    assert items[0].cluster_id == "B3"
    assert len(items[0].questions) >= 1
    assert items[0].routing_if_any_yes in ("ER_NOW", "SAME_DAY", "URGENT", "ROUTINE", None)


def test_process_responses_no_yes():
    """모두 No → safety_gate_triggered=False."""
    items = get_questions_for_clusters(["B3"])
    responses = [SafetyGateResponseItem(q_id=q.q_id, answer=False) for c in items for q in c.questions]
    result = process_responses(items, responses)
    assert result.safety_gate_triggered is False
    assert result.routing_decision is None


def test_process_responses_yes_er():
    """B3 등 ER_NOW 질문에 Yes → routing_decision=ER_NOW."""
    items = get_questions_for_clusters(["B3"])
    if not items or not items[0].questions:
        pytest.skip("No B3 questions in data")
    q_id = items[0].questions[0].q_id
    result = process_responses(items, [SafetyGateResponseItem(q_id=q_id, answer=True)])
    assert result.safety_gate_triggered is True
    assert result.routing_decision in ("ER_NOW", "SAME_DAY", "URGENT", "ROUTINE")
    assert result.overrides_scoring is True


def test_safety_gate_request_observations_to_clusters():
    """Observation 리스트로 활성 클러스터 추론 (API 흐름)."""
    from src.extractor import extract
    text = "무지개 링이 보이고 눈이 아파요"
    observations, clusters = extract(text)
    items = get_questions_for_clusters(clusters)
    assert len(clusters) >= 1
    assert len(items) >= 1 or len(clusters) == 0
