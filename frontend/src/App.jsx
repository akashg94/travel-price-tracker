import { useState } from "react";

export default function App() {
  const [origin, setOrigin] = useState("JFK");
  const [destination, setDestination] = useState("LAX");
  const [departDate, setDepartDate] = useState("2026-01-10");
  const [returnDate, setReturnDate] = useState("2026-01-15");

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  async function onSearch(e) {
    e.preventDefault();
    setError("");
    setResult(null);
    setLoading(true);

    try {
      const res = await fetch("/api/v1/flights/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          origin: origin.trim().toUpperCase(),
          destination: destination.trim().toUpperCase(),
          depart_date: departDate,
          return_date: returnDate,
          force_refresh: true,
        }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data?.detail || "Request failed");
      }

      setResult(data);
    } catch (err) {
      setError(err.message || "Failed to fetch");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 900, margin: "40px auto", fontFamily: "system-ui" }}>
      <h1>Travel Price Tracker</h1>
      <p>Search flights (Amadeus test env)</p>

      <form onSubmit={onSearch} style={{ display: "grid", gap: 12, gridTemplateColumns: "repeat(2, 1fr)" }}>
        <label>
          Origin (IATA)
          <input value={origin} onChange={(e) => setOrigin(e.target.value)} style={{ width: "100%", padding: 10 }} />
        </label>

        <label>
          Destination (IATA)
          <input value={destination} onChange={(e) => setDestination(e.target.value)} style={{ width: "100%", padding: 10 }} />
        </label>

        <label>
          Depart date
          <input type="date" value={departDate} onChange={(e) => setDepartDate(e.target.value)} style={{ width: "100%", padding: 10 }} />
        </label>

        <label>
          Return date
          <input type="date" value={returnDate} onChange={(e) => setReturnDate(e.target.value)} style={{ width: "100%", padding: 10 }} />
        </label>

        <button type="submit" disabled={loading} style={{ gridColumn: "1 / -1", padding: 12 }}>
          {loading ? "Searching..." : "Search Cheapest"}
        </button>
      </form>

      {error && (
        <div style={{ marginTop: 16, padding: 12, background: "#ffe8e8", border: "1px solid #ffb3b3" }}>
          <b>Error:</b> {error}
          <div style={{ marginTop: 8 }}>
            Tip: Use real IATA codes (JFK, LAX, SFO). Some routes may return no offers in Amadeus test env.
          </div>
        </div>
      )}

      {result && (
        <div style={{ marginTop: 24 }}>
          <h2>Cheapest</h2>
          {result.cheapest ? (
            <div style={{ padding: 12, border: "1px solid #ddd" }}>
              <div><b>Airline:</b> {result.cheapest.airline}</div>
              <div><b>Price:</b> {result.cheapest.price}</div>
              <div><b>Trip ID:</b> {result.trip_id}</div>
            </div>
          ) : (
            <div>No offers returned.</div>
          )}

          <h2 style={{ marginTop: 20 }}>All offers</h2>
          <table width="100%" cellPadding="10" style={{ borderCollapse: "collapse" }}>
            <thead>
              <tr>
                <th align="left">Airline</th>
                <th align="left">Price</th>
                <th align="left">Source</th>
              </tr>
            </thead>
            <tbody>
              {(result.prices || []).map((p) => (
                <tr key={p.price_id} style={{ borderTop: "1px solid #eee" }}>
                  <td>{p.airline}</td>
                  <td>{p.price}</td>
                  <td>{result.source || p.source_id}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
