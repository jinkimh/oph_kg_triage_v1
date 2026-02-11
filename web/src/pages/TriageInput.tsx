import { useEffect, useState } from "react";
import {
  AQAnswerLog,
  AQAnswerValue,
  AQQuestion,
  AQSensitivityProfile,
  FinalTriage,
  ObservationItem,
  RankingItem,
  postTriageAnswer,
  postTriageStart,
} from "../lib/api";
import CaseTraceView from "../components/CaseTraceView";

const TRIAGE_STATE_KEY = "oph_triage_state_v2";
const DEFAULT_MAX_Q = 7;
const DEFAULT_SENSITIVITY_PROFILE: AQSensitivityProfile = "balanced";

type SessionStatus = "idle" | "active" | "finalized";

interface TriageUiState {
  status: SessionStatus;
  sessionId: string | null;
  currentStep: number;
  maxQ: number;
  evidenceMode: string | null;
  hypothesisDisease: string | null;
  hypothesisProb: number;
  observations: ObservationItem[];
  ranking: RankingItem[];
  nextQuestion: AQQuestion | null;
  stopReason: string | null;
  finalTriage: FinalTriage | null;
  patientSummary: string | null;
  warning: string | null;
  answers: AQAnswerLog[];
}

const EMPTY_UI_STATE: TriageUiState = {
  status: "idle",
  sessionId: null,
  currentStep: 0,
  maxQ: DEFAULT_MAX_Q,
  evidenceMode: null,
  hypothesisDisease: null,
  hypothesisProb: 0,
  observations: [],
  ranking: [],
  nextQuestion: null,
  stopReason: null,
  finalTriage: null,
  patientSummary: null,
  warning: null,
  answers: [],
};

function stopReasonLabel(reason: string | null): string {
  if (!reason) return "";
  const labels: Record<string, string> = {
    confidence_reached: "확신도 기준 충족",
    gap_reached: "상위 질환 간 격차 기준 충족",
    max_questions_reached: "최대 질문 수 도달",
    safety_gate_er_now: "안전 게이트 응급 분기",
    no_more_questions: "추가 질문 후보 없음",
  };
  return labels[reason] || reason;
}

function answerLabel(answer: AQAnswerValue): string {
  if (answer === "yes") return "예";
  if (answer === "no") return "아니오";
  return "모름";
}

function strategyLabel(strategy: string): string {
  const labels: Record<string, string> = {
    top1_nonoverlap_support: "가설 확증 질문",
    pairwise_nonoverlap_disambiguation: "질환쌍 감별 질문",
    single_symptom_refinement: "단독 증세 세분화 질문",
    safety_gate: "안전 게이트 질문",
  };
  return labels[strategy] || strategy;
}

function refLabel(ref: { ref?: number | string; source?: string; source_id?: string; title?: string }, idx: number): string {
  if (ref.source) return ref.source;
  if (ref.source_id) return ref.source_id;
  if (ref.title) return ref.title;
  if (ref.ref !== undefined && ref.ref !== null) return `Ref ${ref.ref}`;
  return `Ref ${idx + 1}`;
}

