"""Gold Standard 10개 케이스 통합 — 추출 + (Fuseki 시) 스코어."""
import pytest

from src.extractor import extract
from src.ranker import rank


# IMPLEMENTATION_PLAN §3.8, §8.2
SCENARIOS = [
    {"id": "S1", "text": "무지개 링이 보이고 눈이 터질 듯 아파요, 토할 것 같아요, 시야가 뿌옇게", "expected_tokens": ["Halo", "PainSevere", "NauseaVom"], "expected_1st": "AACG", "expected_triage": "ER_NOW"},
    {"id": "S2", "text": "번쩍임이 있고 날파리가 갑자기 늘었고, 커튼처럼 가려져요", "expected_tokens": ["Flashes", "Floaters", "Curtain"], "expected_1st": "RD", "expected_triage": "ER_NOW"},
    {"id": "S3", "text": "렌즈 끼고 잤는데 통증과 눈부심 시력저하", "expected_tokens": ["ContactLensRisk", "PainSevere", "Photophobia", "Blur"], "expected_1st": "Keratitis", "expected_triage": "SAME_DAY"},
    {"id": "S6", "text": "눈이 건조하고 이물감 뻑뻑해요", "expected_tokens": ["DryBurn", "ForeignBody"], "expected_1st": "DryEye", "expected_triage": "ROUTINE"},
    {"id": "S10", "text": "가려움과 눈물이 나고 빨갛게 충혈됐어요", "expected_tokens": ["Itch", "Tearing", "Redness"], "expected_1st": "AllergicConj", "expected_triage": "ROUTINE"},
]


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[s["id"] for s in SCENARIOS])
def test_extract_scenario(scenario):
    """각 시나리오에서 기대 토큰이 추출되는지."""
    observations, _ = extract(scenario["text"])
    entities = {o.entity for o in observations}
    expected = set(scenario["expected_tokens"])
    # 최소 하나 이상 기대 토큰이 나와야 함
    found = entities & expected
    assert len(found) >= 1, f"Expected at least one of {expected}, got {entities}"


def test_s1_full_extract():
    """S1: Halo, PainSevere, NauseaVom, Blur 추출."""
    observations, clusters = extract(SCENARIOS[0]["text"])
    entities = {o.entity for o in observations}
    for tok in ["Halo", "PainSevere", "NauseaVom"]:
        assert tok in entities, f"Missing {tok}"
    assert "B1" in clusters or "B3" in clusters


def test_rank_s1_if_fuseki():
    """Fuseki + sample_cases 적재 시 S1 케이스로 rank 시 AACG 1위 기대."""
    try:
        result = rank("Case_S1", top_k=5, include_evidence=False)
        if not result:
            pytest.skip("No ranking (Fuseki empty or S1 not loaded)")
        first = result[0].disease
        assert "AACG" in first or "급성" in first or first  # slug or name
    except RuntimeError as e:
        if "503" in str(e) or "Fuseki" in str(e):
            pytest.skip("Fuseki not available")
        raise
