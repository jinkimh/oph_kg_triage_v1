import { useState } from "react";

interface SearchBarProps {
  onSearch: (value: string) => void;
  placeholder?: string;
}

export default function SearchBar({ onSearch, placeholder = "노드 URI/이름 (예: 백내장, 눈부심, Disease_RD) 검색" }: SearchBarProps) {
  const [value, setValue] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSearch(value.trim() || "Disease_RD");
  };

  return (
    <form onSubmit={handleSubmit} style={{ display: "flex", gap: "0.5rem", marginBottom: "1rem" }}>
      <input
        type="text"
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder={placeholder}
        style={{
          flex: 1,
          padding: "0.5rem 0.75rem",
          background: "#21262d",
          border: "1px solid #30363d",
          borderRadius: 6,
          color: "#e6edf3",
          fontSize: "1rem",
        }}
      />
      <button
        type="submit"
        style={{
          padding: "0.5rem 1rem",
          background: "#238636",
          border: "none",
          borderRadius: 6,
          color: "#fff",
          cursor: "pointer",
        }}
      >
        검색
      </button>
    </form>
  );
}
