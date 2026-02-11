import { Component, ReactNode } from "react";

interface ErrorBoundaryProps {
  children: ReactNode;
}

interface ErrorBoundaryState {
  hasError: boolean;
  message: string;
}

export default class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  state: ErrorBoundaryState = {
    hasError: false,
    message: "",
  };

  static getDerivedStateFromError(error: Error): ErrorBoundaryState {
    return {
      hasError: true,
      message: error?.message || "알 수 없는 렌더링 오류",
    };
  }

  componentDidCatch(error: Error, errorInfo: unknown) {
    // eslint-disable-next-line no-console
    console.error("Unhandled React render error:", error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div
          style={{
            minHeight: "100vh",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            padding: "1rem",
            background: "#0f1419",
            color: "#f85149",
            textAlign: "center",
          }}
        >
          <div>
            <div style={{ fontWeight: 700, marginBottom: "0.5rem" }}>화면 렌더링 오류가 발생했습니다.</div>
            <div style={{ color: "#e6edf3", marginBottom: "0.75rem" }}>
              새로고침 후 다시 시도해 주세요. 문제가 반복되면 검색어/탐색 깊이를 바꿔주세요.
            </div>
            <code style={{ color: "#f85149" }}>{this.state.message}</code>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
