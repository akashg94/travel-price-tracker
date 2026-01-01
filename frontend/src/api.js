const API_BASE = "http://localhost:8000/api/v1";

export async function searchFlights(payload) {
  const res = await fetch(`${API_BASE}/flights/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const txt = await res.text().catch(() => "");
    throw new Error(`Failed to fetch (${res.status}): ${txt}`);
  }

  return res.json();
}
