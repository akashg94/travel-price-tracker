const API_BASE = "http://localhost:8000";

export async function searchFlights(payload) {
  const res = await fetch(`${API_BASE}/api/v1/flights/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || "Failed to fetch");
  }

  return res.json();
}
