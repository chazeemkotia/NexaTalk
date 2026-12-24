const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type"
};

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "OPTIONS") return new Response(null, { headers: cors });
    if (url.pathname !== "/api/chat") return json({ error: "NEXA TALK API is running. Use POST /api/chat." }, 200);
    if (request.method !== "POST") return json({ error: "Method not allowed" }, 405);
    if (!env.GEMINI_API_KEY) return json({ error: "GEMINI_API_KEY secret is not configured in Cloudflare Production." }, 500);
    try {
      const raw = await request.text();
      if (raw.length > 6_000_000) return json({ error: "Request too large. Choose a smaller image." }, 413);
      const body = JSON.parse(raw);
      const parts = [{ text: String(body.message || "Hello") }];
      if (body.image && body.image.data && body.image.mime) {
        parts.push({ inline_data: { mime_type: body.image.mime, data: body.image.data } });
      }
      const contents = [];
      const history = Array.isArray(body.history) ? body.history.slice(-16) : [];
      for (const item of history) {
        if (!item || !["user", "model"].includes(item.role)) continue;
        const txt = item.parts?.map(p => p.text || "").join("\n");
        if (txt) contents.push({ role: item.role, parts: [{ text: txt }] });
      }
      // Avoid duplicating the latest user message already present in history.
      const last = contents[contents.length - 1];
      if (!(last && last.role === "user" && last.parts?.[0]?.text === String(body.message || "Hello"))) {
        contents.push({ role: "user", parts });
      } else if (body.image) {
        last.parts.push(parts[1]);
      }
      const model = "gemini-2.5-flash";
      const api = `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${env.GEMINI_API_KEY}`;
      const upstream = await fetch(api, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ contents, generationConfig: { temperature: 0.7, maxOutputTokens: 1024 } })
      });
      const result = await upstream.json();
      if (!upstream.ok) return json({ error: result.error?.message || "Gemini request failed" }, upstream.status);
      const reply = result.candidates?.[0]?.content?.parts?.map(p => p.text || "").join("") || "No response returned.";
      return json({ reply }, 200);
    } catch (err) {
      return json({ error: err.message || "Unexpected server error" }, 500);
    }
  }
};

function json(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: { ...cors, "Content-Type": "application/json" } });
}
