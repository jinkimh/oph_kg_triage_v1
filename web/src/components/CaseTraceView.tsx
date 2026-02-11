interface Contribution {
  finding: string;
  finding_ko?: string;
  weight: number;
  status: string;
  references?: { ref?: number | string; source?: string; title?: string; url?: string }[];
}

interface RankingItem {
  rank: number;
  disease: string;
  score: number;
  triage_level: string;
  contributions?: Contribution[];
}

interface CaseTraceViewProps {
  ranking: RankingItem[];
  primaryDisease?: string;
  maxBar?: number;
}

export default function CaseTraceView({ ranking, primaryDisease, maxBar = 15 }: CaseTraceViewProps) {
  const top = ranking[0];
  if (!top?.contributions?.length) return null;

  const contributions = top.contributions;
  const maxWeight = Math.max(maxBar, ...contributions.map((c) => Math.abs(c.weight)));

  return (
    <div style={{ marginTop: "1rem", padding: "1rem", background: "#161b22", borderRadius: 8 }}>
      <h4 style={{ margin: "0 0 0.75rem 0" }}>
        기여도: {primaryDisease || top.disease} (점수 {top.score})
      </h4>
      <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
        {contributions.map((c, i) => {
          const w = c.weight;
          const pct = (Math.abs(w) / maxWeight) * 100;
          return (
            <div key={i}>
              <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
                <span style={{ width: 120, fontSize: "0.9rem" }}>{c.finding_ko || c.finding}</span>
                <div
                  style={{
                    flex: 1,
                    height: 20,
                    background: "#21262d",
                    borderRadius: 4,
                    overflow: "hidden",
                    display: "flex",
                  }}
                >
                  <div
                    style={{
                      width: `${pct}%`,
                      height: "100%",
                      background: w > 0 ? "#2ECC71" : "#E74C3C",
                    }}
                  />
                </div>
                <span style={{ width: 36, textAlign: "right" }}>{w > 0 ? "+" : ""}{w}</span>
              </div>
              {!!c.references?.length && (
                <div style={{ margin: "0.2rem 0 0 120px", fontSize: "0.8rem", color: "#8b949e" }}>
                  근거:
                  {" "}
                  {c.references.slice(0, 3).map((ref, idx) => (
                    <span key={`c-${i}-r-${idx}`}>
                      {idx > 0 && ", "}
                      {ref.url ? (
                        <a href={ref.url} target="_blank" rel="noreferrer">
                          {ref.source || ref.title || `Ref ${ref.ref ?? idx + 1}`}
                        </a>
                      ) : (
                        <span>{ref.source || ref.title || `Ref ${ref.ref ?? idx + 1}`}</span>
                      )}
                    </span>
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
