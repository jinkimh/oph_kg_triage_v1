import { useState, useEffect } from "react";
import { getHealth } from "../lib/api";

export default function CaseHistory() {
  const [health, setHealth] = useState<{ status: string; fuseki: string } | null>(null);

  useEffect(() => {
    getHealth()
      .then(setHealth)
      .catch(() => setHealth({ status: "error", fuseki: "unknown" }));
  }, []);

  return (
    <div>
      <h1 style={{ marginTop: 0 }}>케이스 이력</h1>
      <p style={{ color: "#8b949e" }}>
        케이스 이력은 Fuseki graph/cases에 저장됩니다. 현재 API에는 이력 목록 조회 엔드포인트가 없습니다.
        추후 <code>GET /api/v1/cases</code> 또는 Fuseki 쿼리로 확장할 수 있습니다.
      </p>
      {health && (
        <div style={{ padding: "1rem", background: "#161b22", borderRadius: 8, maxWidth: 400 }}>
          <div>API 상태: {health.status}</div>
          <div>Fuseki: {health.fuseki === "ok" ? "연결됨" : health.fuseki}</div>
        </div>
      )}
    </div>
  );
}
