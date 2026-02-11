"""토큰 추출 정확도 — 동의어, 부정, 클러스터."""
import pytest

from src.extractor import extract


def test_extract_halo_pain_nausea():
    """S1: 무지개 링, 심한 안통, 토할 것 같음 → Halo, PainSevere, NauseaVom, B1/B3."""
    text = "무지개 링이 보이고 눈이 터질 듯 아파요, 토할 것 같아요"
    observations, clusters = extract(text)
    entities = {o.entity for o in observations}
    assert "Halo" in entities
    assert "PainSevere" in entities
    assert "NauseaVom" in entities
    assert "B1" in clusters or "B3" in clusters


def test_extract_synonym_floater():
    """동의어: 날파리 → Floaters."""
    text = "날파리가 갑자기 늘었어요"
    observations, _ = extract(text)
    entities = {o.entity for o in observations}
    assert "Floaters" in entities


def test_extract_negation():
    """부정: 통증은 없고 → PainSevere absent."""
    text = "통증은 없고 갑자기 한쪽이 안 보여요"
    observations, _ = extract(text)
    pain_obs = [o for o in observations if o.entity == "PainSevere"]
    if pain_obs:
        assert pain_obs[0].status == "absent"
    sudden = [o for o in observations if "Sudden" in o.entity or o.entity == "Blur"]
    assert len(sudden) >= 1 or any("Blur" in o.entity for o in observations)


def test_extract_curtain():
    """커튼/가림 → Curtain, A2."""
    text = "시야에 커튼이 내려오는 느낌이 있어요"
    observations, clusters = extract(text)
    entities = {o.entity for o in observations}
    assert "Curtain" in entities
    assert "A2" in clusters


def test_extract_empty():
    """빈 입력 → 빈 리스트."""
    obs, clusters = extract("")
    assert obs == []
    assert clusters == []


def test_extract_status_present():
    """일반 매칭은 status=present."""
    text = "무지개가 보여요"
    observations, _ = extract(text)
    halo = [o for o in observations if o.entity == "Halo"]
    assert len(halo) == 1
    assert halo[0].status == "present"
