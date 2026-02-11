import { useEffect, useRef, useState } from "react";
import cytoscape, { Core } from "cytoscape";
import { NODE_STYLE, getNodeLabel } from "../types";

interface GraphViewerProps {
  nodes: { id: string; uri: string; type: string }[];
  edges: { id: string; source: string; target: string; predicate: string }[];
  onNodeSelect?: (id: string, uri: string) => void;
  height?: string;
}

function nodeTypeFromUri(type: string): string {
  if (type.includes("Disease")) return "Disease";
  if (type.includes("Finding") || type.includes("Pain") || type.includes("Halo")) return "Finding";
  if (type.includes("RiskFactor")) return "RiskFactor";
  if (type.includes("EvidenceItem")) return "EvidenceItem";
  if (type.includes("Reference")) return "Reference";
  if (type.includes("ScoringProfile")) return "ScoringProfile";
  if (type.includes("SymptomCluster")) return "SymptomCluster";
  if (type.includes("PatientCase")) return "PatientCase";
  return "Finding";
}

export default function GraphViewer({ nodes, edges, onNodeSelect, height = "500px" }: GraphViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<Core | null>(null);
  const [renderError, setRenderError] = useState<string | null>(null);
  const MAX_RENDER_NODES = 450;
  const MAX_RENDER_EDGES = 900;

  useEffect(() => {
    if (!containerRef.current || nodes.length === 0) return;
    setRenderError(null);

    const uniqueNodes = Array.from(new Map(nodes.map((n) => [n.id, n])).values());
    const nodeIds = new Set(uniqueNodes.map((n) => n.id));
    const uniqueEdges = Array.from(new Map(edges.map((e) => [e.id, e])).values()).filter(
      (e) => nodeIds.has(e.source) && nodeIds.has(e.target),
    );
    if (uniqueNodes.length > MAX_RENDER_NODES || uniqueEdges.length > MAX_RENDER_EDGES) {
      setRenderError(
        `그래프가 너무 큽니다 (노드 ${uniqueNodes.length}, 엣지 ${uniqueEdges.length}). 탐색 깊이를 낮추거나 추적 모드로 좁혀 주세요.`,
      );
      return;
    }
    const layoutName = uniqueNodes.length > 250 ? "breadthfirst" : "cose";

    const elements: cytoscape.ElementDefinition[] = [
      ...uniqueNodes.map((n) => {
        const type = nodeTypeFromUri(n.type);
        return {
          group: "nodes" as const,
          data: {
            id: n.id,
            label: getNodeLabel(n.uri),
            uri: n.uri,
            type: n.type,
          },
          classes: type,
        };
      }),
      ...uniqueEdges.map((e) => ({
        group: "edges" as const,
        data: { id: e.id, source: e.source, target: e.target, label: getNodeLabel(e.predicate) },
      })),
    ];

    let cy: Core;
    try {
      cy = cytoscape({
        container: containerRef.current,
        elements,
        style: [
          {
            selector: "node",
            style: {
              label: "data(label)",
              "text-valign": "bottom",
              "text-halign": "center",
              "font-size": "10px",
              color: "#e6edf3",
              width: 40,
              height: 40,
              "background-color": "#3498DB",
              shape: "ellipse",
            },
          },
          ...Object.entries(NODE_STYLE).map(([type, s]) => ({
            selector: `.${type}`,
            style: {
              "background-color": s.color,
              width: s.size,
              height: s.size,
              shape: s.shape as cytoscape.Css.NodeShape,
            },
          })),
          {
            selector: "edge",
            style: {
              "target-arrow-shape": "triangle",
              "curve-style": "bezier",
              width: 1.5,
              "line-color": "#8b949e",
              "target-arrow-color": "#8b949e",
            },
          },
        ],
        layout: { name: layoutName, animate: false },
      });
    } catch (err) {
      // Cytoscape 초기화 오류(중복 ID/과대 그래프) 시 화면 전체 크래시를 방지
      console.error("Graph rendering failed", err);
      setRenderError("그래프 렌더링 오류가 발생했습니다. 탐색 깊이를 낮추거나 다른 노드로 검색해 보세요.");
      return;
    }

    if (onNodeSelect) {
      cy.on("tap", "node", (evt) => {
        const node = evt.target;
        onNodeSelect(node.id(), node.data("uri"));
      });
    }

    cyRef.current = cy;
    return () => {
      cy.destroy();
      cyRef.current = null;
    };
  }, [nodes, edges, onNodeSelect, MAX_RENDER_EDGES, MAX_RENDER_NODES]);

  if (nodes.length === 0) {
    return (
      <div style={{ height, display: "flex", alignItems: "center", justifyContent: "center", background: "#161b22", borderRadius: 8 }}>
        노드를 검색하여 그래프를 불러오세요.
      </div>
    );
  }

  if (renderError) {
    return (
      <div
        style={{
          height,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          textAlign: "center",
          color: "#f85149",
          background: "#161b22",
          borderRadius: 8,
          padding: "0 1rem",
        }}
      >
        {renderError}
      </div>
    );
  }

  return <div ref={containerRef} style={{ height, width: "100%", background: "#161b22", borderRadius: 8 }} />;
}
