import { useState } from "react";

const API_URL = (import.meta.env.VITE_API_URL || "").replace(/\/+$/, "");

export default function App() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    if (!text.trim() || loading) return;

    if (!API_URL) {
      setError("Missing VITE_API_URL in frontend/.env");
      return;
    }

    setLoading(true);
    setError("");

    try {
      let response;
      try {
        response = await fetch(`${API_URL}/analyze`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text }),
        });
      } catch {
        throw new Error("Cannot reach the backend. Is it running?");
      }

      const data = await response.json().catch(() => null);
      if (!response.ok) {
        throw new Error(data?.error || `Request failed with status ${response.status}`);
      }

      setResult(data);
    } catch (err) {
      setResult(null);
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container">
      <h1>Text Analyzer</h1>

      <form onSubmit={handleSubmit} className="form">
        <textarea
          rows={6}
          placeholder="Paste or type text to analyze..."
          value={text}
          onChange={(e) => setText(e.target.value)}
          disabled={loading}
        />
        <button type="submit" disabled={!text.trim() || loading}>
          {loading ? "Analyzing..." : "Submit"}
        </button>
      </form>

      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}

      {result && (
        <section className="card" aria-live="polite">
          <div className="card-header">
            <h2>Result</h2>
            <span className="badge">source: {result.source}</span>
          </div>

          <p className="summary">{result.summary}</p>

          <h3>Items</h3>
          <ul>
            {result.items.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </section>
      )}
    </main>
  );
}
