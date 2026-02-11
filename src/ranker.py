"""스코어링 엔진 — Q-SCORE 실행, Top-k, 근거( Q-EVIDENCE ) 조회. DESIGN §3.3."""
from pathlib import Path

from .config import DATA_DIR, GRAPH_PROFILES, GRAPH_REFERENCES, GRAPH_CASES
from .sparql_client import query, uri_to_local_name
from .models import RankingItem, ContributionItem

# Disease slug (URI local name) -> disease_id (1-30). generate_profiles.py 기준.
SLUG_TO_ID = {
    "DryEye": 1, "Blepharitis": 2, "AllergicConj": 3, "BacterialConj": 4,
    "Abrasion": 5, "CornealFB": 6, "Keratitis": 7, "HSV": 8, "Uveitis": 9,
    "Episcleritis": 10, "Scleritis": 11, "AACG": 12, "OAG": 13, "Cataract": 14,
    "AMD": 15, "DR": 16, "DME": 17, "RD": 18, "PVD": 19, "RVO": 20,
    "RAO": 21, "ON": 22, "TED": 23, "Keratoconus": 24, "Pterygium": 25,
    "Stye": 26, "Chalazion": 27, "TearDuct": 28, "ERM": 29, "MH": 30,
}

TRIAGE_ORDER = {"ER_NOW": 0, "SAME_DAY": 1, "URGENT": 2, "ROUTINE": 3, "SELF_CARE": 4}

Q_SCORE = """
PREFIX : <http://example.org/oph#>
SELECT ?disease ?diseaseKo ?diseaseEn ?triageLevel (SUM(?appliedW) AS ?score)
WHERE {
  GRAPH <http://example.org/graph/cases> {
    VALUES ?case { %s }
    ?case a :PatientCase ; :hasObservation ?obs .
    ?obs :observedEntity ?entity ; :status ?status .
    OPTIONAL { ?obs :onset ?onset . }
    OPTIONAL { ?obs :laterality ?lat . }
  }
  GRAPH <http://example.org/graph/profiles> {
    ?disease a :Disease ; :labelKo ?diseaseKo ; :labelEn ?diseaseEn ;
             :triageLevel ?triageLevel ; :hasProfile ?profile .
    ?profile :hasEvidence ?ei .
    ?ei :evidenceOf ?entity ; :weight ?w ; :polarity ?pol .
    OPTIONAL { ?ei :hasCondition ?cond . }
  }
  BIND(
    IF(?pol = :required_absent,
       IF(?status = :absent, ?w, 0),
       IF(?pol = :negative,
          IF(?status = :present, -?w, 0),
          IF(?status = :present, ?w, 0)
       )
    ) AS ?appliedW
  )
}
GROUP BY ?disease ?diseaseKo ?diseaseEn ?triageLevel
ORDER BY DESC(?score)
LIMIT 10
"""

Q_EVIDENCE = """
PREFIX : <http://example.org/oph#>
SELECT ?finding ?weight ?polarity ?obsStatus ?refNum ?refSource ?refTitle ?refURL
WHERE {
  GRAPH <http://example.org/graph/profiles> {
    VALUES ?disease { %s }
    ?disease :hasProfile ?profile .
    ?profile :hasEvidence ?ei .
    ?ei :evidenceOf ?finding ; :weight ?weight ; :polarity ?polarity ; :hasReference ?ref .
  }
  GRAPH <http://example.org/graph/references> {
    ?ref :refNumber ?refNum ; :refSource ?refSource ; :refTitle ?refTitle ; :refURL ?refURL .
  }
  OPTIONAL {
    GRAPH <http://example.org/graph/cases> {
      VALUES ?case { %s }
      ?case :hasObservation ?obs .
      ?obs :observedEntity ?finding ; :status ?obsStatus .
    }
  }
}
ORDER BY DESC(?weight)
"""


def _triage_uri_to_level(uri: str) -> str:
    if not uri:
        return "ROUTINE"
    local = uri_to_local_name(uri)
    return local if local in TRIAGE_ORDER else "ROUTINE"


def rank(case_id: str, top_k: int = 5, include_evidence: bool = True) -> list[RankingItem]:
    """
    case_id (e.g. Case_20260210_143052)로 Q-SCORE 실행 후 Top-k RankingItem 반환.
    case_id는 SPARQL에 :Case_XXX 형태로 넣으므로 'Case_20260210_143052' -> :Case_20260210_143052.
    """
    case_ref = f":{case_id}" if not case_id.startswith(":") else case_id
    q = Q_SCORE % case_ref
    rows = query(q)
    if not rows:
        return []

    items: list[RankingItem] = []
    for rank_num, row in enumerate(rows[: top_k], start=1):
        disease_uri = row.get("disease") or ""
        disease_ko = row.get("diseaseKo") or ""
        disease_en = row.get("diseaseEn") or ""
        triage_uri = row.get("triageLevel") or ""
        score = int(row.get("score") or 0)
        triage_level = _triage_uri_to_level(triage_uri)
        slug = uri_to_local_name(disease_uri).replace("Disease_", "")
        disease_id = SLUG_TO_ID.get(slug, 0)

        contributions: list[ContributionItem] = []
        disease_refs: list[dict] = []
        if include_evidence and disease_uri:
            disease_param = f"<{disease_uri}>" if disease_uri.startswith("http") else disease_uri
            evidence_q = Q_EVIDENCE % (disease_param, case_ref)
            try:
                ev_rows = query(evidence_q)
                for er in ev_rows:
                    finding = uri_to_local_name(er.get("finding") or "")
                    obs_status_uri = er.get("obsStatus") or ""
                    obs_status = uri_to_local_name(obs_status_uri) if obs_status_uri else "not_observed"
                    contributions.append(
                        ContributionItem(
                            finding=finding,
                            finding_ko=None,
                            weight=int(er.get("weight") or 0),
                            status=obs_status,
                            polarity=uri_to_local_name(er.get("polarity") or "") or None,
                            references=[{
                                "ref": er.get("refNum"),
                                "source": er.get("refSource"),
                                "title": er.get("refTitle"),
                                "url": str(er.get("refURL") or ""),
                            }],
                        )
                    )
                    if {"ref": er.get("refNum"), "source": er.get("refSource"), "title": er.get("refTitle"), "url": str(er.get("refURL") or "")} not in disease_refs:
                        disease_refs.append({
                            "ref": er.get("refNum"),
                            "source": er.get("refSource"),
                            "title": er.get("refTitle"),
                            "url": str(er.get("refURL") or ""),
                        })
            except Exception:
                pass

        items.append(
            RankingItem(
                rank=rank_num,
                disease=disease_ko,
                disease_en=disease_en,
                disease_id=disease_id,
                disease_uri=disease_uri,
                score=score,
                triage_level=triage_level,
                contributions=contributions,
                missing_but_typical=[],
                disease_references=disease_refs[:5],
                provenance_chain="Observation → EvidenceItem → Reference → URL",
            )
        )
    return items


def max_triage_level(ranking: list[RankingItem]) -> str:
    """랭킹에서 가장 긴급한 triage_level 반환."""
    if not ranking:
        return "ROUTINE"
    best = min(ranking, key=lambda r: TRIAGE_ORDER.get(r.triage_level, 99))
    return best.triage_level
