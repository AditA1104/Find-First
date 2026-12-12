import html
import os
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from engine import (
    add_outreach,
    create_project,
    generate_coach_advice,
    get_global_metrics,
    get_project_by_token,
    get_project_public,
    ingest_pasted_feedback,
    run_fetch_agent,
    submit_feedback,
    toggle_fix_done,
    update_outreach_status,
)

def e(value) -> str:
    return html.escape(str(value))


app = FastAPI(title="First Ten — Get Your First 10 Real Users")


@app.get("/", response_class=HTMLResponse)
async def home() -> str:
    m = await get_global_metrics()
    asi_url = os.getenv("ASI_ONE_AGENT_URL", "https://asi1.ai")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>First Ten — Get Your First 10 Real Users</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 740px; margin: 24px auto; padding: 0 16px; background: #0f172a; color: #f8fafc; }}
    .pill-row {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }}
    .pill {{ background: #1e293b; border: 1px solid #334155; padding: 6px 11px; border-radius: 999px; font-size: 13px; color: #38bdf8; }}
    .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 18px; margin-bottom: 16px; }}
    input, textarea {{ width: 100%; padding: 11px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: #fff; box-sizing: border-box; margin: 6px 0 12px; font-size: 15px; }}
    button {{ padding: 11px 16px; border-radius: 8px; border: none; font-weight: 700; cursor: pointer; font-size: 14px; }}
    .btn-main {{ background: #38bdf8; color: #0f172a; }}
    .btn-ghost {{ background: #334155; color: #f8fafc; }}
    pre {{ background: #0f172a; padding: 12px; border-radius: 8px; overflow-x: auto; font-size: 12px; color: #cbd5e1; }}
  </style>
</head>
<body>
  <div class="pill-row">
    <span class="pill">No login required</span>
    <span class="pill">Projects: {m['projects_created']}</span>
    <span class="pill">Tester Feedback: {m['feedback_collected']}</span>
    <span class="pill">Fixes Shipped: {m['fixes_done']}</span>
  </div>

  <h1 style="margin:0 0 6px;">First Ten</h1>
  <p style="color:#94a3b8;margin-top:0;">Paste your app link and a one-line description. Get a targeted outreach plan, a shareable zero-login <strong>Tester Link</strong>, and a ranked fix list.</p>

  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
      <strong>Create Your Outreach Plan & Tester Link</strong>
      <button type="button" class="btn-ghost" onclick="fillDemo()">Fill Demo Project</button>
    </div>
    <input id="name" placeholder="App Name (e.g., First Ten)" />
    <input id="link" placeholder="Live App Link (https://...)" />
    <input id="desc" placeholder="One-line description (what it does & who it helps)" />
    <input id="target" placeholder="Target users if known (optional)" />
    <button class="btn-main" id="go-btn" onclick="createProj()">Get My Plan & Tester Link →</button>
  </div>

  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <strong>Fetch.ai ASI:One Specialist Agent + Nebius Open Models</strong>
      <a href="{asi_url}" target="_blank" style="color:#38bdf8;font-size:13px;">Open in ASI:One ↗</a>
    </div>
    <p style="color:#94a3b8;font-size:13px;">Other agents or builders can hire First Ten directly via <code>POST /api/agent</code> (powered by Nebius Token Factory).</p>
    <button type="button" class="btn-ghost" onclick="testAgent()">Run Live Fetch.ai Agent Request</button>
    <pre id="agent-out" style="display:none;margin-top:10px;"></pre>
  </div>

  <script>
    function fillDemo() {{
      document.getElementById('name').value = "First Ten";
      document.getElementById('link').value = window.location.origin;
      document.getElementById('desc').value = "Helps beginner builders get their first 10 real users and rank feedback into fixes";
      document.getElementById('target').value = "Hackathon builders and student founders";
    }}

    async function createProj() {{
      const link = document.getElementById('link').value.trim();
      const description = document.getElementById('desc').value.trim();
      if (!link || !description) {{ alert("Enter both your app link and a 1-line description."); return; }}
      const btn = document.getElementById('go-btn');
      btn.disabled = true; btn.textContent = "Generating plan on Nebius...";
      const r = await fetch('/api/projects', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{
          name: document.getElementById('name').value.trim(),
          link,
          description,
          target_users: document.getElementById('target').value.trim()
        }})
      }});
      const d = await r.json();
      window.location.href = `/p/${{d.private_token}}`;
    }}

    async function testAgent() {{
      const out = document.getElementById('agent-out');
      out.style.display = 'block';
      out.textContent = 'Calling Fetch.ai specialist endpoint on Nebius...';
      const r = await fetch('/api/agent', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{
          task: 'rank',
          app_link: window.location.origin,
          description: 'First Ten user feedback ranker',
          feedback_lines: [
            'First screen took 10 seconds to understand',
            'Not sure what button to click first',
            'Loaded a bit slow on mobile data'
          ]
        }})
      }});
      out.textContent = JSON.stringify(await r.json(), null, 2);
    }}
  </script>
