"""스코어링 — Q-SCORE, Top-k. Fuseki 필요 시 스킵."""
import pytest

from src.ranker import rank, max_triage_level, SLUG_TO_ID, TRIAGE_ORDER
from src.models import RankingItem


def test_slug_to_id():
    """SLUG_TO_ID에 AACG, RD 등 매핑."""
    assert SLUG_TO_ID.get("AACG") == 12
    assert SLUG_TO_ID.get("RD") == 18


def test_max_triage_level():
    """동일 레벨 리스트 → 해당 레벨. 혼합 시 가장 긴급."""
    items = [
        RankingItem(rank=1, disease="AACG", disease_en="AACG", score=10, triage_level="ER_NOW"),
        RankingItem(rank=2, disease="RD", disease_en="RD", score=8, triage_level="ER_NOW"),
    ]
    assert max_triage_level(items) == "ER_NOW"
    items2 = [
        RankingItem(rank=1, disease="X", disease_en="X", score=5, triage_level="ROUTINE"),
        RankingItem(rank=2, disease="Y", disease_en="Y", score=3, triage_level="URGENT"),
    ]
    assert max_triage_level(items2) == "URGENT"


def test_rank_requires_fuseki():
    """rank()는 Fuseki에 케이스가 있어야 결과 반환. 미연결 시 빈 리스트 또는 예외."""
    try:
        result = rank("Case_S1", top_k=3, include_evidence=False)
        # Fuseki up + sample_cases 적재 시 S1 있음
        assert isinstance(result, list)
        if result:
            assert all(isinstance(r, RankingItem) for r in result)
            assert result[0].disease
    except RuntimeError as e:
        if "503" in str(e) or "Fuseki" in str(e) or "SPARQL" in str(e):
            pytest.skip("Fuseki not available")
        raise
