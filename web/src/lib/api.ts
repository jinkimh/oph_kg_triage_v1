const API_BASE = import.meta.env.VITE_API_URL || "";

async function fetchApi<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { "Content-Type": "application/json", ...options?.headers },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail));
  }
  return res.json();
}

export interface TriageRequest {
  text?: string;
  observations?: unknown[];
  safety_gate_responses?: { q_id: string; answer: boolean }[];
  top_k?: number;
}

export type AQAnswerValue = "yes" | "no" | "unknown";
export type AQSensitivityProfile = "aggressive" | "balanced" | "conservative";

export interface ReferenceItem {
  ref?: number | string;
  source?: string;
  source_id?: string;
  title?: string;
  url?: string;
}

export interface Contribution {
  finding: string;
  finding_ko?: string;
  weight: number;
  status: string;
  polarity?: string;
  references?: ReferenceItem[];
}

export interface RankingItem {
  rank: number;
  disease: string;
  disease_en?: string;
  disease_id?: number;
  disease_uri?: string;
  score: number;
  triage_level: string;
  contributions?: Contribution[];
  missing_but_typical?: unknown[];
  disease_references?: ReferenceItem[];
  provenance_chain?: string;
}

export interface TriageResponse {
  case_id: string;
  extracted_observations: ObservationItem[];
  activated_clusters: string[];
  safety_gate: { routing_decision?: string; triggered_questions?: unknown[] } | null;
  ranking: RankingItem[];
  final_triage: FinalTriage;
  patient_summary?: string | null;
  warning?: string | null;
}

export interface ObservationItem {
  entity: string;
  entity_uri?: string;
  label_ko?: string;
  label_en?: string;
  status: string;
  source_text?: string;
}

export interface FinalTriage {
  level: string;
  label_ko?: string;
  source?: string;
  primary_concern?: string;
}

export interface AQQuestion {
  q_id: string;
  text: string;
  strategy: string;
  evidence_mode?: string;
  selection_reason?: string;
  target_diseases: string[];
  target_disease_pair: string[];
  target_findings: string[];
  finding_axis?: string;
  expected_status: string;
}

export interface AQAnswerLog {
  q_id: string;
  answer: AQAnswerValue;
  strategy: string;
  evidence_mode?: string;
  selection_reason?: string;
  target_diseases: string[];
  target_disease_pair: string[];
  target_findings: string[];
  finding_axis?: string;
  expected_status: string;
}

export interface AQStartRequest {
  text?: string;
  observations?: ObservationItem[];
  top_k?: number;
  max_q?: number;
  sensitivity_profile?: AQSensitivityProfile;
  p_stop?: number;
  delta_stop?: number;
  low_info_threshold?: number;
  min_refinement_q?: number;
}

export interface AQStartResponse {
  session_id: string;
  extracted_observations: ObservationItem[];
  activated_clusters: string[];
  initial_ranking: RankingItem[];
  hypothesis_disease?: string | null;
  hypothesis_disease_uri?: string | null;
  hypothesis_prob: number;
  evidence_mode?: string | null;
  next_question?: AQQuestion | null;
  stop_reason?: string | null;
  final_triage?: FinalTriage | null;
  patient_summary?: string | null;
  warning?: string | null;
}

export interface AQAnswerResponse {
  session_id: string;
  updated_ranking: RankingItem[];
  hypothesis_disease?: string | null;
  hypothesis_disease_uri?: string | null;
  hypothesis_prob: number;
  hypothesis_changed: boolean;
  evidence_mode?: string | null;
  selection_reason?: string | null;
  target_disease_pair: string[];
  next_question?: AQQuestion | null;
  stop_reason?: string | null;
  final_triage?: FinalTriage | null;
  patient_summary?: string | null;
  warning?: string | null;
}

export interface AQSessionResponse {
  session_id: string;
  status: "active" | "finalized";
  input_text?: string | null;
  current_step: number;
  max_q: number;
  evidence_mode?: string | null;
  extracted_observations: ObservationItem[];
  activated_clusters: string[];
  ranking: RankingItem[];
  hypothesis_disease?: string | null;
  hypothesis_disease_uri?: string | null;
  next_question?: AQQuestion | null;
  answers: AQAnswerLog[];
  patient_summary?: string | null;
  warning?: string | null;
  final_triage?: FinalTriage | null;
}

