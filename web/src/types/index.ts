export interface GraphNode {
  id: string;
  uri: string;
  type: string;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  predicate: string;
}

export type NodeType =
  | "Disease"
  | "Finding"
  | "RiskFactor"
  | "ScoringProfile"
  | "EvidenceItem"
  | "Reference"
  | "SymptomCluster"
  | "PatientCase"
  | string;

export const NODE_STYLE: Record<string, { color: string; shape: string; size: number }> = {
  Disease: { color: "#E74C3C", shape: "ellipse", size: 50 },
  Finding: { color: "#3498DB", shape: "ellipse", size: 35 },
  RiskFactor: { color: "#E67E22", shape: "diamond", size: 35 },
  ScoringProfile: { color: "#95A5A6", shape: "rectangle", size: 40 },
  EvidenceItem: { color: "#2ECC71", shape: "round-rectangle", size: 35 },
  Reference: { color: "#9B59B6", shape: "triangle", size: 30 },
  SymptomCluster: { color: "#F1C40F", shape: "octagon", size: 40 },
  PatientCase: { color: "#1ABC9C", shape: "rectangle", size: 45 },
};

export function getNodeLabel(uri: string): string {
  const parts = uri.split("#").pop()?.split("/").pop() || uri;
  return parts || uri;
}
