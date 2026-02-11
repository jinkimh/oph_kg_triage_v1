"""토큰 추출 엔진 — LexiconMatcher, NegationDetector, ClusterDetector, ObservationBuilder. DESIGN §3.1."""
import re
import unicodedata
from pathlib import Path
from typing import Optional

import yaml

from .config import LEXICON_PATH, CLUSTERS_PATH, DATA_DIR
from .models import ObservationModel

# lexicon/clusters — 매 요청마다 디스크에서 로드 (캐시 없음, 수정 즉시 반영)
NEGATION_NEAR = re.compile(
    r".{0,20}(없|않|아니|안\s|못\s|하지\s*않)"
)
UNCERTAIN = re.compile(r"(잘\s*모르|확실하지\s*않|모호)")


def _lexicon_path() -> Path:
    return LEXICON_PATH if LEXICON_PATH.exists() else DATA_DIR / "lexicon.yaml"


def _clusters_path() -> Path:
    return CLUSTERS_PATH if CLUSTERS_PATH.exists() else DATA_DIR / "clusters.yaml"


def _load_lexicon() -> dict:
    path = _lexicon_path()
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("tokens", {})


def _load_clusters() -> dict:
    path = _clusters_path()
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _preprocess(text: str) -> str:
    if not text:
        return ""
    text = unicodedata.normalize("NFC", text.strip())
    return text


def _match_token_in_text(text: str, token_id: str, info: dict) -> list[tuple[int, int, str, str]]:
    """(start, end, matched_text, 'pattern'|'synonym') 리스트 반환."""
    results = []
    # 패턴
    for pat in info.get("patterns", []):
        try:
            for m in re.finditer(pat, text, re.IGNORECASE):
                results.append((m.start(), m.end(), m.group(0), "pattern"))
        except re.error:
            continue
    # 동의어 (부분 일치)
    for syn in info.get("synonyms", []):
        if not syn or len(syn) < 2:
            continue
        start = 0
        while True:
            idx = text.find(syn, start)
            if idx == -1:
                break
            results.append((idx, idx + len(syn), syn, "synonym"))
            start = idx + 1
    return results


def _has_negation_near(text: str, start: int, end: int) -> bool:
    """매칭 구간 전후로 부정 표현이 있으면 True."""
    window = 25
    s = max(0, start - window)
    e = min(len(text), end + window)
    segment = text[s:e]
    return bool(NEGATION_NEAR.search(segment))


def _has_uncertain(text: str, start: int, end: int) -> bool:
    s = max(0, start - 10)
    e = min(len(text), end + 10)
    return bool(UNCERTAIN.search(text[s:e]))


def extract(text: str) -> tuple[list[ObservationModel], list[str]]:
    """
    환자 텍스트에서 Observation 리스트와 활성 클러스터 ID 리스트 반환.
    """
    text = _preprocess(text)
    if not text:
        return [], []

    lexicon = _load_lexicon()
    clusters_data = _load_clusters()

    # 1) 모든 토큰에 대해 매칭 (span 중복 시 긴 매칭 우선, 같은 토큰 중복 제거)
    matches_by_token: dict[str, list[tuple[int, int, str, str]]] = {}
    for token_id, info in lexicon.items():
        hits = _match_token_in_text(text, token_id, info)
        if not hits:
            continue
        # 중복 span 정리: 같은 토큰 내 겹치면 하나만
        hits = sorted(hits, key=lambda x: (x[0], -(x[1] - x[0])))
        kept = []
        for h in hits:
            if kept and h[0] < kept[-1][1]:
                continue
            kept.append(h)
        matches_by_token[token_id] = kept

    # 2) 토큰별 대표 매칭 1개씩 사용 (첫 매칭), status 결정
    observations: list[ObservationModel] = []
    for token_id, hits in matches_by_token.items():
        if not hits:
            continue
        start, end, matched, _ = hits[0]
        if _has_uncertain(text, start, end):
            status = "unknown"
        elif _has_negation_near(text, start, end):
            status = "absent"
        else:
            status = "present"

        info = lexicon.get(token_id, {})
        obs = ObservationModel(
            entity=token_id,
            entity_uri=f"http://example.org/oph#{token_id}",
            label_ko=info.get("label_ko"),
            label_en=info.get("label_en"),
            status=status,
            onset=None,
            laterality=None,
            severity=None,
            confidence=1.0,
            source_text=matched,
        )
        observations.append(obs)

    # 3) 활성 클러스터 = 매칭된 토큰의 cluster 합집합 (A1, B3 등)
    active_clusters: set[str] = set()
    for token_id in matches_by_token:
        info = lexicon.get(token_id, {})
        for cid in info.get("cluster", []):
            active_clusters.add(cid)
    cluster_list = sorted(active_clusters)

    return observations, cluster_list
