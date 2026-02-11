"""그래프 시각화 API — 서브그래프/경로/추적/매핑 점검, SPARQL 프록시."""
import csv
import re
from functools import lru_cache

from fastapi import APIRouter, HTTPException, Query

from .config import SPARQL_QUERIES_PATH, GRAPH_PROFILES, GRAPH_CASES, GRAPH_REFERENCES, DATA_DIR
from .sparql_client import query, uri_to_local_name
from .extractor import extract

router = APIRouter(prefix="/api/v1/graph", tags=["graph"])

OPH_PREFIX = "http://example.org/oph#"


def _ensure_oph_uri(value: str) -> str:
    """Disease_RD 또는 full URI -> full URI."""
    if value.startswith("http://"):
        return value
    if ":" in value and not value.startswith(":"):
        return value
    local = value.lstrip(":")
    return f"{OPH_PREFIX}{local}"


def _to_local_prefixed(uri: str) -> str:
    """http://example.org/oph#Disease_RD -> :Disease_RD"""
    local = uri.replace(OPH_PREFIX, ":")
    if not local.startswith(":"):
        local = ":" + local.lstrip(":")
    return local


def _sparql_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _resolve_disease_input(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        return _ensure_oph_uri(raw)
    if raw.startswith("http://") or raw.startswith("https://"):
        return raw
    if raw.startswith("Disease_") or raw.startswith(":Disease_"):
        return _ensure_oph_uri(raw)

    esc = _sparql_escape(raw)
    q_ko = f"""
    PREFIX : <{OPH_PREFIX}>
    SELECT ?disease
    WHERE {{
      GRAPH <{GRAPH_PROFILES}> {{
        ?disease a :Disease ; :labelKo ?name .
        FILTER(LCASE(STR(?name)) = LCASE("{esc}"))
      }}
    }}
    LIMIT 1
    """
    rows = query(q_ko)
    if rows:
        return str(rows[0].get("disease"))

    q_en = f"""
    PREFIX : <{OPH_PREFIX}>
    SELECT ?disease
    WHERE {{
      GRAPH <{GRAPH_PROFILES}> {{
        ?disease a :Disease ; :labelEn ?name .
        FILTER(LCASE(STR(?name)) = LCASE("{esc}"))
      }}
    }}
    LIMIT 1
    """
    rows = query(q_en)
    if rows:
        return str(rows[0].get("disease"))

    # disease_list의 국/영문 alias를 profiles의 질병 URI로 재해결
    lower = raw.lower()
    for row in _load_disease_list_rows():
        ko = (row.get("name_ko") or "").strip()
        en = (row.get("name_en") or "").strip()
        if not ko:
            continue
        if lower in {ko.lower(), en.lower()}:
            q_alias = f"""
            PREFIX : <{OPH_PREFIX}>
            SELECT ?disease
            WHERE {{
              GRAPH <{GRAPH_PROFILES}> {{
                ?disease a :Disease ; :labelKo ?name .
                FILTER(LCASE(STR(?name)) = LCASE("{_sparql_escape(ko)}"))
              }}
            }}
            LIMIT 1
            """
            alias_rows = query(q_alias)
            if alias_rows:
                return str(alias_rows[0].get("disease"))

    return _ensure_oph_uri(raw)


def _resolve_finding_input(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        return _ensure_oph_uri(raw)
    if raw.startswith("http://") or raw.startswith("https://"):
        return raw

    # exact match 우선: entity id 또는 label_ko/label_en
    try:
        from .extractor import _load_lexicon  # 지연 import

        lexicon = _load_lexicon()
        lower = raw.lower()
        if raw in lexicon:
            return _ensure_oph_uri(raw)
        for entity, info in lexicon.items():
            ko = str(info.get("label_ko") or "").strip().lower()
            en = str(info.get("label_en") or "").strip().lower()
            if lower and (lower == ko or lower == en):
                return _ensure_oph_uri(entity)
    except Exception:
        pass

    observations, _ = extract(raw)
    if observations:
        first = observations[0]
        if first.entity_uri:
            return first.entity_uri
        return _ensure_oph_uri(first.entity)
    return _ensure_oph_uri(raw)


def _resolve_subgraph_center(value: str) -> str:
    """
    KG 탐색 검색 입력(URI/local/한글 라벨)을 실제 center URI로 해석.
    우선순위: disease 매핑 -> finding 매핑 -> labelKo/labelEn 매핑 -> raw URI.
    """
    raw = (value or "").strip()
    if not raw:
        return _ensure_oph_uri(raw)
    if raw.startswith("http://") or raw.startswith("https://"):
        return raw
    if raw.startswith("Disease_") or raw.startswith(":Disease_"):
        return _ensure_oph_uri(raw)

    ensured = _ensure_oph_uri(raw)

    disease_uri = _resolve_disease_input(raw)
    if disease_uri and disease_uri != ensured:
        return disease_uri

    finding_uri = _resolve_finding_input(raw)
    if finding_uri and finding_uri != ensured:
        return finding_uri

    esc = _sparql_escape(raw)
    q_label = f"""
    PREFIX : <{OPH_PREFIX}>
    SELECT ?node
    WHERE {{
      {{
        GRAPH <{GRAPH_PROFILES}> {{
          ?node :labelKo ?name .
          FILTER(LCASE(STR(?name)) = LCASE("{esc}"))
        }}
      }}
      UNION
      {{
        GRAPH <{GRAPH_PROFILES}> {{
          ?node :labelEn ?name .
          FILTER(LCASE(STR(?name)) = LCASE("{esc}"))
        }}
      }}
    }}
    LIMIT 1
    """
    try:
        rows = query(q_label)
        if rows and rows[0].get("node"):
            return str(rows[0].get("node"))
    except Exception:
        pass

    return ensured


def _parse_queries_file() -> dict:
    """queries.sparql에서 블록별로 파싱 (주석 # ========== Q-XXX 로 구분)."""
    path = SPARQL_QUERIES_PATH
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    blocks = re.split(r"\n# =+ (Q-\w+).*?\n", text)
    out = {}
    for i in range(1, len(blocks), 2):
        if i + 1 < len(blocks):
            out[blocks[i].strip()] = blocks[i + 1].strip()
    return out


@lru_cache(maxsize=1)
def _load_disease_list_rows() -> list[dict]:
    path = DATA_DIR / "disease_list_v1.csv"
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=1)
def _load_lexicon_tokens() -> dict:
    try:
        from .extractor import _load_lexicon  # 지연 import

        return _load_lexicon() or {}
    except Exception:
        return {}


def _guess_node_type(uri: str) -> str:
    local = uri_to_local_name(uri)
    if local.startswith("Disease_"):
        return "Disease"
    if local.startswith("Profile_"):
        return "ScoringProfile"
    if local.startswith("EI_"):
        return "EvidenceItem"
    if local.startswith("Ref_") or uri.startswith("http://") and "#" not in uri:
        return "Reference"
    if local.startswith("Case_"):
        return "PatientCase"
    return "Finding"


def _build_graph_from_paths(paths: list[dict]) -> dict:
    nodes: dict[str, dict] = {}
    edges: dict[str, dict] = {}
    for step in paths:
        start = str(step.get("start") or "").strip()
        predicate = str(step.get("predicate") or "").strip()
        end = str(step.get("end") or "").strip()
        if not start or not predicate or not end:
            continue
        if start not in nodes:
            nodes[start] = {"id": start, "uri": start, "type": _guess_node_type(start)}
        if end not in nodes:
            nodes[end] = {"id": end, "uri": end, "type": _guess_node_type(end)}
        edge_id = f"{start}-{predicate}-{end}"
        if edge_id not in edges:
            edges[edge_id] = {"id": edge_id, "source": start, "target": end, "predicate": predicate}
    return {"nodes": list(nodes.values()), "edges": list(edges.values())}


@router.get("/subgraph")
def get_subgraph(
    node_uri: str = Query(..., description="Center node URI or local name, e.g. Disease_RD"),
    depth: int = Query(2, ge=1, le=3),
) -> dict:
    """
    노드 중심 서브그래프 (Cytoscape.js 호환).
    Q-SUBGRAPH 기반; depth=1 또는 2.
    """
    uri = _resolve_subgraph_center(node_uri)
    # VALUES ?center { :Disease_RD } 기반. depth 1/2/3 단계 확장.
    local = uri.replace(OPH_PREFIX, ":")
    if not local.startswith(":"):
        local = ":" + local

    if depth == 1:
        q = f"""
        PREFIX : <{OPH_PREFIX}>
        SELECT ?s ?p ?o ?sType ?oType
        WHERE {{
          GRAPH <{GRAPH_PROFILES}> {{
          VALUES ?center {{ {local} }}
          ?center ?p ?o .
          BIND(?center AS ?s)
          }}
          OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?s a ?sType . }} }}
          OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?o a ?oType . }} }}
          OPTIONAL {{ GRAPH <{GRAPH_REFERENCES}> {{ ?o a ?oType . }} }}
        }}
        """
    elif depth == 2:
        q = f"""
        PREFIX : <{OPH_PREFIX}>
        SELECT ?s ?p ?o ?sType ?oType
        WHERE {{
          GRAPH <{GRAPH_PROFILES}> {{
          {{
            VALUES ?center {{ {local} }}
            ?center ?p1 ?mid .
            BIND(?center AS ?s) . BIND(?p1 AS ?p) . BIND(?mid AS ?o)
          }}
          UNION
          {{
            VALUES ?center {{ {local} }}
            ?center ?p1 ?mid . ?mid ?p2 ?leaf .
            BIND(?mid AS ?s) . BIND(?p2 AS ?p) . BIND(?leaf AS ?o)
          }}
          }}
          OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?s a ?sType . }} }}
          OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?o a ?oType . }} }}
          OPTIONAL {{ GRAPH <{GRAPH_REFERENCES}> {{ ?o a ?oType . }} }}
        }}
        """
    else:
        q = f"""
        PREFIX : <{OPH_PREFIX}>
        SELECT ?s ?p ?o ?sType ?oType
        WHERE {{
          GRAPH <{GRAPH_PROFILES}> {{
          {{
            VALUES ?center {{ {local} }}
            ?center ?p1 ?mid .
            BIND(?center AS ?s) . BIND(?p1 AS ?p) . BIND(?mid AS ?o)
          }}
          UNION
          {{
            VALUES ?center {{ {local} }}
            ?center ?p1 ?mid . ?mid ?p2 ?leaf .
            BIND(?mid AS ?s) . BIND(?p2 AS ?p) . BIND(?leaf AS ?o)
          }}
          UNION
          {{
            VALUES ?center {{ {local} }}
            ?center ?p1 ?mid . ?mid ?p2 ?leaf . ?leaf ?p3 ?deep .
            BIND(?leaf AS ?s) . BIND(?p3 AS ?p) . BIND(?deep AS ?o)
          }}
          }}
          OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?s a ?sType . }} }}
          OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?o a ?oType . }} }}
          OPTIONAL {{ GRAPH <{GRAPH_REFERENCES}> {{ ?o a ?oType . }} }}
        }}
        """
    # Run against profiles + cases (subgraph may span both)
    try:
        rows = query(q)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))

    # 중심 노드가 object로만 연결된 경우(예: Finding)에도 탐색 가능하도록 incoming fallback 제공
    if not rows:
        if depth == 1:
            q_fallback = f"""
            PREFIX : <{OPH_PREFIX}>
            SELECT ?s ?p ?o ?sType ?oType
            WHERE {{
              GRAPH <{GRAPH_PROFILES}> {{
                VALUES ?center {{ {local} }}
                ?src ?p ?center .
                BIND(?src AS ?s)
                BIND(?center AS ?o)
              }}
              OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?s a ?sType . }} }}
              OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?o a ?oType . }} }}
              OPTIONAL {{ GRAPH <{GRAPH_REFERENCES}> {{ ?o a ?oType . }} }}
            }}
            """
        else:
            q_fallback = f"""
            PREFIX : <{OPH_PREFIX}>
            SELECT ?s ?p ?o ?sType ?oType
            WHERE {{
              GRAPH <{GRAPH_PROFILES}> {{
                {{
                  VALUES ?center {{ {local} }}
                  ?src ?p1 ?center .
                  BIND(?src AS ?s)
                  BIND(?p1 AS ?p)
                  BIND(?center AS ?o)
                }}
                UNION
                {{
                  VALUES ?center {{ {local} }}
                  ?src ?p1 ?center .
                  ?up ?p2 ?src .
                  BIND(?up AS ?s)
                  BIND(?p2 AS ?p)
                  BIND(?src AS ?o)
                }}
                UNION
                {{
                  VALUES ?center {{ {local} }}
                  ?src ?p1 ?center .
                  ?src ?p2 ?down .
                  FILTER(?down != ?center)
                  BIND(?src AS ?s)
                  BIND(?p2 AS ?p)
                  BIND(?down AS ?o)
                }}
              }}
              OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?s a ?sType . }} }}
              OPTIONAL {{ GRAPH <{GRAPH_PROFILES}> {{ ?o a ?oType . }} }}
              OPTIONAL {{ GRAPH <{GRAPH_REFERENCES}> {{ ?o a ?oType . }} }}
            }}
            """
        try:
            rows = query(q_fallback)
        except Exception:
            rows = []

    nodes = {}
    edges = []
    for r in rows:
        s, p, o = r.get("s"), r.get("p"), r.get("o")
        if not all([s, p, o]):
            continue
        stype = r.get("sType") or "rdfs:Resource"
        otype = r.get("oType") or "rdfs:Resource"
        nodes[str(s)] = {"uri": s, "type": str(stype)}
        nodes[str(o)] = {"uri": o, "type": str(otype)}
        edges.append({"source": str(s), "target": str(o), "predicate": str(p)})

    return {
        "nodes": [{"id": k, **v} for k, v in nodes.items()],
        "edges": [{"id": f"{e['source']}-{e['predicate']}-{e['target']}", **e} for e in edges],
    }


