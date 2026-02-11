"""Pydantic 모델 — 요청/응답, Observation, Explanation (DESIGN §4.2)."""
from enum import Enum
from typing import Literal, Optional
from pydantic import BaseModel, Field


# --- Observation (Extractor 출력, Case 입력) ---
class ObservationModel(BaseModel):
    entity: str  # 토큰 ID (e.g. Halo, PainSevere)
    entity_uri: Optional[str] = None
    label_ko: Optional[str] = None
    label_en: Optional[str] = None
    status: str = "present"  # present | absent | unknown
    onset: Optional[str] = None
    laterality: Optional[str] = None
    severity: Optional[str] = None
    confidence: float = 1.0
    source_text: Optional[str] = None


# --- SafetyGate ---
class SafetyGateQuestionItem(BaseModel):
    q_id: str
    text: str
    if_yes_risk: list[dict] = Field(default_factory=list)  # [{id, name_ko, name_en}]


class ActivatedClusterItem(BaseModel):
    cluster_id: str
    cluster_label_ko: Optional[str] = None
    cluster_label_en: Optional[str] = None
    routing_if_any_yes: Optional[str] = None
    questions: list[SafetyGateQuestionItem] = Field(default_factory=list)


class SafetyGateResponseItem(BaseModel):
    q_id: str
    answer: bool


class SafetyGateResult(BaseModel):
    safety_gate_triggered: bool = False
    routing_decision: Optional[str] = None
    triggered_questions: list[dict] = Field(default_factory=list)
    overrides_scoring: bool = False


# --- Ranker / Explanation ---
class ContributionItem(BaseModel):
    finding: str
    finding_ko: Optional[str] = None
    weight: int
    status: str
    polarity: Optional[str] = None
    references: list[dict] = Field(default_factory=list)


class RankingItem(BaseModel):
    rank: int = 0
    disease: str
    disease_en: str
    disease_id: int = 0
    disease_uri: Optional[str] = None
    score: int
    triage_level: str
    contributions: list[ContributionItem] = Field(default_factory=list)
    missing_but_typical: list[dict] = Field(default_factory=list)
    disease_references: list[dict] = Field(default_factory=list)
    provenance_chain: Optional[str] = "Observation → EvidenceItem → Reference → URL"


class FinalTriage(BaseModel):
    level: str
    label_ko: Optional[str] = None
    source: Optional[str] = None
    primary_concern: Optional[str] = None


# --- API Request/Response ---
class TriageRequest(BaseModel):
    text: Optional[str] = None
    observations: Optional[list[ObservationModel]] = None
    safety_gate_responses: Optional[list[SafetyGateResponseItem]] = None
    top_k: int = 5
    include_missing: bool = True
    use_llm: bool = False


class TriageResponse(BaseModel):
    case_id: str
    extracted_observations: list[ObservationModel] = Field(default_factory=list)
    activated_clusters: list[str] = Field(default_factory=list)
    safety_gate: Optional[SafetyGateResult] = None
    ranking: list[RankingItem] = Field(default_factory=list)
    final_triage: Optional[FinalTriage] = None
    patient_summary: Optional[str] = None
    warning: Optional[str] = None  # Fuseki 미연결/인증 실패 시 안내


class SafetyGateRequest(BaseModel):
    observations: list[ObservationModel]


class SafetyGateApiResponse(BaseModel):
    activated_clusters: list[ActivatedClusterItem] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str = "ok"
    fuseki: str = "unknown"


class ShaclValidateRequest(BaseModel):
    """Optional TTL body; if omitted, validates data/ttl/profiles.ttl."""
    ttl: Optional[str] = None


class ShaclValidateResponse(BaseModel):
    conforms: bool
    report: str = ""


# --- Adaptive Questioning (AQ) ---
class AQAnswerValue(str, Enum):
    yes = "yes"
    no = "no"
    unknown = "unknown"


class AQQuestionModel(BaseModel):
    q_id: str
    text: str
    strategy: str = "top1_nonoverlap_support"  # top1_nonoverlap_support | pairwise_nonoverlap_disambiguation | single_symptom_refinement | safety_gate
    evidence_mode: Optional[str] = None  # convergent_evidence | divergent_evidence
    selection_reason: Optional[str] = None  # top1_nonoverlap_support | pairwise_nonoverlap_disambiguation | single_symptom_refinement | safety_gate
    target_diseases: list[str] = Field(default_factory=list)
    target_disease_pair: list[str] = Field(default_factory=list)
    target_findings: list[str] = Field(default_factory=list)
    finding_axis: Optional[str] = None
    expected_status: str = "present"  # present | absent


