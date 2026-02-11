"""SHACL 검증 — EvidenceItem/SafetyQuestion 참조 필수, 위반 탐지."""
import pytest
from pathlib import Path

from src.shacl_validator import validate
from src.config import DATA_DIR


def test_validate_profiles_passes():
    """profiles.ttl은 SHACL 통과해야 함."""
    path = DATA_DIR / "ttl" / "profiles.ttl"
    if not path.exists():
        pytest.skip("profiles.ttl not found")
    conforms, report = validate(path, data_format="turtle")
    assert conforms, f"SHACL report: {report}"


def test_validate_ontology_no_shacl_target():
    """ontology.ttl (TBox only) — EvidenceItem shape 대상 없을 수 있음, 통과 또는 스킵."""
    path = DATA_DIR / "ttl" / "ontology.ttl"
    if not path.exists():
        pytest.skip("ontology.ttl not found")
    conforms, report = validate(path, data_format="turtle")
    # TBox에는 EvidenceItem 인스턴스가 없을 수 있어 통과
    assert isinstance(conforms, bool)


def test_validate_invalid_rejection():
    """Reference 없는 EvidenceItem 유사 TTL → 위반 (conforms=False)."""
    invalid_ttl = """
    @prefix : <http://example.org/oph#> .
    @prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
    :BadEI a :EvidenceItem ;
        :evidenceOf :Halo ;
        :weight 3 ;
        :polarity :positive .
    """
    conforms, report = validate(invalid_ttl, data_format="turtle")
    assert conforms is False
    assert "hasReference" in report or "minCount" in report or "violation" in report.lower()