@router.get("/path")
def get_path(
    start: str = Query(..., description="Start node URI or local name"),
    end: str = Query(..., description="End node URI or local name"),
) -> dict:
    """두 노드 간 1홉 경로. Q-PATH 기반."""
    start_uri = _ensure_oph_uri(start)
    end_uri = _ensure_oph_uri(end)
    s_local = start_uri.replace(OPH_PREFIX, ":").lstrip(":") or "Case_S1"
    e_local = end_uri.replace(OPH_PREFIX, ":").lstrip(":") or "Disease_RD"

    q = f"""
    PREFIX : <{OPH_PREFIX}>
    SELECT ?start ?p ?end
    WHERE {{
      GRAPH <{GRAPH_PROFILES}> {{
        VALUES (?start ?end) {{ (:{s_local} :{e_local}) }}
        ?start ?p ?end .
      }}
    }}
    """
    try:
        rows_profiles = query(q)
    except Exception:
        rows_profiles = []
    if not rows_profiles:
        q_cases = f"""
        PREFIX : <{OPH_PREFIX}>
        SELECT ?start ?p ?end
        WHERE {{
          GRAPH <{GRAPH_CASES}> {{
            VALUES (?start ?end) {{ (:{s_local} :{e_local}) }}
            ?start ?p ?end .
          }}
        }}
        """
        try:
            rows_profiles = query(q_cases)
        except Exception:
            pass
    return {"paths": [{"start": r.get("start"), "predicate": r.get("p"), "end": r.get("end")} for r in rows_profiles]}


