import pytest

pytest.importorskip("fastapi")

from src import graph_api


def test_resolve_subgraph_center_supports_korean_labels(monkeypatch):
    monkeypatch.setattr(
        graph_api,
        "_resolve_disease_input",
        lambda v: "http://example.org/oph#Disease_Cataract" if v == "백내장" else graph_api._ensure_oph_uri(v),
    )
    monkeypatch.setattr(
        graph_api,
        "_resolve_finding_input",
        lambda v: "http://example.org/oph#Glare" if v == "눈부심" else graph_api._ensure_oph_uri(v),
    )
    monkeypatch.setattr(graph_api, "query", lambda _q: [])

    assert graph_api._resolve_subgraph_center("백내장") == "http://example.org/oph#Disease_Cataract"
    assert graph_api._resolve_subgraph_center("눈부심") == "http://example.org/oph#Glare"


def test_resolve_subgraph_center_falls_back_to_label_query(monkeypatch):
    monkeypatch.setattr(graph_api, "_resolve_disease_input", lambda v: graph_api._ensure_oph_uri(v))
    monkeypatch.setattr(graph_api, "_resolve_finding_input", lambda v: graph_api._ensure_oph_uri(v))
    monkeypatch.setattr(graph_api, "query", lambda _q: [{"node": "http://example.org/oph#Profile_Cataract_v1"}])

    assert graph_api._resolve_subgraph_center("백내장 프로파일") == "http://example.org/oph#Profile_Cataract_v1"


def test_get_subgraph_fallback_for_incoming_edges(monkeypatch):
    calls = {"count": 0}

    def fake_query(_q: str):
        calls["count"] += 1
        if calls["count"] == 1:
            return []
        return [
            {
                "s": "http://example.org/oph#EI_Cataract_Glare",
                "p": "http://example.org/oph#evidenceOf",
                "o": "http://example.org/oph#Glare",
                "sType": "http://example.org/oph#EvidenceItem",
                "oType": "http://example.org/oph#Finding",
            }
        ]

    monkeypatch.setattr(graph_api, "_resolve_subgraph_center", lambda _v: "http://example.org/oph#Glare")
    monkeypatch.setattr(graph_api, "query", fake_query)

    out = graph_api.get_subgraph("눈부심", 2)
    assert calls["count"] == 2
    assert len(out["nodes"]) == 2
    assert len(out["edges"]) == 1


def test_trace_symptom_disease_formats_rows(monkeypatch):
    def fake_query(_q: str):
        return [
            {
                "disease": "http://example.org/oph#Disease_Scleritis",
                "diseaseKo": "공막염",
                "diseaseEn": "Scleritis",
                "triageLevel": "http://example.org/oph#SAME_DAY",
                "profile": "http://example.org/oph#Profile_Scleritis_v1",
                "ei": "http://example.org/oph#EI_Scleritis_PainSevere",
                "finding": "http://example.org/oph#PainSevere",
                "weight": 3,
                "polarity": "http://example.org/oph#positive",
                "ref": "http://example.org/oph#Ref_15",
                "refSource": "AAO",
                "refTitle": "What Is Scleritis?",
                "refURL": "https://www.aao.org/eye-health/diseases/what-is-scleritis",
            }
        ]

    monkeypatch.setattr(graph_api, "query", fake_query)
    out = graph_api.trace_symptom_disease("PainSevere", "Disease_Scleritis", 5)
    assert out["count"] == 1
    t = out["traces"][0]
    assert t["disease"] == "공막염"
    assert t["finding"] == "PainSevere"
    assert t["weight"] == 3
    assert t["reference"]["source"] == "AAO"
    assert any(step["predicate"].endswith("#hasProfile") for step in t["path"])
    assert any(step["predicate"].endswith("#hasEvidence") for step in t["path"])
    assert any(step["predicate"].endswith("#evidenceOf") for step in t["path"])
    assert any(step["predicate"].endswith("#hasReference") for step in t["path"])
    assert out["graph"]["nodes"]
    assert out["graph"]["edges"]
    assert any(edge["predicate"].endswith("#hasProfile") for edge in out["graph"]["edges"])


def test_trace_symptom_disease_includes_filter_when_disease_given(monkeypatch):
    captured = {"query": ""}

    def fake_query(q: str):
        captured["query"] = q
        return []

    monkeypatch.setattr(graph_api, "query", fake_query)
    out = graph_api.trace_symptom_disease("Glare", "Disease_Cataract", 10)
    assert out["count"] == 0
    assert "VALUES ?disease { :Disease_Cataract }" in captured["query"]
    assert "VALUES ?finding { :Glare }" in captured["query"]


def test_trace_disease_symptom_includes_filter_when_disease_given(monkeypatch):
    captured = {"query": ""}

    def fake_query(q: str):
        captured["query"] = q
        return []

    monkeypatch.setattr(graph_api, "query", fake_query)
    out = graph_api.trace_disease_symptom("Disease_Cataract", None, 10)
    assert out["count"] == 0
    assert "VALUES ?disease { :Disease_Cataract }" in captured["query"]
    assert "VALUES ?finding" not in captured["query"]


def test_mapping_coverage_cross_checks(monkeypatch):
    monkeypatch.setattr(
        graph_api,
        "_load_lexicon_tokens",
        lambda: {
            "Glare": {"label_ko": "눈부심", "label_en": "Glare"},
            "PainSevere": {"label_ko": "심한 안통", "label_en": "Severe eye pain"},
            "UnusedToken": {"label_ko": "미사용", "label_en": "Unused token"},
        },
    )
    monkeypatch.setattr(
        graph_api,
        "_load_disease_list_rows",
        lambda: [
            {"id": "1", "name_ko": "백내장", "name_en": "Cataract"},
            {"id": "2", "name_ko": "공막염", "name_en": "Scleritis"},
        ],
    )

    def fake_query(q: str):
        if "a :Disease" in q:
            return [
                {
                    "disease": "http://example.org/oph#Disease_Cataract",
                    "labelKo": "백내장",
                    "labelEn": "Cataract",
                },
                {
                    "disease": "http://example.org/oph#Disease_Scleritis",
                    "labelKo": "공막염",
                    "labelEn": "Scleritis",
                },
            ]
        return [
            {
                "finding": "http://example.org/oph#Glare",
                "labelKo": "눈부심",
                "labelEn": "Glare",
            },
            {
                "finding": "http://example.org/oph#PainSevere",
                "labelKo": "심한 안통",
                "labelEn": "Severe eye pain",
            },
            {
                "finding": "http://example.org/oph#Curtain",
                "labelKo": "커튼",
                "labelEn": "Curtain sign",
            },
        ]

    monkeypatch.setattr(graph_api, "query", fake_query)

    out = graph_api.mapping_coverage()
    assert out["status"] == "ok"
    assert out["lexicon"]["total_tokens"] == 3
    assert out["profiles"]["finding_count"] == 3
    assert out["cross_check"]["profiles_finding_missing_in_lexicon"] == ["Curtain"]
    assert out["cross_check"]["lexicon_tokens_unused_in_profiles"] == ["UnusedToken"]