</body>
</html>"""


@app.get("/p/{private_token}", response_class=HTMLResponse)
async def workspace(private_token: str, request: Request) -> str:
    proj = await get_project_by_token(private_token)
    if not proj:
        return "<h2>Project not found. <a href='/'>Start here</a></h2>"

    base = str(request.base_url).rstrip("/")
    tester_url = f"{base}/t/{proj['id']}"
    priv_url = f"{base}/p/{private_token}"
    plan = proj["plan"]
    link_check = e(plan.get("link_check", ""))

    groups_html = ""
    for g in plan.get("groups", []):
        eng = g.get("english_message", "").replace("{tester_link}", tester_url)
        eng = e(eng)
        hin = g.get("hinglish_message", "").replace("{tester_link}", tester_url)
        hin = e(hin)
        groups_html += f"""
        <div class="subcard">
          <h4 style="margin:0 0 4px;">{e(g.get('group_name',''))}</h4>
          <p style="margin:4px 0;font-size:14px;"><strong>Why they care:</strong> {e(g.get('why_they_care',''))}</p>
          <p style="margin:4px 0 10px;font-size:14px;color:#38bdf8;"><strong>Where to find:</strong> {e(g.get('where_to_find',''))}</p>
          <div class="msg-box"><strong>English:</strong> <span class="mtxt">{eng}</span> <button class="btn-sm" onclick="copyTxt(this)">Copy</button></div>
          <div class="msg-box"><strong>Hinglish:</strong> <span class="mtxt">{hin}</span> <button class="btn-sm" onclick="copyTxt(this)">Copy</button></div>
        </div>"""

    fixes_html = ""
    for fx in proj["fixes"]:
        quotes_li = "".join(f"<li>“{e(q)}”</li>" for q in fx.get("quotes", []))
        done_style = "opacity:0.5;text-decoration:line-through;" if fx["status"] == "done" else ""
        chk = "checked" if fx["status"] == "done" else ""
        fixes_html += f"""
        <div class="subcard" style="{done_style}">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span><span class="tag">{e(fx['rank_bucket'])}</span> <strong>{e(fx['issue'])}</strong> ({e(fx['quote_count'])})</span>
            <label style="font-size:13px;cursor:pointer;"><input type="checkbox" {chk} onchange="toggleFix({fx['id']})" /> Done</label>
          </div>
          <p style="margin:8px 0 2px;font-size:12px;color:#94a3b8;">WHAT USERS ACTUALLY SAID:</p>
          <ul style="margin:2px 0 8px;padding-left:18px;font-size:13px;">{quotes_li}</ul>
          <p style="margin:0;font-size:13px;color:#22c55e;"><strong>AI Suggested Fix:</strong> {e(fx['ai_suggestion'])}</p>
        </div>"""
    if not fixes_html:
        fixes_html = "<p style='color:#94a3b8;font-size:14px;'>No feedback yet—share your Tester Link above or paste WhatsApp replies below.</p>"

    outreach_rows_html = ""
    for o in proj["outreach"]:
        opts = "".join(
            f"<option value='{st}' {'selected' if o['status']==st else ''}>{st}</option>"
            for st in ("sent", "replied", "tried", "gave_feedback")
        )
        outreach_rows_html += f"""
        <tr>
          <td>{e(o['who'])}</td>
          <td>{e(o['channel'])}</td>
          <td><select onchange="updOutreach({o['id']}, this.value)">{opts}</select></td>
        </tr>"""

    f = proj["funnel"]
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{e(proj['name'])} — First Ten Workspace</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 820px; margin: 20px auto; padding: 0 16px; background: #0f172a; color: #f8fafc; }}
    .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 16px; margin-bottom: 16px; }}
    .subcard {{ background: #0f172a; border: 1px solid #334155; border-radius: 10px; padding: 12px; margin-top: 10px; }}
    .msg-box {{ background: #1e293b; padding: 8px 10px; border-radius: 8px; font-size: 13px; margin-top: 6px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .tag {{ background: #ef4444; color: #fff; font-size: 11px; font-weight: 700; padding: 2px 7px; border-radius: 6px; margin-right: 6px; }}
    .funnel {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; text-align: center; margin-bottom: 12px; }}
    .fbox {{ background: #0f172a; padding: 10px; border-radius: 8px; border: 1px solid #334155; }}
    input, textarea, select {{ padding: 8px; border-radius: 6px; border: 1px solid #475569; background: #0f172a; color: #fff; }}
    button {{ padding: 9px 13px; border-radius: 8px; border: none; font-weight: 700; cursor: pointer; background: #38bdf8; color: #0f172a; }}
    .btn-sm {{ padding: 5px 9px; font-size: 12px; background: #334155; color: #fff; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; margin-top: 10px; }}
    td, th {{ text-align: left; padding: 8px; border-bottom: 1px solid #334155; }}
  </style>
</head>
<body>
  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <h2 style="margin:0;">{e(proj['name'])}</h2>
      <span style="font-size:12px;color:#38bdf8;">Nebius: {e(proj['last_model'])} · {proj['last_latency_ms']}ms</span>
    </div>
    <p style="color:#94a3b8;margin:4px 0 12px;">{e(proj['description'])}</p>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <button onclick="navigator.clipboard.writeText('{tester_url}');alert('Public Tester Link copied!')">Copy Public Tester Link ({tester_url})</button>
      <a href="{tester_url}" target="_blank"><button type="button" class="btn-sm" style="padding:9px 13px;">Open Tester Page ↗</button></a>
      <button type="button" class="btn-sm" style="padding:9px 13px;" onclick="navigator.clipboard.writeText('{priv_url}');alert('Private workspace link copied!')">Copy Private Workspace Link</button>
    </div>
  </div>

  <div class="card">
    <h3 style="margin-top:0;">1. Ranked Fix List ({len(proj['feedback'])} tester responses)</h3>
    {fixes_html}
    <div style="margin-top:12px;">
      <textarea id="paste-fb" rows="3" style="width:100%;box-sizing:border-box;" placeholder="Paste messy WhatsApp feedback (one comment per line)..."></textarea>
      <button style="margin-top:6px;" onclick="pasteFb()">Add & Re-Rank Fixes</button>
    </div>
  </div>

  <div class="card">
    <h3 style="margin-top:0;">2. Outreach Plan & Copy-Paste Messages</h3>
    <p style="font-size:13px;">Live link check: {link_check}</p>
    <p style="color:#22c55e;font-weight:600;margin-top:0;">Goal: {e(plan.get('goal',''))}</p>
    {groups_html}
  </div>

  <div class="card">
    <h3 style="margin-top:0;">3. Outreach Funnel & Next-Step Coach</h3>
    <div class="funnel">
      <div class="fbox"><strong>{f['sent']}</strong><div style="font-size:12px;color:#94a3b8;">Messaged</div></div>
      <div class="fbox"><strong>{f['replied']}</strong><div style="font-size:12px;color:#94a3b8;">Replied</div></div>
      <div class="fbox"><strong>{f['tried']}</strong><div style="font-size:12px;color:#94a3b8;">Tried</div></div>
      <div class="fbox"><strong>{f['gave_feedback']}</strong><div style="font-size:12px;color:#94a3b8;">Feedback</div></div>
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;">
      <input id="owho" placeholder="Person / group" />
      <input id="ochan" placeholder="Channel (WhatsApp/Discord)" />
      <select id="ostat"><option value="sent">sent</option><option value="replied">replied</option><option value="tried">tried</option><option value="gave_feedback">gave_feedback</option></select>
      <button onclick="addOut()">Log</button>
      <button class="btn-sm" style="padding:9px 13px;" onclick="runCoach()">Run Next-Step Coach</button>
    </div>
    <div id="coach-box" class="subcard" style="display:none;"></div>
    <table><tr><th>Who</th><th>Channel</th><th>Status</th></tr>{outreach_rows_html}</table>
  </div>

  <script>
    function copyTxt(btn) {{
      const txt = btn.parentElement.querySelector('.mtxt').textContent;
      navigator.clipboard.writeText(txt);
      btn.textContent = "Copied!";
      setTimeout(() => btn.textContent = "Copy", 1200);
    }}
    async function pasteFb() {{
      const raw = document.getElementById('paste-fb').value.trim();
      if (!raw) return;
      await fetch('/api/projects/{private_token}/paste-feedback', {{
        method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify({{ raw }})
      }});
      location.reload();
    }}
    async function toggleFix(id) {{
      await fetch(`/api/projects/{private_token}/fixes/${{id}}/toggle`, {{ method: 'POST' }});
      location.reload();
    }}
    async function addOut() {{
      const who = document.getElementById('owho').value.trim();
      const channel = document.getElementById('ochan').value.trim() || 'DM';
      const status = document.getElementById('ostat').value;
      if (!who) return;
      await fetch('/api/projects/{private_token}/outreach', {{
        method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify({{ who, channel, status }})
      }});
      location.reload();
    }}
    async function updOutreach(id, status) {{
      await fetch(`/api/projects/{private_token}/outreach/${{id}}`, {{
        method: 'PATCH', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify({{ status }})
      }});
      location.reload();
    }}
    async function runCoach() {{
      const box = document.getElementById('coach-box');
      box.style.display = 'block';
      box.innerHTML = 'Analyzing funnel on Nebius...';
      const r = await fetch('/api/projects/{private_token}/coach', {{ method: 'POST' }});
      const d = await r.json();
      const msg = (d.updated_message || '').replace('{{tester_link}}', '{tester_url}');
      const x = s => String(s).replace(/[&<>]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;'}})[c]);
      box.innerHTML = `<strong>Weakest step:</strong> ${{x(d.weakest_step)}}<br/><strong>Fix these 2 things:</strong> ${{x(d.two_fixes.join(' · '))}}<br/><strong>Updated message:</strong> ${{x(msg)}} <div style="font-size:11px;color:#38bdf8;margin-top:4px;">Nebius: ${{x(d.model)}} · ${{d.latency_ms}}ms</div>`;
    }}
  </script>
</body>
</html>"""