@router.get("/trace/symptom-disease")
def trace_symptom_disease(
    finding: str = Query(..., description="Finding node URI or local name, e.g. Glare"),
    disease: str | None = Query(None, description="Optional disease URI/local name, e.g. Disease_Cataract"),
    limit: int = Query(30, ge=1, le=200),
) -> dict:
    """
    증세(Finding) -> EvidenceItem -> Profile -> Disease 추적 결과.
    질병이 주어지면 해당 질병으로 필터링, 아니면 연결된 질병 전체를 반환.
    """
    finding_uri = _resolve_finding_input(finding)
    disease_filter_uri = _resolve_disease_input(disease) if disease else None
    return _trace_disease_finding(
        finding_uri=finding_uri,
        disease_uri=disease_filter_uri,
        finding_input=finding,
        disease_input=disease,
        limit=limit,
    )


@router.get("/trace/disease-symptom")
def trace_disease_symptom(
    disease: str = Query(..., description="Disease node URI or local name, e.g. Disease_Cataract"),
    finding: str | None = Query(None, description="Optional finding URI/local name, e.g. Glare"),
    limit: int = Query(30, ge=1, le=200),
) -> dict:
    """
    질병(Disease) -> Profile -> EvidenceItem -> 증세(Finding) 추적 결과.
    증세가 주어지면 해당 증세로 필터링, 아니면 연결된 증세 전체를 반환.
    """
    disease_uri = _resolve_disease_input(disease)
    finding_filter_uri = _resolve_finding_input(finding) if finding else None
    return _trace_disease_finding(
        finding_uri=finding_filter_uri,
        disease_uri=disease_uri,
        finding_input=finding,
        disease_input=disease,
        limit=limit,
    )


