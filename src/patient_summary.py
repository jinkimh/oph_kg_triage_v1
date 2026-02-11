"""환자 진술 요약 생성 유틸."""

from __future__ import annotations

from typing import Optional

from .models import ObservationModel


def _uniq(items: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for item in items:
        key = item.strip()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(key)
    return out


def _label(obs: ObservationModel) -> str:
    return obs.label_ko or obs.entity


def _is_aq_obs(obs: ObservationModel) -> bool:
    return bool(obs.source_text and obs.source_text.startswith("[AQ]"))


def summarize_patient_statement(text: Optional[str], observations: list[ObservationModel]) -> Optional[str]:
    """초기 진술과 관찰값을 사람이 읽기 쉬운 한 줄 요약으로 변환."""
    clean_text = (text or "").strip()
    if not clean_text and not observations:
        return None

    init_present = _uniq([_label(o) for o in observations if o.status == "present" and not _is_aq_obs(o)])
    init_absent = _uniq([_label(o) for o in observations if o.status == "absent" and not _is_aq_obs(o)])
    aq_present = _uniq([_label(o) for o in observations if o.status == "present" and _is_aq_obs(o)])
    aq_absent = _uniq([_label(o) for o in observations if o.status == "absent" and _is_aq_obs(o)])

    parts: list[str] = []
    if init_present:
        parts.append(f"초기 호소: {', '.join(init_present[:5])}")
    if init_absent:
        parts.append(f"초기 부정: {', '.join(init_absent[:5])}")
    if aq_present:
        parts.append(f"후속 확인(있음): {', '.join(aq_present[:5])}")
    if aq_absent:
        parts.append(f"후속 확인(없음): {', '.join(aq_absent[:5])}")
    if not parts and clean_text:
        cut = clean_text if len(clean_text) <= 90 else f"{clean_text[:87]}..."
        parts.append(f"초기 진술: {cut}")

    return " | ".join(parts) if parts else None