@app.get("/t/{project_id}", response_class=HTMLResponse)
async def tester_page(project_id: str) -> str:
    proj = await get_project_public(project_id)
    if not proj:
        return "<h2>Tester link not found. <a href='/'>Create one on First Ten</a></h2>"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Test {e(proj['name'])} — First Ten</title>
  <style>
    body {{ font-family: system-ui, sans-serif; max-width: 540px; margin: 24px auto; padding: 0 16px; background: #0f172a; color: #f8fafc; }}
    .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 16px; margin-bottom: 14px; }}
    .try-btn {{ display: block; text-align: center; background: #22c55e; color: #052e16; font-weight: 700; padding: 12px; border-radius: 8px; text-decoration: none; margin-top: 10px; }}
    .row {{ display: flex; gap: 8px; margin: 8px 0 14px; }}
    .opt {{ flex: 1; padding: 10px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: #f8fafc; cursor: pointer; font-weight: 600; }}
    .opt.active {{ background: #38bdf8; color: #0f172a; border-color: #38bdf8; }}
    input {{ width: 100%; padding: 10px; border-radius: 8px; border: 1px solid #475569; background: #0f172a; color: #fff; box-sizing: border-box; margin: 6px 0 14px; }}
    button.submit {{ width: 100%; padding: 12px; border-radius: 8px; border: none; background: #38bdf8; color: #0f172a; font-weight: 700; font-size: 15px; cursor: pointer; }}
    footer {{ text-align: center; margin-top: 18px; font-size: 13px; color: #94a3b8; }}
    footer a {{ color: #38bdf8; }}
  </style>
</head>
<body>
  <div class="card">
    <div style="font-size:12px;color:#38bdf8;">NO LOGIN · 30-SECOND TESTER FEEDBACK</div>
    <h2 style="margin:6px 0;">{e(proj['name'])}</h2>
    <p style="color:#cbd5e1;margin:0;">{e(proj['description'])}</p>
    <a class="try-btn" href="{e(proj['link'])}" target="_blank" rel="noopener">Open App & Try It ↗</a>
  </div>

  <div class="card" id="fcard">
    <label><strong>1. Did you understand what this does?</strong></label>
    <div class="row" data-g="understood">
      <button type="button" class="opt" onclick="pick(this,'yes')">Yes</button>
      <button type="button" class="opt" onclick="pick(this,'kind_of')">Kind of</button>
      <button type="button" class="opt" onclick="pick(this,'no')">No</button>
    </div>

    <label><strong>2. Where did you get stuck?</strong></label>
    <input id="stuck" placeholder="First screen, button label, nowhere..." />

    <label><strong>3. Would you use this again?</strong></label>
    <div class="row" data-g="use_again">
      <button type="button" class="opt" onclick="pick(this,'yes')">Yes</button>
      <button type="button" class="opt" onclick="pick(this,'maybe')">Maybe</button>
      <button type="button" class="opt" onclick="pick(this,'no')">No</button>
    </div>

    <label><strong>4. One thing to fix:</strong></label>
    <input id="fix" placeholder="One honest sentence..." />

    <button class="submit" onclick="sendFb()">Submit Feedback</button>
  </div>

  <footer>Made with <strong>First Ten</strong>. <a href="/">Get your own tester link →</a></footer>

  <script>
    const st = {{ understood: "", use_again: "" }};
    function pick(btn, v) {{
      btn.parentElement.querySelectorAll('.opt').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      st[btn.parentElement.dataset.g] = v;
    }}
    async function sendFb() {{
      const payload = {{
        understood: st.understood || "kind_of",
        stuck_where: document.getElementById('stuck').value.trim(),
        use_again: st.use_again || "maybe",
        one_fix: document.getElementById('fix').value.trim()
      }};
      if (!payload.one_fix && !payload.stuck_where) {{ alert("Tell us at least one thing to fix or where you got stuck!"); return; }}
      const r = await fetch('/api/t/{project_id}/feedback', {{
        method: 'POST', headers: {{ 'Content-Type': 'application/json' }}, body: JSON.stringify(payload)
      }});
      if (r.ok) {{
        document.getElementById('fcard').innerHTML = "<h3 style='color:#22c55e;margin-top:0;'>Feedback sent!</h3><p>Want your own tester link? <a href='/' style='color:#38bdf8;'>Create one on First Ten →</a></p>";
      }}
    }}
  </script>
</body>
</html>"""


@app.post("/api/projects")
async def api_create_project(request: Request) -> JSONResponse:
    b = await request.json()
    proj = await create_project(b.get("name", ""), b.get("link", ""), b.get("description", ""), b.get("target_users", ""))
    return JSONResponse(proj)


@app.post("/api/t/{project_id}/feedback")
async def api_submit_feedback(project_id: str, request: Request) -> JSONResponse:
    b = await request.json()
    res = await submit_feedback(
        project_id,
        "tester_page",
        b.get("understood", ""),
        b.get("stuck_where", ""),
        b.get("use_again", ""),
        b.get("one_fix", ""),
    )
    return JSONResponse(res)


@app.post("/api/projects/{private_token}/paste-feedback")
async def api_paste_feedback(private_token: str, request: Request) -> JSONResponse:
    proj = await get_project_by_token(private_token)
    if not proj:
        return JSONResponse({"error": "not found"}, status_code=404)
    b = await request.json()
    return JSONResponse(await ingest_pasted_feedback(proj["id"], b.get("raw", "")))


@app.post("/api/projects/{private_token}/fixes/{fix_id}/toggle")
async def api_toggle_fix(private_token: str, fix_id: int) -> JSONResponse:
    proj = await get_project_by_token(private_token)
    if not proj or not await toggle_fix_done(proj["id"], fix_id):
        return JSONResponse({"error": "not found"}, status_code=404)
    return JSONResponse({"ok": True})


@app.post("/api/projects/{private_token}/outreach")
async def api_add_outreach(private_token: str, request: Request) -> JSONResponse:
    proj = await get_project_by_token(private_token)
    if not proj:
        return JSONResponse({"error": "not found"}, status_code=404)
    b = await request.json()
    await add_outreach(proj["id"], b.get("who", ""), b.get("channel", "DM"), b.get("status", "sent"))
    return JSONResponse({"ok": True})


@app.patch("/api/projects/{private_token}/outreach/{outreach_id}")
async def api_upd_outreach(private_token: str, outreach_id: int, request: Request) -> JSONResponse:
    proj = await get_project_by_token(private_token)
    if not proj:
        return JSONResponse({"error": "not found"}, status_code=404)
    b = await request.json()
    await update_outreach_status(proj["id"], outreach_id, b.get("status", "sent"))
    return JSONResponse({"ok": True})


@app.post("/api/projects/{private_token}/coach")
async def api_coach(private_token: str) -> JSONResponse:
    proj = await get_project_by_token(private_token)
    if not proj:
        return JSONResponse({"error": "not found"}, status_code=404)
    return JSONResponse(await generate_coach_advice(proj["id"], proj["funnel"]))


@app.post("/api/agent")
async def api_fetch_agent(request: Request) -> JSONResponse:
    b = await request.json()
    res = await run_fetch_agent(
        b.get("task", "plan"),
        b.get("app_link", ""),
        b.get("description", ""),
        b.get("feedback_lines"),
    )
    return JSONResponse(res)


@app.get("/health")
async def health() -> JSONResponse:
    return JSONResponse({"ok": True, **(await get_global_metrics())})