def _trace_disease_finding(
    *,
    finding_uri: str | None,
    disease_uri: str | None,
    finding_input: str | None,
    disease_input: str | None,
    limit: int,
) -> dict:
    finding_filter = ""
    disease_filter = ""
    if finding_uri:
        finding_filter = f"VALUES ?finding {{ {_to_local_prefixed(finding_uri)} }}"
    if disease_uri:
        disease_filter = f"VALUES ?disease {{ {_to_local_prefixed(disease_uri)} }}"

    q = f"""
    PREFIX : <{OPH_PREFIX}>
    SELECT ?disease ?diseaseKo ?diseaseEn ?triageLevel ?profile ?ei ?finding ?weight ?polarity ?ref ?refSource ?refTitle ?refURL
    WHERE {{
      GRAPH <{GRAPH_PROFILES}> {{
        {disease_filter}
        {finding_filter}
        ?disease a :Disease ; :labelKo ?diseaseKo ; :labelEn ?diseaseEn ; :triageLevel ?triageLevel ; :hasProfile ?profile .
        ?profile :hasEvidence ?ei .
        ?ei :evidenceOf ?finding ; :weight ?weight ; :polarity ?polarity .
        OPTIONAL {{ ?ei :hasReference ?ref . }}
      }}
      OPTIONAL {{
        GRAPH <{GRAPH_REFERENCES}> {{
          ?ref :refSource ?refSource ; :refTitle ?refTitle ; :refURL ?refURL .
        }}
      }}
    }}
    ORDER BY DESC(?weight) ?diseaseKo
    LIMIT {limit}
    """
    try:
        rows = query(q)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))

    traces = []
    all_paths: list[dict] = []
    for r in rows:
        resolved_disease_uri = str(r.get("disease") or "")
        disease_ko = str(r.get("diseaseKo") or uri_to_local_name(resolved_disease_uri))
        triage_uri = str(r.get("triageLevel") or "")
        profile_uri = str(r.get("profile") or "")
        evidence_uri = str(r.get("ei") or "")
        resolved_finding_uri = str(r.get("finding") or "")
        ref_uri = str(r.get("ref") or r.get("refURL") or "")
        trace = {
            "disease_uri": resolved_disease_uri,
            "disease": disease_ko,
            "disease_en": r.get("diseaseEn"),
            "triage_level": uri_to_local_name(triage_uri),
            "profile_uri": profile_uri,
            "evidence_item_uri": evidence_uri,
            "finding_uri": resolved_finding_uri,
            "finding": uri_to_local_name(resolved_finding_uri),
            "weight": r.get("weight"),
            "polarity": uri_to_local_name(str(r.get("polarity") or "")),
            "reference": {
                "source": r.get("refSource"),
                "title": r.get("refTitle"),
                "url": r.get("refURL"),
            },
            "path": [
                {"start": resolved_disease_uri, "predicate": f"{OPH_PREFIX}hasProfile", "end": profile_uri},
                {"start": profile_uri, "predicate": f"{OPH_PREFIX}hasEvidence", "end": evidence_uri},
                {"start": evidence_uri, "predicate": f"{OPH_PREFIX}evidenceOf", "end": resolved_finding_uri},
            ],
        }
        if ref_uri:
            trace["path"].append({"start": evidence_uri, "predicate": f"{OPH_PREFIX}hasReference", "end": ref_uri})
        traces.append(trace)
        all_paths.extend(trace["path"])

    return {
        "query": {
            "finding_input": finding_input,
            "finding": finding_uri,
            "disease_input": disease_input,
            "disease": disease_uri,
            "limit": limit,
        },
        "count": len(traces),
        "traces": traces,
        "graph": _build_graph_from_paths(all_paths),
    }


