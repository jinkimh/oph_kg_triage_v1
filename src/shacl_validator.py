"""SHACL 검증 게이트 — FR-008, NFR-505. DESIGN §2.6."""
import logging
from pathlib import Path
from typing import Union

from .config import DATA_DIR

logger = logging.getLogger(__name__)

SHACL_DIR = DATA_DIR / "shacl"


def _load_merged_shacl() -> str:
    """data/shacl/*.shacl 파일들을 하나의 TTL 문자열로 병합."""
    if not SHACL_DIR.exists():
        raise FileNotFoundError(f"SHACL directory not found: {SHACL_DIR}")
    parts = []
    for p in sorted(SHACL_DIR.glob("*.shacl")):
        parts.append(p.read_text(encoding="utf-8"))
    if not parts:
        raise FileNotFoundError(f"No .shacl files in {SHACL_DIR}")
    return "\n\n".join(parts)


def validate(
    data_graph: Union[str, Path],
    *,
    data_format: str = "turtle",
    ont_graph: Union[str, Path, None] = None,
) -> tuple[bool, str]:
    """
    데이터 그래프를 SHACL로 검증.
    data_graph: TTL 파일 경로 또는 TTL 문자열.
    반환: (conforms, report_text).
    """
    try:
        import pyshacl
    except ImportError:
        raise RuntimeError("pyshacl is required for SHACL validation. pip install pyshacl") from None

    shacl_content = _load_merged_shacl()
    if isinstance(data_graph, Path):
        data_graph = data_graph.read_text(encoding="utf-8")
    if isinstance(ont_graph, Path):
        ont_graph = ont_graph.read_text(encoding="utf-8")

    kwargs = dict(
        data_graph=data_graph,
        shacl_graph=shacl_content,
        data_graph_format=data_format,
        shacl_graph_format="turtle",
    )
    if ont_graph:
        kwargs["ont_graph"] = ont_graph
        kwargs["inference"] = "rdfs"

    result = pyshacl.validate(**kwargs)
    # pyshacl returns (conforms, results_graph, report_text) in recent versions
    if len(result) == 3:
        conforms, _report_graph, report_text = result
    else:
        conforms, report_text = result[0], (result[1] if len(result) > 1 else "")

    report_str = str(report_text) if report_text else ""
    return bool(conforms), report_str
