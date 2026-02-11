import { useState } from "react";
import GraphViewer from "../components/GraphViewer";
import SearchBar from "../components/SearchBar";
import NodeDetail from "../components/NodeDetail";
import ProvenancePath from "../components/ProvenancePath";
import {
  MappingCoverageResponse,
  SymptomDiseaseTraceItem,
  getDiseaseSymptomTrace,
  getGraphMappingCoverage,
  getSubgraph,
  getPath,
  getSymptomDiseaseTrace,
} from "../lib/api";

export default function KGExplorer() {
  const [nodes, setNodes] = useState<{ id: string; uri: string; type: string }[]>([]);
  const [edges, setEdges] = useState<{ id: string; source: string; target: string; predicate: string }[]>([]);
  const [selectedNode, setSelectedNode] = useState<{ uri: string; type: string } | null>(null);
  const [centerUri, setCenterUri] = useState<string | null>(null);
  const [depth, setDepth] = useState<number>(2);
  const [paths, setPaths] = useState<{ start: string; predicate: string; end: string }[]>([]);
  const [traceMode, setTraceMode] = useState<"pair" | "disease_only" | "symptom_only">("symptom_only");
  const [traceFinding, setTraceFinding] = useState("");
  const [traceDisease, setTraceDisease] = useState("");
  const [traceRows, setTraceRows] = useState<SymptomDiseaseTraceItem[]>([]);
  const [traceLoading, setTraceLoading] = useState(false);
  const [traceError, setTraceError] = useState<string | null>(null);
  const [traceSearched, setTraceSearched] = useState(false);
  const [mappingLoading, setMappingLoading] = useState(false);
  const [mappingError, setMappingError] = useState<string | null>(null);
  const [mappingReport, setMappingReport] = useState<MappingCoverageResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadSubgraph = async (nodeUri: string, d: number) => {
    setLoading(true);
    setError(null);
    try {
      const res = await getSubgraph(nodeUri, d);
      setNodes(res.nodes);
      setEdges(res.edges);
      setSelectedNode(null);
      setPaths([]);
      setCenterUri(nodeUri);
    } catch (e) {
      setError(e instanceof Error ? e.message : "그래프 로드 실패");
      setNodes([]);
      setEdges([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = async (nodeUri: string) => {
    await loadSubgraph(nodeUri, depth);
  };

  const handleExploreFromNode = async (nodeUri: string) => {
    await loadSubgraph(nodeUri, depth);
  };

  const handleNodeSelect = async (id: string, uri: string) => {
    const node = nodes.find((n) => n.id === id);
    setSelectedNode(node ? { uri: node.uri, type: node.type } : { uri, type: "" });
    if (centerUri) {
      try {
        const pathRes = await getPath(centerUri, uri);
        setPaths(pathRes.paths);
      } catch {
        setPaths([]);
      }
    }
  };

  const handleTrace = async () => {
    const hasFinding = !!traceFinding.trim();
    const hasDisease = !!traceDisease.trim();
    if (traceMode === "pair" && (!hasFinding || !hasDisease)) return;
    if (traceMode === "disease_only" && !hasDisease) return;
    if (traceMode === "symptom_only" && !hasFinding) return;

    setTraceLoading(true);
    setTraceError(null);
    setTraceSearched(true);
    try {
      const res = traceMode === "pair"
        ? await getSymptomDiseaseTrace(traceFinding.trim(), traceDisease.trim(), 30)
        : traceMode === "disease_only"
          ? await getDiseaseSymptomTrace(traceDisease.trim(), undefined, 30)
          : await getSymptomDiseaseTrace(traceFinding.trim(), undefined, 30);
      setTraceRows(res.traces || []);
      if ((res.traces || []).length > 0 && res.graph?.nodes?.length) {
        setNodes(res.graph.nodes);
        setEdges(res.graph.edges);
        setCenterUri(res.query.disease || res.query.finding || null);
        setSelectedNode(null);
        setPaths([]);
      } else {
        setNodes([]);
        setEdges([]);
        setCenterUri(null);
        setSelectedNode(null);
        setPaths([]);
      }
    } catch (e) {
      setTraceRows([]);
      setTraceError(e instanceof Error ? e.message : "추적 실패");
      setNodes([]);
      setEdges([]);
      setCenterUri(null);
      setSelectedNode(null);
      setPaths([]);
    } finally {
      setTraceLoading(false);
    }
  };

  const handleMappingCoverage = async () => {
    setMappingLoading(true);
    setMappingError(null);
    try {
      const res = await getGraphMappingCoverage();
      setMappingReport(res);
    } catch (e) {
      setMappingReport(null);
      setMappingError(e instanceof Error ? e.message : "매핑 점검 실패");
    } finally {
      setMappingLoading(false);
    }
  };

  return (
    <div>
      <h1 style={{ marginTop: 0 }}>KG 탐색</h1>
      <section
        style={{
          marginBottom: "1rem",
          padding: "0.9rem",
          background: "#161b22",
          border: "1px solid #30363d",
          borderRadius: 8,
        }}
      >
        <h3 style={{ margin: "0 0 0.6rem 0" }}>
          {traceMode === "pair" ? "질병 ↔ 증세 추적" : traceMode === "disease_only" ? "질병만 입력 추적" : "증세만 입력 추적"}
        </h3>
        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
          <select
            value={traceMode}
            onChange={(e) => setTraceMode(e.target.value as "pair" | "disease_only" | "symptom_only")}
            style={{
              minWidth: 180,
              padding: "0.45rem 0.6rem",
              background: "#21262d",
              border: "1px solid #30363d",
              borderRadius: 6,
              color: "#e6edf3",
            }}
          >
            <option value="pair">질병 ↔ 증세</option>
            <option value="disease_only">질병만 입력</option>
            <option value="symptom_only">증세만 입력</option>
          </select>
          <input
            type="text"
            value={traceFinding}
            onChange={(e) => setTraceFinding(e.target.value)}
            placeholder={
              traceMode === "pair"
                ? "증세/Finding (필수, 예: 눈부심, Glare)"
                : traceMode === "symptom_only"
                  ? "증세/Finding (필수, 예: 눈부심, Glare)"
                  : "증세/Finding (사용 안 함)"
            }
            disabled={traceMode === "disease_only"}
            style={{
              flex: 1,
              minWidth: 220,
              padding: "0.45rem 0.6rem",
              background: traceMode === "disease_only" ? "#161b22" : "#21262d",
              border: "1px solid #30363d",
              borderRadius: 6,
              color: traceMode === "disease_only" ? "#8b949e" : "#e6edf3",
            }}
          />
          <input
            type="text"
            value={traceDisease}
            onChange={(e) => setTraceDisease(e.target.value)}
            placeholder={
              traceMode === "pair"
                ? "질병 (필수, 예: 백내장, Disease_Scleritis)"
                : traceMode === "disease_only"
                  ? "질병 (필수, 예: 백내장, Disease_Scleritis)"
                  : "질병 (사용 안 함)"
            }
            disabled={traceMode === "symptom_only"}
            style={{
              flex: 1,
              minWidth: 260,
              padding: "0.45rem 0.6rem",
              background: traceMode === "symptom_only" ? "#161b22" : "#21262d",
              border: "1px solid #30363d",
              borderRadius: 6,
              color: traceMode === "symptom_only" ? "#8b949e" : "#e6edf3",
            }}
          />
          <button
            type="button"
            onClick={handleTrace}
            disabled={traceLoading}
            style={{
              padding: "0.45rem 0.8rem",
              background: traceLoading ? "#30363d" : "#238636",
              border: "none",
              borderRadius: 6,
              color: "#fff",
              cursor: traceLoading ? "not-allowed" : "pointer",
            }}
          >
            {traceLoading ? "추적 중…" : "추적 실행"}
          </button>
          <button
            type="button"
            onClick={handleMappingCoverage}
            disabled={mappingLoading}
            style={{
              padding: "0.45rem 0.8rem",
              background: mappingLoading ? "#30363d" : "#1f6feb",
              border: "none",
              borderRadius: 6,
              color: "#fff",
              cursor: mappingLoading ? "not-allowed" : "pointer",
            }}
          >
            {mappingLoading ? "점검 중…" : "한/영 매핑 점검"}
          </button>
        </div>
        <p style={{ marginTop: "0.5rem", marginBottom: 0, color: "#8b949e", fontSize: "0.82rem" }}>
          모드별 필수 입력만 채우면 됩니다. 한글 입력 가능하며, 결과가 없으면 하단 그래프는 자동으로 비워집니다.
        </p>
        {traceError && <p style={{ color: "#f85149", marginTop: "0.6rem", marginBottom: 0 }}>{traceError}</p>}
        {mappingError && <p style={{ color: "#f85149", marginTop: "0.6rem", marginBottom: 0 }}>{mappingError}</p>}
        {traceRows.length > 0 && (
          <div style={{ marginTop: "0.8rem", maxHeight: 220, overflow: "auto", borderTop: "1px solid #30363d", paddingTop: "0.6rem" }}>
            {traceRows.slice(0, 20).map((row, idx) => (
              <div key={`${row.evidence_item_uri}-${idx}`} style={{ marginBottom: "0.5rem", fontSize: "0.9rem" }}>
                <strong>{row.disease}</strong>
                <span style={{ color: "#8b949e" }}> · {row.finding}</span>
                <span> · w={row.weight}</span>
                {row.polarity && <span> · {row.polarity}</span>}
                {row.reference?.url ? (
                  <span>
                    {" "}
                    ·{" "}
                    <a href={row.reference.url} target="_blank" rel="noreferrer">
                      {row.reference.source || "reference"}
                    </a>
                  </span>
                ) : row.reference?.source ? (
                  <span> · {row.reference.source}</span>
                ) : null}
              </div>
            ))}
          </div>
        )}
        {traceSearched && !traceLoading && !traceError && traceRows.length === 0 && (
          <p style={{ marginTop: "0.6rem", marginBottom: 0, color: "#8b949e" }}>
            추적 결과가 없습니다. 입력을 바꿔 다시 시도해 보세요.
          </p>
        )}
        {mappingReport && (
          <div style={{ marginTop: "0.8rem", borderTop: "1px solid #30363d", paddingTop: "0.6rem", fontSize: "0.86rem" }}>
            <strong>매핑 점검 요약</strong>
            <div style={{ color: "#8b949e", marginTop: "0.35rem" }}>
              lexicon {mappingReport.lexicon.total_tokens}개, disease catalog {mappingReport.disease_catalog.total_rows}개, profiles finding {mappingReport.profiles.finding_count}개
            </div>
            <div style={{ marginTop: "0.35rem" }}>
              누락/불일치:
              {" "}
              <code>
                finding↔lexicon {mappingReport.cross_check.profiles_finding_missing_in_lexicon.length}건
              </code>
              {" · "}
              <code>
                disease↔csv {mappingReport.cross_check.profiles_disease_missing_in_csv.length}건
              </code>
              {" · "}
              <code>
                EN mismatch {mappingReport.cross_check.profiles_disease_en_mismatch_vs_csv.length}건
              </code>
            </div>
          </div>
        )}
      </section>
      <div style={{ marginBottom: "0.75rem", display: "flex", gap: "0.5rem", alignItems: "center" }}>
        <label style={{ color: "#8b949e", fontSize: "0.9rem" }}>탐색 깊이</label>
        <select
          value={depth}
          onChange={(e) => setDepth(Number(e.target.value))}
          style={{
            padding: "0.35rem 0.5rem",
            background: "#21262d",
            border: "1px solid #30363d",
            borderRadius: 6,
            color: "#e6edf3",
          }}
        >
          <option value={1}>1-hop</option>
          <option value={2}>2-hop</option>
          <option value={3}>3-hop</option>
        </select>
        {centerUri && (
          <span style={{ color: "#8b949e", fontSize: "0.85rem" }}>
            중심: <code>{centerUri.split("#").pop() || centerUri}</code>
          </span>
        )}
      </div>
      <SearchBar onSearch={handleSearch} placeholder="노드 (예: 백내장, 눈부심, Disease_RD)" />
      {loading && <p>불러오는 중…</p>}
      {error && <p style={{ color: "#f85149" }}>{error}</p>}
      <div style={{ position: "relative" }}>
        <NodeDetail
          nodeUri={selectedNode?.uri ?? null}
          nodeType={selectedNode?.type}
          onExplore={handleExploreFromNode}
          onClose={() => setSelectedNode(null)}
        />
        <GraphViewer nodes={nodes} edges={edges} onNodeSelect={handleNodeSelect} height="560px" />
      </div>
      <ProvenancePath paths={paths} />
    </div>
  );
}