@router.get("/mapping/coverage")
def mapping_coverage() -> dict:
    """
    한/영 매핑 커버리지 점검.
    - lexicon 토큰 label_ko/label_en 존재 여부
    - disease_list 항목 name_ko/name_en 존재 여부
    - profiles 그래프의 Disease/Finding가 로컬 매핑에 있는지 교차검증
    """
    lexicon = _load_lexicon_tokens()
    csv_rows = _load_disease_list_rows()

    lexicon_ids = set(lexicon.keys())
    missing_ko = sorted([entity for entity, info in lexicon.items() if not str(info.get("label_ko") or "").strip()])
    missing_en = sorted([entity for entity, info in lexicon.items() if not str(info.get("label_en") or "").strip()])

    csv_by_ko: dict[str, dict] = {}
    disease_missing_ko: list[str] = []
    disease_missing_en: list[str] = []
    for row in csv_rows:
        ko = str(row.get("name_ko") or "").strip()
        en = str(row.get("name_en") or "").strip()
        if not ko:
            disease_missing_ko.append(str(row.get("id") or ""))
            continue
        if not en:
            disease_missing_en.append(ko)
        csv_by_ko[ko.lower()] = row

    q_disease = f"""
    PREFIX : <{OPH_PREFIX}>
    SELECT ?disease ?labelKo ?labelEn
    WHERE {{
      GRAPH <{GRAPH_PROFILES}> {{
        ?disease a :Disease .
        OPTIONAL {{ ?disease :labelKo ?labelKo . }}
        OPTIONAL {{ ?disease :labelEn ?labelEn . }}
      }}
    }}
    """
    q_finding = f"""
    PREFIX : <{OPH_PREFIX}>
    SELECT DISTINCT ?finding ?labelKo ?labelEn
    WHERE {{
      GRAPH <{GRAPH_PROFILES}> {{
        ?ei a :EvidenceItem ; :evidenceOf ?finding .
        OPTIONAL {{ ?finding :labelKo ?labelKo . }}
        OPTIONAL {{ ?finding :labelEn ?labelEn . }}
      }}
    }}
    """
    try:
        disease_rows = query(q_disease)
        finding_rows = query(q_finding)
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))

    ttl_disease_count = 0
    ttl_disease_missing_ko: list[str] = []
    ttl_disease_missing_en: list[str] = []
    ttl_disease_missing_in_csv: list[str] = []
    ttl_disease_en_mismatch: list[dict] = []

    for row in disease_rows:
        ttl_disease_count += 1
        disease_uri = str(row.get("disease") or "")
        disease_local = uri_to_local_name(disease_uri)
        ko = str(row.get("labelKo") or "").strip()
        en = str(row.get("labelEn") or "").strip()
        if not ko:
            ttl_disease_missing_ko.append(disease_local)
        if not en:
            ttl_disease_missing_en.append(disease_local)
        if not ko:
            continue
        csv_row = csv_by_ko.get(ko.lower())
        if not csv_row:
            ttl_disease_missing_in_csv.append(disease_local)
            continue
        csv_en = str(csv_row.get("name_en") or "").strip()
        if en and csv_en and en.lower() != csv_en.lower():
            ttl_disease_en_mismatch.append(
                {
                    "disease": disease_local,
                    "name_ko": ko,
                    "profiles_label_en": en,
                    "csv_name_en": csv_en,
                }
            )

    ttl_finding_ids: set[str] = set()
    ttl_findings_missing_ko: list[str] = []
    ttl_findings_missing_en: list[str] = []
    for row in finding_rows:
        finding_uri = str(row.get("finding") or "")
        local = uri_to_local_name(finding_uri)
        if not local:
            continue
        ttl_finding_ids.add(local)
        if not str(row.get("labelKo") or "").strip():
            ttl_findings_missing_ko.append(local)
        if not str(row.get("labelEn") or "").strip():
            ttl_findings_missing_en.append(local)

    findings_missing_in_lexicon = sorted(ttl_finding_ids - lexicon_ids)
    lexicon_unused_in_profiles = sorted(lexicon_ids - ttl_finding_ids)

    return {
        "status": "ok",
        "lexicon": {
            "total_tokens": len(lexicon_ids),
            "missing_label_ko": missing_ko,
            "missing_label_en": missing_en,
        },
        "disease_catalog": {
            "total_rows": len(csv_rows),
            "missing_name_ko": disease_missing_ko,
            "missing_name_en": disease_missing_en,
        },
        "profiles": {
            "disease_count": ttl_disease_count,
            "finding_count": len(ttl_finding_ids),
            "disease_missing_label_ko": sorted(ttl_disease_missing_ko),
            "disease_missing_label_en": sorted(ttl_disease_missing_en),
            "finding_missing_label_ko": sorted(set(ttl_findings_missing_ko)),
            "finding_missing_label_en": sorted(set(ttl_findings_missing_en)),
        },
        "cross_check": {
            "profiles_disease_missing_in_csv": sorted(ttl_disease_missing_in_csv),
            "profiles_disease_en_mismatch_vs_csv": sorted(ttl_disease_en_mismatch, key=lambda x: str(x.get("disease"))),
            "profiles_finding_missing_in_lexicon": findings_missing_in_lexicon,
            "lexicon_tokens_unused_in_profiles": lexicon_unused_in_profiles,
        },
    }


@router.get("/sparql")
def sparql_proxy(
    query_text: str = Query(..., description="SPARQL SELECT query (URL-encoded)"),
) -> dict:
    """SPARQL SELECT 프록시 (관리자용)."""
    if not query_text.strip().upper().startswith("SELECT"):
        raise HTTPException(status_code=400, detail="Only SELECT queries allowed")
    try:
        rows = query(query_text)
        return {"results": rows}
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))