export function postTriage(body: TriageRequest): Promise<TriageResponse> {
  return fetchApi<TriageResponse>("/api/v1/triage", { method: "POST", body: JSON.stringify(body) });
}

export function postTriageStart(body: AQStartRequest): Promise<AQStartResponse> {
  return fetchApi<AQStartResponse>("/api/v1/triage/start", { method: "POST", body: JSON.stringify(body) });
}

export function postTriageAnswer(sessionId: string, qId: string, answer: AQAnswerValue): Promise<AQAnswerResponse> {
  return fetchApi<AQAnswerResponse>("/api/v1/triage/answer", {
    method: "POST",
    body: JSON.stringify({ session_id: sessionId, q_id: qId, answer }),
  });
}

export function getTriageSession(sessionId: string): Promise<AQSessionResponse> {
  return fetchApi<AQSessionResponse>(`/api/v1/triage/session/${encodeURIComponent(sessionId)}`);
}

export function getDiseases(): Promise<{ id: string; name_ko: string; name_en: string; triage_level: string }[]> {
  return fetchApi("/api/v1/diseases");
}

export function getHealth(): Promise<{ status: string; fuseki: string }> {
  return fetchApi("/api/v1/health");
}

export interface SubgraphResponse {
  nodes: { id: string; uri: string; type: string }[];
  edges: { id: string; source: string; target: string; predicate: string }[];
}

export interface SymptomDiseaseTraceItem {
  disease_uri: string;
  disease: string;
  disease_en?: string;
  triage_level?: string;
  profile_uri?: string;
  evidence_item_uri?: string;
  finding_uri?: string;
  finding: string;
  weight?: number;
  polarity?: string;
  reference?: {
    source?: string;
    title?: string;
    url?: string;
  };
  path: { start: string; predicate: string; end: string }[];
}

export interface SymptomDiseaseTraceResponse {
  query: {
    finding_input?: string;
    finding: string;
    disease_input?: string | null;
    disease?: string | null;
    limit: number;
  };
  count: number;
  traces: SymptomDiseaseTraceItem[];
  graph: SubgraphResponse;
}

export function getSubgraph(nodeUri: string, depth = 2): Promise<SubgraphResponse> {
  const params = new URLSearchParams({ node_uri: nodeUri, depth: String(depth) });
  return fetchApi(`/api/v1/graph/subgraph?${params}`);
}

export function getPath(start: string, end: string): Promise<{ paths: { start: string; predicate: string; end: string }[] }> {
  const params = new URLSearchParams({ start, end });
  return fetchApi(`/api/v1/graph/path?${params}`);
}

export function getSymptomDiseaseTrace(
  finding: string,
  disease?: string,
  limit = 30,
): Promise<SymptomDiseaseTraceResponse> {
  const params = new URLSearchParams({ finding, limit: String(limit) });
  if (disease?.trim()) params.set("disease", disease.trim());
  return fetchApi(`/api/v1/graph/trace/symptom-disease?${params}`);
}

export function getDiseaseSymptomTrace(
  disease: string,
  finding?: string,
  limit = 30,
): Promise<SymptomDiseaseTraceResponse> {
  const params = new URLSearchParams({ disease, limit: String(limit) });
  if (finding?.trim()) params.set("finding", finding.trim());
  return fetchApi(`/api/v1/graph/trace/disease-symptom?${params}`);
}

export interface MappingCoverageResponse {
  status: string;
  lexicon: {
    total_tokens: number;
    missing_label_ko: string[];
    missing_label_en: string[];
  };
  disease_catalog: {
    total_rows: number;
    missing_name_ko: string[];
    missing_name_en: string[];
  };
  profiles: {
    disease_count: number;
    finding_count: number;
    disease_missing_label_ko: string[];
    disease_missing_label_en: string[];
    finding_missing_label_ko: string[];
    finding_missing_label_en: string[];
  };
  cross_check: {
    profiles_disease_missing_in_csv: string[];
    profiles_disease_en_mismatch_vs_csv: {
      disease: string;
      name_ko: string;
      profiles_label_en: string;
      csv_name_en: string;
    }[];
    profiles_finding_missing_in_lexicon: string[];
    lexicon_tokens_unused_in_profiles: string[];
  };
}

export function getGraphMappingCoverage(): Promise<MappingCoverageResponse> {
  return fetchApi("/api/v1/graph/mapping/coverage");
}
