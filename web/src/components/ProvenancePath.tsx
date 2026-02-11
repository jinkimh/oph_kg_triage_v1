interface PathStep {
  start: string;
  predicate: string;
  end: string;
}

interface ProvenancePathProps {
  paths: PathStep[];
  startLabel?: string;
  endLabel?: string;
}

function getLocalName(uri: string): string {
  return uri.split("#").pop()?.split("/").pop() || uri;
}

export default function ProvenancePath({ paths, startLabel, endLabel }: ProvenancePathProps) {
  if (!paths.length) return null;

  return (
    <div style={{ padding: "1rem", background: "#161b22", borderRadius: 8, marginTop: "1rem" }}>
      <h4 style={{ margin: "0 0 0.5rem 0" }}>경로</h4>
      <div style={{ display: "flex", flexWrap: "wrap", alignItems: "center", gap: "0.25rem" }}>
        {(startLabel || getLocalName(paths[0]?.start))}
        {paths.map((p, i) => (
          <span key={i}>
            {" → "}
            <span style={{ color: "#58a6ff" }}>{getLocalName(p.predicate)}</span>
            {" → "}
            {getLocalName(p.end)}
          </span>
        ))}
        {endLabel && paths.length > 0 && ` (${endLabel})`}
      </div>
    </div>
  );
}
