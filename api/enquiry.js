// Receives website enquiry forms and emails them to the FSC inbox via Resend.
// Required environment variables (Vercel project settings):
//   RESEND_API_KEY  - API key from resend.com
//   EMAIL_FROM      - verified sender, e.g. "Five Star Cleaners Website <enquiries@fivestarcleaners.uk>"
// Optional:
//   ENQUIRY_TO      - recipient (defaults to info@fivestarcleaners.uk)

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const clean = (s, max) => String(s ?? "").replace(/[\u0000-\u001f\u007f]+/g, " ").trim().slice(0, max);

module.exports = async (req, res) => {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "POST") return res.status(405).json({ error: "method_not_allowed" });

  const body = typeof req.body === "string" ? safeParse(req.body) : req.body || {};
  // Honeypot: real visitors never fill this in. Pretend success for bots.
  if (body.website) return res.status(200).json({ ok: true });

  const subject = clean(body.subject, 120) || "Website enquiry";
  const input = body.fields && typeof body.fields === "object" ? body.fields : {};
  const fields = Object.entries(input).slice(0, 30)
    .map(([k, v]) => [clean(k, 60), String(v ?? "").replace(/\r/g, "").trim().slice(0, 4000)])
    .filter(([k, v]) => k && v);

  const email = clean(input.Email, 200);
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || !fields.some(([k]) => k === "Name")) {
    return res.status(400).json({ error: "invalid", message: "Please provide your name and a valid email address." });
  }

  const key = process.env.RESEND_API_KEY;
  if (!key) return res.status(503).json({ error: "not_configured" });

  const to = process.env.ENQUIRY_TO || "info@fivestarcleaners.uk";
  const from = process.env.EMAIL_FROM || "Five Star Cleaners Website <onboarding@resend.dev>";
  const text = fields.map(([k, v]) => `${k}: ${v}`).join("\n");
  const html = `<h2>${esc(subject)}</h2><table cellpadding="6" style="border-collapse:collapse;font-family:sans-serif">${fields
    .map(([k, v]) => `<tr><td style="vertical-align:top;color:#555"><strong>${esc(k)}</strong></td><td>${esc(v).replace(/\n/g, "<br>")}</td></tr>`)
    .join("")}</table>`;

  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body: JSON.stringify({ from, to: [to], reply_to: email, subject: `${subject} – ${clean(input.Name, 80)}`, text, html }),
    });
    if (!r.ok) {
      console.error("Resend error", r.status, await r.text());
      return res.status(502).json({ error: "send_failed" });
    }
    const sent = await r.json().catch(() => ({}));
    return res.status(200).json({ ok: true, id: sent.id });
  } catch (e) {
    console.error("Enquiry send failed", e);
    return res.status(502).json({ error: "send_failed" });
  }
};

function safeParse(s) { try { return JSON.parse(s); } catch { return {}; } }