export default function TriageInput() {
  const [text, setText] = useState("");
  const [ui, setUi] = useState<TriageUiState>(EMPTY_UI_STATE);
  const [sensitivityProfile, setSensitivityProfile] = useState<AQSensitivityProfile>(DEFAULT_SENSITIVITY_PROFILE);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    try {
      const raw = sessionStorage.getItem(TRIAGE_STATE_KEY);
      if (!raw) return;
      const saved = JSON.parse(raw) as { text?: string; ui?: TriageUiState; sensitivityProfile?: AQSensitivityProfile };
      setText(saved.text || "");
      setUi(saved.ui || EMPTY_UI_STATE);
      setSensitivityProfile(saved.sensitivityProfile || DEFAULT_SENSITIVITY_PROFILE);
    } catch {
      // ignore broken session data
    }
  }, []);

  useEffect(() => {
    try {
      sessionStorage.setItem(TRIAGE_STATE_KEY, JSON.stringify({ text, ui, sensitivityProfile }));
    } catch {
      // ignore storage failure
    }
  }, [text, ui, sensitivityProfile]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!text.trim()) return;
    setLoading(true);
    setError(null);
    setUi(EMPTY_UI_STATE);
    try {
      const reqMaxQ = DEFAULT_MAX_Q;
      const res = await postTriageStart({
        text: text.trim(),
        top_k: 5,
        max_q: reqMaxQ,
        sensitivity_profile: sensitivityProfile,
      });
      setUi({
        status: res.stop_reason ? "finalized" : "active",
        sessionId: res.session_id,
        currentStep: 0,
        maxQ: reqMaxQ,
        evidenceMode: res.evidence_mode || null,
        hypothesisDisease: res.hypothesis_disease || null,
        hypothesisProb: res.hypothesis_prob || 0,
        observations: res.extracted_observations || [],
        ranking: res.initial_ranking || [],
        nextQuestion: res.next_question || null,
        stopReason: res.stop_reason || null,
        finalTriage: res.final_triage || null,
        patientSummary: res.patient_summary || null,
        warning: res.warning || null,
        answers: [],
      });
    } catch (e) {
      setError(e instanceof Error ? e.message : "트리아지 요청 실패");
    } finally {
      setLoading(false);
    }
  };

  const handleAnswer = async (answer: AQAnswerValue) => {
    if (!ui.sessionId || !ui.nextQuestion) return;
    setLoading(true);
    setError(null);
    const currentQuestion = ui.nextQuestion;
    try {
      const res = await postTriageAnswer(ui.sessionId, currentQuestion.q_id, answer);
      const answered: AQAnswerLog = {
        q_id: currentQuestion.q_id,
        answer,
        strategy: currentQuestion.strategy,
        evidence_mode: currentQuestion.evidence_mode,
        selection_reason: currentQuestion.selection_reason,
        target_diseases: currentQuestion.target_diseases,
        target_disease_pair: currentQuestion.target_disease_pair,
        target_findings: currentQuestion.target_findings,
        finding_axis: currentQuestion.finding_axis,
        expected_status: currentQuestion.expected_status,
      };
      setUi((prev) => ({
        ...prev,
        status: res.stop_reason ? "finalized" : "active",
        currentStep: prev.currentStep + 1,
        ranking: res.updated_ranking || [],
        hypothesisDisease: res.hypothesis_disease || null,
        hypothesisProb: res.hypothesis_prob || 0,
        evidenceMode: res.evidence_mode || prev.evidenceMode,
        nextQuestion: res.next_question || null,
        stopReason: res.stop_reason || null,
        finalTriage: res.final_triage || prev.finalTriage,
        patientSummary: res.patient_summary || prev.patientSummary,
        warning: res.warning || null,
        answers: [...prev.answers, answered],
      }));
    } catch (e) {
      setError(e instanceof Error ? e.message : "후속 질문 처리 실패");
    } finally {
      setLoading(false);
    }
  };

  const handleNewInput = () => {
    setText("");
    setUi(EMPTY_UI_STATE);
    setError(null);
    try {
      sessionStorage.removeItem(TRIAGE_STATE_KEY);
    } catch {
      // ignore storage failure
    }
  };

  const triageLabelColor: Record<string, string> = {
    ER_NOW: "#f85149",
    SAME_DAY: "#d29922",
    URGENT: "#d29922",
    ROUTINE: "#3fb950",
    SELF_CARE: "#8b949e",
  };

  const hasAnyResult = ui.observations.length > 0 || ui.ranking.length > 0 || !!ui.warning || !!ui.stopReason;

  return (
    <div>
      <h1 style={{ marginTop: 0 }}>트리아지 입력</h1>
      <form onSubmit={handleSubmit}>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="증상 설명을 입력하세요. 예: 무지개 링이 보이고 눈이 터질 듯 아파요, 토할 것 같아요"
          rows={4}
          style={{
            width: "100%",
            maxWidth: 600,
            padding: "0.75rem",
            background: "#21262d",
            border: "1px solid #30363d",
            borderRadius: 8,
            color: "#e6edf3",
            fontSize: "1rem",
            resize: "vertical",
          }}
        />
        <div style={{ marginTop: "0.75rem" }}>
          <label style={{ display: "block", marginBottom: "0.35rem", color: "#8b949e", fontSize: "0.9rem" }}>질문 민감도</label>
          <select
            value={sensitivityProfile}
            onChange={(e) => setSensitivityProfile(e.target.value as AQSensitivityProfile)}
            disabled={loading}
            style={{
              width: "100%",
              maxWidth: 320,
              padding: "0.45rem 0.55rem",
              background: "#21262d",
              border: "1px solid #30363d",
              borderRadius: 6,
              color: "#e6edf3",
            }}
          >
            <option value="aggressive">공격적 (빠른 결론)</option>
            <option value="balanced">균형 (기본)</option>
            <option value="conservative">보수적 (질문 많이)</option>
          </select>
        </div>
        <div style={{ marginTop: "0.75rem", display: "flex", gap: "0.5rem" }}>
          <button
            type="submit"
            disabled={loading}
            style={{
              padding: "0.5rem 1.25rem",
              background: loading ? "#30363d" : "#238636",
              border: "none",
              borderRadius: 6,
              color: "#fff",
              cursor: loading ? "not-allowed" : "pointer",
            }}
          >
            {loading ? "처리 중…" : "트리아지 실행"}
          </button>
          <button
            type="button"
            onClick={handleNewInput}
            disabled={loading}
            style={{
              padding: "0.5rem 1.25rem",
              background: "#30363d",
              border: "1px solid #484f58",
              borderRadius: 6,
              color: "#e6edf3",
              cursor: loading ? "not-allowed" : "pointer",
            }}
          >
            새 입력 시작
          </button>
        </div>
      </form>

      {error && <p style={{ color: "#f85149", marginTop: "1rem" }}>{error}</p>}

      {hasAnyResult && (
        <div style={{ marginTop: "1.5rem", maxWidth: 720 }}>
          <h2>{ui.status === "active" ? "질문 진행 중" : "결과"}</h2>
          {!!ui.sessionId && (
            <p>
              세션 ID: <code>{ui.sessionId}</code>
            </p>
          )}
          <p style={{ margin: "0.5rem 0", color: "#8b949e" }}>
            질문 진행: {ui.currentStep} / {ui.maxQ}
            {ui.evidenceMode ? ` · 모드: ${ui.evidenceMode}` : ""}
          </p>
          {!!ui.hypothesisDisease && (
            <p style={{ margin: "0.5rem 0", color: "#c9d1d9" }}>
              현재 가설: <strong>{ui.hypothesisDisease}</strong> (p={ui.hypothesisProb.toFixed(3)})
            </p>
          )}
          {!!ui.patientSummary && (
            <div
              style={{
                marginBottom: "1rem",
                padding: "0.75rem 0.9rem",
                background: "#1c2128",
                border: "1px solid #30363d",
                borderRadius: 8,
                color: "#c9d1d9",
              }}
            >
              <strong>환자 진술 요약:</strong> {ui.patientSummary}
            </div>
          )}

          {ui.status === "active" && ui.nextQuestion && (
            <section
              style={{
                marginBottom: "1rem",
                padding: "1rem",
                background: "#161b22",
                border: "1px solid #30363d",
                borderRadius: 8,
              }}
            >
              <h3 style={{ marginTop: 0 }}>후속 질문 {ui.currentStep + 1}</h3>
              <p style={{ margin: "0.5rem 0 0.8rem 0", fontSize: "1.05rem" }}>{ui.nextQuestion.text}</p>
              <p style={{ margin: "0 0 0.75rem 0", color: "#8b949e", fontSize: "0.9rem" }}>
                전략: {strategyLabel(ui.nextQuestion.strategy)}
                {ui.nextQuestion.selection_reason ? ` · 이유: ${ui.nextQuestion.selection_reason}` : ""}
                {ui.nextQuestion.target_disease_pair.length > 0
                  ? ` · 감별쌍: ${ui.nextQuestion.target_disease_pair.join(" vs ")}`
                  : ""}
              </p>
              <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => handleAnswer("yes")}
                  style={{
                    padding: "0.45rem 1rem",
                    background: "#238636",
                    border: "none",
                    borderRadius: 6,
                    color: "#fff",
                    cursor: loading ? "not-allowed" : "pointer",
                  }}
                >
                  예
                </button>
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => handleAnswer("no")}
                  style={{
                    padding: "0.45rem 1rem",
                    background: "#da3633",
                    border: "none",
                    borderRadius: 6,
                    color: "#fff",
                    cursor: loading ? "not-allowed" : "pointer",
                  }}
                >
                  아니오
                </button>
                <button
                  type="button"
                  disabled={loading}
                  onClick={() => handleAnswer("unknown")}
                  style={{
                    padding: "0.45rem 1rem",
                    background: "#30363d",
                    border: "1px solid #484f58",
                    borderRadius: 6,
                    color: "#e6edf3",
                    cursor: loading ? "not-allowed" : "pointer",
                  }}
                >
                  모름
                </button>
              </div>
            </section>
          )}

          {ui.finalTriage && (
            <div
              style={{
                padding: "1rem",
                background: "#161b22",
                borderRadius: 8,
                marginBottom: "1rem",
                borderLeft: `4px solid ${triageLabelColor[ui.finalTriage.level] || "#8b949e"}`,
              }}
            >
              <strong>최종 트리아지:</strong> {ui.finalTriage.label_ko} ({ui.finalTriage.level})
              {ui.finalTriage.primary_concern && <span> — 우선 의심: {ui.finalTriage.primary_concern}</span>}
            </div>
          )}

          {ui.stopReason && (
            <div style={{ marginBottom: "1rem", color: "#8b949e" }}>
              질문 종료 사유: <code>{stopReasonLabel(ui.stopReason)}</code>
            </div>
          )}

          {ui.observations.length > 0 && (
            <section>
              <h3>추출된 소견</h3>
              <ul style={{ paddingLeft: "1.25rem" }}>
                {ui.observations.map((o, i) => (
                  <li key={i}>
                    {o.label_ko || o.entity} ({o.status}) — &quot;{o.source_text}&quot;
                  </li>
                ))}
              </ul>
            </section>
          )}

          {ui.ranking.length > 0 && (
            <section style={{ marginTop: "1rem" }}>
              <h3>순위</h3>
              <ol style={{ paddingLeft: "1.25rem" }}>
                {ui.ranking.map((r) => (
                  <li key={r.rank}>
                    <div>{r.disease} (점수 {r.score}, {r.triage_level})</div>
                    {!!r.disease_references?.length && (
                      <div style={{ marginTop: "0.35rem", fontSize: "0.9rem" }}>
                        <span style={{ color: "#8b949e" }}>근거 문헌: </span>
                        {r.disease_references.slice(0, 5).map((ref, idx) => (
                          <span key={`${r.rank}-ref-${idx}`}>
                            {idx > 0 && ", "}
                            {ref.url ? (
                              <a href={ref.url} target="_blank" rel="noreferrer">
                                {refLabel(ref, idx)}
                              </a>
                            ) : (
                              <span>{refLabel(ref, idx)}</span>
                            )}
                          </span>
                        ))}
                      </div>
                    )}
                  </li>
                ))}
              </ol>
              <CaseTraceView
                ranking={ui.ranking}
                primaryDisease={ui.finalTriage?.primary_concern || ui.hypothesisDisease || undefined}
              />
            </section>
          )}

          {ui.answers.length > 0 && (
            <section style={{ marginTop: "1rem" }}>
              <h3>질문 이력</h3>
              <ol style={{ paddingLeft: "1.25rem" }}>
                {ui.answers.map((a, idx) => (
                  <li key={`${a.q_id}-${idx}`}>
                    [{strategyLabel(a.strategy)}] {a.q_id} → <strong>{answerLabel(a.answer)}</strong>
                  </li>
                ))}
              </ol>
            </section>
          )}

          {ui.ranking.length === 0 && ui.observations.length > 0 && (
            <div style={{ marginTop: "1rem", padding: "1rem", background: "#1c2128", border: "1px solid #d29922", borderRadius: 8 }}>
              <strong style={{ color: "#d29922" }}>순위가 비어 있음</strong>
              <p style={{ color: "#8b949e", margin: "0.5rem 0 0 0" }}>
                {ui.warning || "Fuseki를 띄우고 KG를 적재한 뒤, API 실행 시 FUSEKI_PASSWORD=admin 을 설정하세요."}
              </p>
              <p style={{ color: "#8b949e", margin: "0.5rem 0 0 0", fontSize: "0.9rem" }}>
                터미널에서: <code style={{ background: "#21262d", padding: "0.2rem 0.4rem" }}>./scripts/run_fuseki_and_load.sh</code> 실행 후 API 재시작.
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
