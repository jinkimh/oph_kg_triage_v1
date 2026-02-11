"""SPARQL 클라이언트 — Fuseki query/update 및 Named Graph 데이터 추가."""
import base64
import logging
import urllib.error
import urllib.parse
import urllib.request

from .config import (
    FUSEKI_QUERY_URL,
    FUSEKI_DATA_URL,
    GRAPH_CASES,
    FUSEKI_USER,
    FUSEKI_PASSWORD,
)

logger = logging.getLogger(__name__)


def _parse_binding(b):
    """SPARQL JSON 결과의 binding 한 개를 Python 값으로."""
    if "value" not in b:
        return None
    v = b["value"]
    typ = b.get("type", "")
    if typ == "uri":
        return v
    if typ == "literal":
        # 정수: 양수/음수 모두 처리
        if v.lstrip("-").isdigit() and v.count("-") <= 1:
            return int(v)
        # 실수: 양수/음수 모두 처리
        stripped = v.lstrip("-")
        if stripped.replace(".", "", 1).isdigit() and "." in stripped:
            try:
                return float(v)
            except ValueError:
                pass
        return v
    return v


def _json_results_to_rows(data: dict) -> list[dict]:
    """SPARQL JSON 결과를 행 리스트로 변환."""
    bindings = data.get("results", {}).get("bindings", [])
    return [
        {k: _parse_binding(v) for k, v in row.items()}
        for row in bindings
    ]


def query(select_query: str, timeout: int = 30) -> list[dict]:
    """
    SELECT 쿼리 실행. 반환: list of dict (변수명 -> 값).
    """
    q = select_query.strip().upper()
    if not (q.startswith("SELECT") or (q.startswith("PREFIX") and "SELECT" in q)):
        raise ValueError("Only SELECT queries are supported")
    req = urllib.request.Request(
        FUSEKI_QUERY_URL,
        data=select_query.encode("utf-8"),
        headers={"Accept": "application/sparql-results+json", "Content-Type": "application/sparql-query"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            import json
            data = json.loads(resp.read().decode("utf-8"))
            return _json_results_to_rows(data)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8") if e.fp else ""
        logger.exception("SPARQL query failed: %s %s", e.code, body)
        raise RuntimeError(f"SPARQL query failed: {e.code}") from e
    except urllib.error.URLError as e:
        logger.exception("Fuseki unreachable: %s", e)
        raise RuntimeError("Fuseki unreachable") from e


def uri_to_local_name(uri: str) -> str:
    """http://example.org/oph#Disease_RD -> Disease_RD"""
    if not uri:
        return ""
    if "#" in uri:
        return uri.split("#")[-1]
    return uri.split("/")[-1]


def _fuseki_auth_headers() -> dict:
    """Fuseki Basic auth 헤더 (쓰기 시 401 방지)."""
    if not FUSEKI_USER and not FUSEKI_PASSWORD:
        return {}
    raw = f"{FUSEKI_USER}:{FUSEKI_PASSWORD}"
    b64 = base64.b64encode(raw.encode()).decode()
    return {"Authorization": f"Basic {b64}"}


def post_data_to_graph(graph_uri: str, turtle_content: str, timeout: int = 30) -> None:
    """
    Named Graph에 TTL 데이터 추가 (POST).
    """
    url = f"{FUSEKI_DATA_URL}?graph={urllib.parse.quote(graph_uri, safe='')}"
    headers = {"Content-Type": "text/turtle", **_fuseki_auth_headers()}
    req = urllib.request.Request(url, data=turtle_content.encode("utf-8"), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status not in (200, 201, 204):
                raise RuntimeError(f"Fuseki POST returned {resp.status}")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8") if e.fp else ""
        logger.exception("Fuseki POST failed: %s %s", e.code, body)
        raise RuntimeError(f"Fuseki POST failed: {e.code}") from e
    except urllib.error.URLError as e:
        logger.exception("Fuseki unreachable: %s", e)
        raise RuntimeError("Fuseki unreachable") from e


def post_case_ttl(turtle_content: str) -> None:
    """케이스 TTL을 graph/cases에 적재."""
    post_data_to_graph(GRAPH_CASES, turtle_content)