class AQAnswerLog(BaseModel):
    q_id: str
    answer: AQAnswerValue
    strategy: str
    evidence_mode: Optional[str] = None
    selection_reason: Optional[str] = None
    target_diseases: list[str] = Field(default_factory=list)
    target_disease_pair: list[str] = Field(default_factory=list)
    target_findings: list[str] = Field(default_factory=list)
    finding_axis: Optional[str] = None
    expected_status: str = "present"


class AQSnapshot(BaseModel):
    step: int
    top1_prob: float = 0.0
    top2_prob: float = 0.0
    gap: float = 0.0
    ranking: list[RankingItem] = Field(default_factory=list)


class AQHypothesisChange(BaseModel):
    from_disease: Optional[str] = None
    to_disease: Optional[str] = None
    reason: str
    step: int


class AQStartRequest(BaseModel):
    text: Optional[str] = None
    observations: Optional[list[ObservationModel]] = None
    top_k: int = 5
    max_q: int = 7
    sensitivity_profile: Literal["aggressive", "balanced", "conservative"] = "balanced"
    p_stop: Optional[float] = None
    delta_stop: Optional[float] = None
    low_info_threshold: Optional[int] = None
    min_refinement_q: Optional[int] = None


class AQStartResponse(BaseModel):
    session_id: str
    extracted_observations: list[ObservationModel] = Field(default_factory=list)
    activated_clusters: list[str] = Field(default_factory=list)
    initial_ranking: list[RankingItem] = Field(default_factory=list)
    hypothesis_disease: Optional[str] = None
    hypothesis_disease_uri: Optional[str] = None
    hypothesis_prob: float = 0.0
    evidence_mode: Optional[str] = None
    next_question: Optional[AQQuestionModel] = None
    stop_reason: Optional[str] = None
    final_triage: Optional[FinalTriage] = None
    patient_summary: Optional[str] = None
    warning: Optional[str] = None


class AQAnswerRequest(BaseModel):
    session_id: str
    q_id: str
    answer: AQAnswerValue


class AQAnswerResponse(BaseModel):
    session_id: str
    updated_ranking: list[RankingItem] = Field(default_factory=list)
    hypothesis_disease: Optional[str] = None
    hypothesis_disease_uri: Optional[str] = None
    hypothesis_prob: float = 0.0
    hypothesis_changed: bool = False
    evidence_mode: Optional[str] = None
    selection_reason: Optional[str] = None
    target_disease_pair: list[str] = Field(default_factory=list)
    next_question: Optional[AQQuestionModel] = None
    stop_reason: Optional[str] = None
    final_triage: Optional[FinalTriage] = None
    patient_summary: Optional[str] = None
    warning: Optional[str] = None


class AQSessionResponse(BaseModel):
    session_id: str
    status: str  # active | finalized
    input_text: Optional[str] = None
    current_step: int = 0
    max_q: int = 7
    sensitivity_profile: Optional[str] = None
    p_stop: Optional[float] = None
    delta_stop: Optional[float] = None
    low_info_threshold: Optional[int] = None
    min_refinement_q: Optional[int] = None
    single_symptom_mode: Optional[bool] = None
    min_single_symptom_q: Optional[int] = None
    evidence_mode: Optional[str] = None
    extracted_observations: list[ObservationModel] = Field(default_factory=list)
    activated_clusters: list[str] = Field(default_factory=list)
    ranking: list[RankingItem] = Field(default_factory=list)
    hypothesis_disease: Optional[str] = None
    hypothesis_disease_uri: Optional[str] = None
    next_question: Optional[AQQuestionModel] = None
    answers: list[AQAnswerLog] = Field(default_factory=list)
    snapshots: list[AQSnapshot] = Field(default_factory=list)
    hypothesis_changes: list[AQHypothesisChange] = Field(default_factory=list)
    patient_summary: Optional[str] = None
    warning: Optional[str] = None


class AQFinalizeRequest(BaseModel):
    session_id: str


class AQFinalizeResponse(BaseModel):
    session_id: str
    status: str
    ranking: list[RankingItem] = Field(default_factory=list)
    final_triage: Optional[FinalTriage] = None
    answers: list[AQAnswerLog] = Field(default_factory=list)
    snapshots: list[AQSnapshot] = Field(default_factory=list)
    hypothesis_changes: list[AQHypothesisChange] = Field(default_factory=list)
    warning: Optional[str] = None
