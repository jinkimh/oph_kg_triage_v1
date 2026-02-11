"""환경 설정 — FUSEKI_URL, 데이터 경로 등."""
import os
from pathlib import Path

# 프로젝트 루트 (src의 상위)
ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

# Fuseki
FUSEKI_URL = os.environ.get("FUSEKI_URL", "http://localhost:3030").rstrip("/")
FUSEKI_DATASET = os.environ.get("FUSEKI_DATASET", "oph")
FUSEKI_USER = os.environ.get("FUSEKI_USER", "admin")
FUSEKI_PASSWORD = os.environ.get("FUSEKI_PASSWORD", "admin")
FUSEKI_QUERY_URL = f"{FUSEKI_URL}/{FUSEKI_DATASET}/query"
FUSEKI_UPDATE_URL = f"{FUSEKI_URL}/{FUSEKI_DATASET}/update"
FUSEKI_DATA_URL = f"{FUSEKI_URL}/{FUSEKI_DATASET}/data"

# Named Graphs (NFR-205)
GRAPH_TBOX = "http://example.org/graph/tbox"
GRAPH_PROFILES = "http://example.org/graph/profiles"
GRAPH_REFERENCES = "http://example.org/graph/references"
GRAPH_CASES = "http://example.org/graph/cases"

# 데이터 파일
LEXICON_PATH = DATA_DIR / "lexicon.yaml"
CLUSTERS_PATH = DATA_DIR / "clusters.yaml"
SAFETY_GATE_QUESTIONS_PATH = DATA_DIR / "safety_gate_questions.yaml"
DISEASE_LIST_PATH = DATA_DIR / "disease_list_v1.csv"
SPARQL_QUERIES_PATH = DATA_DIR / "sparql" / "queries.sparql"

# 기타
LOG_LEVEL = os.environ.get("LOG_LEVEL", "info").upper()
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")

# OPH prefix (SPARQL/TTL)
OPH_PREFIX = "http://example.org/oph#"

# Adaptive Questioning (AQ)
AQ_P_STOP = float(os.environ.get("AQ_P_STOP", "0.75"))
AQ_DELTA_STOP = float(os.environ.get("AQ_DELTA_STOP", "0.20"))
AQ_MAX_Q = int(os.environ.get("AQ_MAX_Q", "7"))
AQ_SWITCH_NO_COUNT = int(os.environ.get("AQ_SWITCH_NO_COUNT", "2"))
AQ_TAU = float(os.environ.get("AQ_TAU", "1.0"))
AQ_TAU_DIFF = float(os.environ.get("AQ_TAU_DIFF", "1.0"))
AQ_LOW_INFO_THRESHOLD = int(os.environ.get("AQ_LOW_INFO_THRESHOLD", "2"))
AQ_MIN_REFINEMENT_Q = int(os.environ.get("AQ_MIN_REFINEMENT_Q", "2"))
AQ_MIN_SINGLE_SYMPTOM_Q = int(os.environ.get("AQ_MIN_SINGLE_SYMPTOM_Q", "2"))
