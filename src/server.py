"""FastAPI 서버 — /api/v1/triage, /safety-gate, /diseases, /health. DESIGN §4."""
import logging
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .models import (
    TriageRequest,
    TriageResponse,
    ObservationModel,
    SafetyGateRequest,
    SafetyGateApiResponse,
    SafetyGateResult,
    FinalTriage,
    HealthResponse,
    ShaclValidateRequest,
    ShaclValidateResponse,
    AQStartRequest,
    AQStartResponse,
    AQAnswerRequest,
    AQAnswerResponse,
    AQSessionResponse,
    AQFinalizeRequest,
    AQFinalizeResponse,
)
from .extractor import extract
from .safety_gate import get_questions_for_clusters, process_responses
from .case_manager import generate_case_id, persist_case
from .ranker import rank, max_triage_level
from .sparql_client import query
from .graph_api import router as graph_router
from .adaptive_questioning import aq_engine
from .patient_summary import summarize_patient_statement

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Oph Triage KG API",
    version="1.0.0",
    description="안과 트리아지 지식그래프 API",
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(graph_router)


def _check_fuseki() -> str:
    """Fuseki 연결 확인. 'ok' or error message."""
    try:
        q = "SELECT (1 AS ?one) WHERE {}"
        query(q)
        return "ok"
    except Exception as e:
        return str(e)


@app.get("/api/v1/health", response_model=HealthResponse)
def health():
    """헬스체크 — Fuseki 연결 여부."""
    fuseki = _check_fuseki()
    return HealthResponse(status="ok" if fuseki == "ok" else "degraded", fuseki=fuseki)


@app.get("/api/v1/debug/lexicon")
def debug_lexicon():
    """렉시콘 경로 및 테스트 추출 결과 (문제 해결용)."""
    from .config import LEXICON_PATH, DATA_DIR
    from .extractor import extract, _lexicon_path
    path = _lexicon_path()
    try:
        obs, clusters = extract("눈이 부시고, 아파요")
        return {
            "lexicon_path": str(path),
            "lexicon_exists": path.exists(),
            "test_extract_observations": len(obs),
            "test_extract_entities": [o.entity for o in obs],
            "test_extract_clusters": clusters,
        }
    except Exception as e:
        logger.exception("debug_lexicon: %s", e)
        return {"lexicon_path": str(path), "lexicon_exists": path.exists(), "error": str(e)}


@app.post("/api/v1/triage", response_model=TriageResponse)
def triage(req: TriageRequest):
    """
    전체 파이프라인: 텍스트 → 추출 → SafetyGate(선택) → 케이스 저장 → 스코어링 → 응답.
    """
    if req.text and req.observations:
        raise HTTPException(status_code=400, detail="Provide either 'text' or 'observations', not both.")
    if not req.text and not req.observations:
        raise HTTPException(status_code=400, detail="Provide 'text' or 'observations'.")

    observations: list[ObservationModel] = []
    activated_cluster_ids: list[str] = []

    if req.text:
        observations, activated_cluster_ids = extract(req.text)
    else:
        observations = req.observations or []
        try:
            lex = _load_lexicon_for_clusters()
            for obs in observations:
                for cid in lex.get(obs.entity, {}).get("cluster", []):
                    if cid not in activated_cluster_ids:
                        activated_cluster_ids.append(cid)
        except Exception:
            pass

    # SafetyGate: 응답이 있으면 처리
    safety_gate_result: Optional[SafetyGateResult] = None
    if req.safety_gate_responses:
        cluster_items = get_questions_for_clusters(activated_cluster_ids)
        safety_gate_result = process_responses(cluster_items, req.safety_gate_responses)

    case_id = generate_case_id()
    ranking: list = []
    fuseki_warning: Optional[str] = None
    if observations:
        try:
            persist_case(case_id, observations)
            try:
                ranking = rank(case_id, top_k=req.top_k, include_evidence=True)
            except Exception as e:
                logger.exception("Rank failed: %s", e)
        except Exception as e:
            logger.exception("Case persist failed (Fuseki down?): %s", e)
            fuseki_warning = (
                "Fuseki 연결 또는 인증 실패로 순위를 계산하지 못했습니다. "
                "Fuseki 기동 후 scripts/init_data.sh 로 데이터 적재하고, "
                "API 실행 시 FUSEKI_URL=http://localhost:3030, FUSEKI_PASSWORD=admin 을 설정하세요."
            )

    # final_triage: SafetyGate 우선 (OR-105)
    triage_level = "ROUTINE"
    primary_concern = None
    if safety_gate_result and safety_gate_result.routing_decision:
        triage_level = safety_gate_result.routing_decision
        if safety_gate_result.triggered_questions:
            primary_concern = safety_gate_result.triggered_questions[0].get("risk_diseases", [{}])[0].get("name_ko")
    elif ranking:
        triage_level = max_triage_level(ranking)
        primary_concern = ranking[0].disease if ranking else None

    labels = {"ER_NOW": "즉시 응급실", "SAME_DAY": "당일 진료", "URGENT": "긴급", "ROUTINE": "일반", "SELF_CARE": "자가관리"}
    final_triage = FinalTriage(
        level=triage_level,
        label_ko=labels.get(triage_level),
        source="safety_gate" if (safety_gate_result and safety_gate_result.safety_gate_triggered) else "scoring",
        primary_concern=primary_concern,
    )

    return TriageResponse(
        case_id=case_id,
        extracted_observations=observations,
        activated_clusters=activated_cluster_ids,
        safety_gate=safety_gate_result,
        ranking=ranking,
        final_triage=final_triage,
        patient_summary=summarize_patient_statement(req.text, observations),
        warning=fuseki_warning,
    )


