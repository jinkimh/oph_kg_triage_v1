import { Routes, Route, Link } from "react-router-dom";
import KGExplorer from "./pages/KGExplorer";
import TriageInput from "./pages/TriageInput";
import CaseHistory from "./pages/CaseHistory";

function App() {
  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <nav
        style={{
          padding: "0.75rem 1.5rem",
          borderBottom: "1px solid #21262d",
          display: "flex",
          gap: "1.5rem",
          alignItems: "center",
        }}
      >
        <Link to="/" style={{ fontWeight: 700, fontSize: "1.1rem" }}>
          안과 트리아지 KG
        </Link>
        <Link to="/explore">KG 탐색</Link>
        <Link to="/cases">케이스 이력</Link>
      </nav>
      <main style={{ flex: 1, padding: "1.5rem" }}>
        <Routes>
          <Route path="/" element={<TriageInput />} />
          <Route path="/explore" element={<KGExplorer />} />
          <Route path="/triage" element={<TriageInput />} />
          <Route path="/cases" element={<CaseHistory />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;
