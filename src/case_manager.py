"""케이스 생성/저장 — CaseBuilder (Observation → TTL), CasePersister (Fuseki). DESIGN §3.5."""
from datetime import datetime
from .config import OPH_PREFIX
from .models import ObservationModel
from .sparql_client import post_case_ttl, query


def _escape_ttl_string(s: str) -> str:
    if s is None:
        return '""'
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def generate_case_id() -> str:
    """Case_YYYYMMDD_HHMMSS 형태 (단일 실행에서 유일)."""
    return f"Case_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


def observation_to_entity_uri(entity: str) -> str:
    """토큰 ID -> oph URI (Finding/ RiskFactor는 클래스 또는 개체)."""
    if not entity:
        return ""
    return f"{OPH_PREFIX}{entity}"


def build_case_ttl(case_id: str, observations: list[ObservationModel]) -> str:
    """
    PatientCase + Observation TTL 생성.
    observedEntity는 :Halo, :PainSevere 등 클래스 URI. status는 :present, :absent, :unknown.
    """
    lines = [
        f"@prefix : <{OPH_PREFIX}> .",
        f"@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
        f":{case_id} a :PatientCase ;",
        "    :hasObservation " + ", ".join(f":Obs_{case_id}_{i}" for i in range(len(observations))) + " .",
        "",
    ]
    for i, obs in enumerate(observations):
        uri = observation_to_entity_uri(obs.entity)
        local = obs.entity  # :Halo, :PainSevere
        status = obs.status if obs.status in ("present", "absent", "unknown") else "present"
        lines.append(f":Obs_{case_id}_{i} a :Observation ;")
        lines.append(f"    :observedEntity :{local} ;")
        lines.append(f"    :status :{status} ;")
        lines.append(f"    :confidence {obs.confidence:.2f}e0 ;")
        if obs.source_text:
            lines.append(f"    :sourceText {_escape_ttl_string(obs.source_text)} .")
        else:
            lines.append("    :sourceText \"\" .")
        lines.append("")
    return "\n".join(lines)


def persist_case(case_id: str, observations: list[ObservationModel]) -> None:
    """케이스 TTL을 Fuseki graph/cases에 적재."""
    ttl = build_case_ttl(case_id, observations)
    post_case_ttl(ttl)