@app.post("/api/v1/triage/start", response_model=AQStartResponse)
def triage_start(req: AQStartRequest):
    """AQ 세션 시작: 초기 랭킹 + 다음 질문 반환."""
    if req.text and req.observations:
        raise HTTPException(status_code=400, detail="Provide either 'text' or 'observations', not both.")
    if not req.text and not req.observations:
        raise HTTPException(status_code=400, detail="Provide 'text' or 'observations'.")

    observations: list[ObservationModel] = []
    active_clusters: list[str] = []
    if req.text:
        observations, active_clusters = extract(req.text)
    else:
        observations = req.observations or []
        try:
            lex = _load_lexicon_for_clusters()
            for obs in observations:
                for cid in lex.get(obs.entity, {}).get("cluster", []):
                    if cid not in active_clusters:
                        active_clusters.append(cid)
        except Exception:
            pass
    return aq_engine.start(req=req, observations=observations, active_clusters=active_clusters)


@app.post("/api/v1/triage/answer", response_model=AQAnswerResponse)
def triage_answer(req: AQAnswerRequest):
    """AQ 질문 답변 반영: 랭킹/가설/다음 질문 갱신."""
    try:
        return aq_engine.answer(req)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=409, detail=str(e))


@app.get("/api/v1/triage/session/{session_id}", response_model=AQSessionResponse)
def triage_session(session_id: str):
    """AQ 세션 조회."""
    try:
        return aq_engine.get_session(session_id)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/v1/triage/finalize", response_model=AQFinalizeResponse)
def triage_finalize(req: AQFinalizeRequest):
    """AQ 세션 종료 및 최종 결과 반환."""
    try:
        return aq_engine.finalize(req.session_id)
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))


def _load_lexicon_for_clusters():
    """SafetyGate에서 observation entity -> cluster 사용을 위한 lexicon (cluster 필드만)."""
    import yaml
    from .config import LEXICON_PATH, DATA_DIR
    path = LEXICON_PATH if LEXICON_PATH.exists() else DATA_DIR / "lexicon.yaml"
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("tokens", {})


@app.post("/api/v1/safety-gate", response_model=SafetyGateApiResponse)
def safety_gate(req: SafetyGateRequest):
    """활성 클러스터에 해당하는 레드플래그 질문 세트 반환."""
    from .extractor import _load_lexicon
    lexicon = _load_lexicon()
    activated: list[str] = []
    for obs in req.observations:
        for cid in lexicon.get(obs.entity, {}).get("cluster", []):
            if cid not in activated:
                activated.append(cid)
    items = get_questions_for_clusters(activated)
    return SafetyGateApiResponse(activated_clusters=items)


@app.post("/api/v1/validate", response_model=ShaclValidateResponse)
def validate_shacl(req: ShaclValidateRequest = ShaclValidateRequest()):
    """SHACL 검증. body에 ttl 없으면 data/ttl/profiles.ttl 검증. 실패 시 422."""
    from .config import DATA_DIR
    from .shacl_validator import validate
    if req.ttl:
        data = req.ttl
    else:
        path = DATA_DIR / "ttl" / "profiles.ttl"
        if not path.exists():
            raise HTTPException(status_code=404, detail="profiles.ttl not found")
        data = path.read_text(encoding="utf-8")
    try:
        conforms, report = validate(data, data_format="turtle")
    except Exception as e:
        logger.exception("SHACL validation error: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
    if not conforms:
        raise HTTPException(status_code=422, detail={"conforms": False, "report": report})
    return ShaclValidateResponse(conforms=True, report=report)


@app.get("/api/v1/diseases")
def diseases():
    """질환 목록 (disease_list_v1.csv)."""
    import csv
    from .config import DISEASE_LIST_PATH, DATA_DIR
    path = DISEASE_LIST_PATH if DISEASE_LIST_PATH.exists() else DATA_DIR / "disease_list_v1.csv"
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.server:app", host="0.0.0.0", port=8000, reload=True)
