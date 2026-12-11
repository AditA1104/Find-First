import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from engine import (
    extract_linq_payload,
    get_stats_summary,
    send_linq_reply,
    start_session,
    step_session,
)

app = FastAPI(title="Scam Dojo — Merry Shipmas")


@app.get("/", response_class=HTMLResponse)
async def home() -> str:
    linq_handle = os.getenv("LINQ_BOT_HANDLE", "Linq sandbox number/handle")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Scam Dojo</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 680px; margin: 24px auto; padding: 0 16px; background: #0f172a; color: #f8fafc; }}
    .banner {{ background: #f59e0b; color: #111827; padding: 8px 12px; border-radius: 8px; font-weight: 700; font-size: 13px; }}
    .stats {{ display: flex; gap: 12px; margin: 12px 0; flex-wrap: wrap; font-size: 13px; color: #cbd5e1; }}
    .pill {{ background: #1e293b; padding: 6px 10px; border-radius: 999px; }}
    .controls {{ display: flex; gap: 8px; flex-wrap: wrap; margin: 12px 0; }}
    button {{ padding: 10px 14px; border-radius: 8px; border: none; cursor: pointer; font-weight: 600; }}
    .btn-primary {{ background: #38bdf8; color: #0f172a; }}
    .btn-danger {{ background: #ef4444; color: #fff; }}
    .chat {{ background: #1e293b; border-radius: 12px; padding: 14px; min-height: 220px; max-height: 360px; overflow-y: auto; }}
    .msg {{ margin: 8px 0; padding: 10px 12px; border-radius: 10px; line-height: 1.4; }}
    .assistant {{ background: #334155; }}
    .user {{ background: #0284c7; text-align: right; }}
    .row {{ display: flex; gap: 8px; margin-top: 10px; }}
    input {{ flex: 1; padding: 10px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: #fff; font-size: 15px; }}
    .card {{ background: #1e293b; border: 1px solid #38bdf8; border-radius: 12px; padding: 14px; margin-top: 14px; }}
  </style>
</head>
<body>
  <div class="banner">[SIMULATION DRILL] Defensive Scam Practice — No login required · Text channel: {linq_handle}</div>
  <h1>Scam Dojo</h1>
  <p style="color:#94a3b8; margin-top:4px;">Practice spotting scam pressure before real money or panic hits. Type <strong>HANG UP</strong> anytime to end and score.</p>

  <div class="stats" id="stats">Loading stats...</div>

  <div class="controls">
    <button class="btn-primary" onclick="startDrill('digital_arrest')">Start: Digital Arrest Drill</button>
    <button class="btn-primary" onclick="startDrill('fake_job')">Start: Fake Job Drill</button>
    <button class="btn-danger" onclick="sendText('HANG UP')">HANG UP / BLOCK</button>
  </div>

  <div class="chat" id="chat"></div>

  <div class="row">
    <input id="inp" placeholder="Type your reply to the simulated caller..." onkeydown="if(event.key==='Enter') sendInput()" />
    <button class="btn-primary" onclick="sendInput()">Send</button>
  </div>

  <div id="scorecard"></div>

  <script>
    let sid = null;

    async function refreshStats() {{
      const r = await fetch('/api/stats');
      const s = await r.json();
      document.getElementById('stats').innerHTML =
        `<span class="pill">Drills started: ${{s.total_drills}}</span>` +
        `<span class="pill">Completed: ${{s.completed_drills}}</span>` +
        `<span class="pill">Attempt 1 avg: ${{s.avg_attempt_1 ?? '-'}}/5</span>` +
        `<span class="pill">Attempt 2 avg: ${{s.avg_attempt_2 ?? '-'}}/5</span>`;
    }}

    function renderSession(data) {{
      sid = data.session_id;
      const chat = document.getElementById('chat');
      chat.innerHTML = data.history.map(m =>
        `<div class="msg ${{m.role}}">${{m.content}}</div>`
      ).join('');
      chat.scrollTop = chat.scrollHeight;

      const scEl = document.getElementById('scorecard');
      if (data.scorecard) {{
        const sc = data.scorecard;
        scEl.innerHTML = `
          <div class="card">
            <h3>Red-Flag Scorecard: ${{sc.score_out_of_5}} / 5 (Attempt #${{data.attempt_number}})</h3>
            <p>${{sc.verdict}}</p>
            <p><strong>Red flags spotted:</strong> ${{(sc.red_flags_spotted || []).join(', ')}}</p>
            <ul>${{(sc.takeaways || []).map(t => `<li>${{t}}</li>`).join('')}}</ul>
            <button class="btn-primary" onclick="startDrill('${{data.scenario_key}}')">Retry for Attempt #2</button>
          </div>`;
      }} else {{
        scEl.innerHTML = '';
      }}
      refreshStats();
    }}

    async function startDrill(scenario) {{
      const r = await fetch('/api/start', {{
        method: 'POST',
        headers: {{'Content-Type': 'application/json'}},
        body: JSON.stringify({{scenario}})
      }});
      renderSession(await r.json());
    }}

    async function sendText(text) {{
      if (!sid) await startDrill('digital_arrest');
      const r = await fetch('/api/step', {{
        method: 'POST',
        headers: {{'Content-Type': 'application/json'}},
        body: JSON.stringify({{session_id: sid, message: text}})
      }});
      renderSession(await r.json());
    }}

    function sendInput() {{
      const el = document.getElementById('inp');
      const val = el.value.trim();
      if (!val) return;
      el.value = '';
      sendText(val);
    }}

    refreshStats();
    startDrill('digital_arrest');
  </script>
</body>
</html>"""


@app.get("/api/stats")
async def api_stats() -> JSONResponse:
    return JSONResponse(get_stats_summary())


@app.post("/api/start")
async def api_start(request: Request) -> JSONResponse:
    body = await request.json()
    scenario = str(body.get("scenario", "digital_arrest"))
    user_key = body.get("user_key")
    return JSONResponse(start_session(scenario, user_key))


@app.post("/api/step")
async def api_step(request: Request) -> JSONResponse:
    body = await request.json()
    sid = str(body.get("session_id", ""))
    msg = str(body.get("message", ""))
    if not msg.strip():
        return JSONResponse({"error": "Empty message"}, status_code=400)
    return JSONResponse(await step_session(sid, msg))


@app.post("/webhook")
async def linq_webhook(request: Request) -> JSONResponse:
    payload = await request.json()
    sender, text = extract_linq_payload(payload)
    if not text:
        return JSONResponse({"status": "ignored"})

    session_key = f"linq_{sender or 'anon'}"
    session = await step_session(session_key, text)
    if session["status"] == "completed" and session.get("scorecard"):
        sc = session["scorecard"]
        reply = (
            f"Scam Dojo Scorecard: {sc['score_out_of_5']}/5. {sc['verdict']} "
            f"Red flags: {', '.join(sc.get('red_flags_spotted', [])[:3])}. "
            "Reply 'start' to try again!"
        )
    else:
        reply = session["history"][-1]["content"]

    await send_linq_reply(sender, reply)
    return JSONResponse({"status": "ok", "reply": reply})