import { getNodeLabel } from "../types";

interface NodeDetailProps {
  nodeUri: string | null;
  nodeType?: string;
  onClose?: () => void;
  onExplore?: (nodeUri: string) => void;
}

export default function NodeDetail({ nodeUri, nodeType, onClose, onExplore }: NodeDetailProps) {
  if (!nodeUri) return null;

  const label = getNodeLabel(nodeUri);

  return (
    <div
      style={{
        position: "absolute",
        top: 16,
        right: 16,
        width: 280,
        padding: "1rem",
        background: "#21262d",
        border: "1px solid #30363d",
        borderRadius: 8,
        zIndex: 10,
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.5rem" }}>
        <strong>노드 상세</strong>
        {onClose && (
          <button
            type="button"
            onClick={onClose}
            style={{ background: "none", border: "none", color: "#8b949e", cursor: "pointer", fontSize: "1.2rem" }}
          >
            ×
          </button>
        )}
      </div>
      <div style={{ fontSize: "0.9rem", wordBreak: "break-all" }}>
        <div>
          <span style={{ color: "#8b949e" }}>레이블:</span> {label}
        </div>
        <div>
          <span style={{ color: "#8b949e" }}>타입:</span> {nodeType || "—"}
        </div>
        <div>
          <span style={{ color: "#8b949e" }}>URI:</span> {nodeUri}
        </div>
      </div>
      {onExplore && (
        <button
          type="button"
          onClick={() => onExplore(nodeUri)}
          style={{
            marginTop: "0.75rem",
            width: "100%",
            padding: "0.45rem 0.6rem",
            background: "#238636",
            border: "none",
            borderRadius: 6,
            color: "#fff",
            cursor: "pointer",
          }}
        >
          이 노드로 탐색
        </button>
      )}
    </div>
  );
}
