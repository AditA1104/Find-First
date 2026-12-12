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

STYLE = """<link href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;600;700&display=swap" rel="stylesheet">
<style>
:root { --bg:#e9e9e9; --ink:#1b1e36; --muted:#54586e; --accent:#5b2fa8; --lav:#b085e8; --lime:#d6f57a; --ok:#2f6b1f; }
* { box-sizing:border-box; }
html { overflow-x:hidden; }
body { font-family:Lexend,system-ui,sans-serif; font-weight:300; line-height:1.55; max-width:820px; margin:0 auto; padding:32px 20px 72px; background:var(--bg); color:var(--ink); }
h1,h2,h3,h4,strong { font-weight:700; line-height:1.2; }
h1 { font-size:clamp(34px,7vw,50px); margin:0 0 12px; }
a { color:var(--accent); }
.pill-row { display:flex; gap:10px; flex-wrap:wrap; margin-bottom:28px; }
.pill,.tag { font-size:13px; font-weight:400; border:1.5px solid var(--ink); border-radius:99px; padding:4px 14px; background:#fff; }
.tag { display:inline-block; background:var(--lime); padding:1px 10px; }
.card { background:#fff; border:1.5px solid var(--ink); border-radius:18px; box-shadow:4px 5px 0 var(--ink); padding:22px; margin-bottom:28px; }
.subcard { background:#f4f4f4; border:1.5px solid var(--ink); border-radius:14px; padding:14px; margin:12px 0; overflow-wrap:anywhere; }
.msg-box { background:#fff; border:1.5px solid var(--ink); border-radius:12px; padding:10px; margin-top:8px; font-size:14px; overflow-wrap:anywhere; }
input,textarea,select { width:100%; font:inherit; padding:11px 16px; border:1.5px solid var(--ink); border-radius:14px; background:#fff; color:var(--ink); margin:5px 0 10px; }
button,.try-btn { font:600 14px Lexend,system-ui,sans-serif; padding:11px 24px; border-radius:99px; border:1.5px solid var(--ink); background:var(--lav); color:var(--ink); box-shadow:3px 4px 0 var(--ink); cursor:pointer; margin:0 4px 6px 0; }
button:active { transform:translate(2px,3px); box-shadow:1px 1px 0 var(--ink); }
.btn-sm,.btn-ghost,.opt { background:#fff; }
.btn-sm { padding:6px 14px; font-size:13px; }
.row { display:flex; gap:8px; margin:6px 0 16px; }
.opt { flex:1; }
.opt.active { background:var(--lime); }
.submit { width:100%; }
input[type=checkbox] { width:auto; }
.try-btn { display:block; text-align:center; text-decoration:none; margin-top:14px; background:var(--lime); }
:focus-visible { outline:3px solid var(--accent); outline-offset:2px; }
pre { background:var(--ink); color:#fff; padding:14px; border-radius:14px; overflow-x:auto; font-size:12px; }
.funnel { display:flex; gap:8px; margin-bottom:12px; }
.fbox { flex:1; text-align:center; background:var(--lime); border:1.5px solid var(--ink); border-radius:14px; padding:10px 4px; }
.fbox strong { font-size:24px; }
table { width:100%; border-collapse:collapse; font-size:14px; }
th,td { text-align:left; padding:8px 4px; border-bottom:1px solid var(--ink); }
.hero { display:flex; flex-wrap:wrap; gap:28px; align-items:center; }
.hero > div { flex:1 1 300px; }
.art { background:var(--lime); border:1.5px solid var(--ink); border-radius:24px; padding:22px; }
.note { background:#fff; border:1.5px solid var(--ink); border-radius:14px; box-shadow:3px 4px 0 var(--ink); padding:12px 14px; margin:0 26px 14px 0; font-weight:400; }
.note + .note { margin:0 0 0 26px; background:var(--lav); }
.band { background:var(--ink); color:#fff; text-align:center; margin:44px calc(50% - 50vw); padding:36px calc(50vw - 50% + 20px); }
.band span { display:inline-block; background:var(--lime); color:var(--ink); border-radius:6px; padding:4px 14px; font-weight:400; margin:4px; }
</style>"""


def e(value) -> str:
    return html.escape(str(value))


app = FastAPI(title="Find-First — Get Your First 10 Real Users")


@app.get("/", response_class=HTMLResponse)
async def home() -> str:
    m = await get_global_metrics()
    asi_url = os.getenv("ASI_ONE_AGENT_URL", "https://asi1.ai")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Find-First — Get Your First 10 Real Users</title>
  {STYLE}
</head>
<body>
  <div class="pill-row">
    <span class="pill">No login required</span>
    <span class="pill">Projects: {m['projects_created']}</span>
    <span class="pill">Tester Feedback: {m['feedback_collected']}</span>
    <span class="pill">Fixes Shipped: {m['fixes_done']}</span>
  </div>

  <div class="hero">
    <div>
      <h1>Find your first <strong>10 users</strong></h1>
      <p>Paste your app link. Get a plan, a tester link and a ranked list of what to fix.</p>
      <a href="#name"><button type="button">Get started</button></a>
    </div>
    <div class="art" aria-hidden="true">
      <div class="note">Tester: “Where do I click first?”</div>
      <div class="note">Fix first: unclear first screen</div>
    </div>
  </div>
  <div class="band"><h2>How it works</h2><span>Plan</span><span>Reach out</span><span>Collect feedback</span><span>Fix and repeat</span></div>

  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
      <strong>Create Your Outreach Plan & Tester Link</strong>
      <button type="button" class="btn-ghost" onclick="fillDemo()">Fill Demo Project</button>
    </div>
    <input id="name" placeholder="App Name (e.g., Find-First)" />
    <input id="link" placeholder="Live App Link (https://...)" />
    <input id="desc" placeholder="One-line description (what it does & who it helps)" />
    <input id="target" placeholder="Target users if known (optional)" />
    <button class="btn-main" id="go-btn" onclick="createProj()">Get My Plan & Tester Link →</button>
  </div>

  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <strong>Fetch.ai ASI:One Specialist Agent + Nebius Open Models</strong>
      <a href="{asi_url}" target="_blank" style="color:var(--accent);font-size:13px;">Open in ASI:One ↗</a>
    </div>
    <p style="color:var(--muted);font-size:13px;">Other agents or builders can hire Find-First directly via <code>POST /api/agent</code> (powered by Nebius Token Factory).</p>
    <button type="button" class="btn-ghost" onclick="testAgent()">Run Live Fetch.ai Agent Request</button>
    <pre id="agent-out" style="display:none;margin-top:10px;"></pre>
  </div>

  <script>
    function fillDemo() {{
      document.getElementById('name').value = "Find-First";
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
          description: 'Find-First user feedback ranker',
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
          <p style="margin:4px 0 10px;font-size:14px;color:var(--accent);"><strong>Where to find:</strong> {e(g.get('where_to_find',''))}</p>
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
          <p style="margin:8px 0 2px;font-size:12px;color:var(--muted);">WHAT USERS ACTUALLY SAID:</p>
          <ul style="margin:2px 0 8px;padding-left:18px;font-size:13px;">{quotes_li}</ul>
          <p style="margin:0;font-size:13px;color:var(--ok);"><strong>AI Suggested Fix:</strong> {e(fx['ai_suggestion'])}</p>
        </div>"""
    if not fixes_html:
        fixes_html = "<p style='color:var(--muted);font-size:14px;'>No feedback yet—share your Tester Link above or paste WhatsApp replies below.</p>"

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
  <title>{e(proj['name'])} — Find-First Workspace</title>
  {STYLE}
</head>
<body>
  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <h2 style="margin:0;">{e(proj['name'])}</h2>
      <span style="font-size:12px;color:var(--accent);">Nebius: {e(proj['last_model'])} · {proj['last_latency_ms']}ms</span>
    </div>
    <p style="color:var(--muted);margin:4px 0 12px;">{e(proj['description'])}</p>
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
    <p style="color:var(--ok);font-weight:600;margin-top:0;">Goal: {e(plan.get('goal',''))}</p>
    {groups_html}
  </div>

  <div class="card">
    <h3 style="margin-top:0;">3. Outreach Funnel & Next-Step Coach</h3>
    <div class="funnel">
      <div class="fbox"><strong>{f['sent']}</strong><div style="font-size:12px;color:var(--muted);">Messaged</div></div>
      <div class="fbox"><strong>{f['replied']}</strong><div style="font-size:12px;color:var(--muted);">Replied</div></div>
      <div class="fbox"><strong>{f['tried']}</strong><div style="font-size:12px;color:var(--muted);">Tried</div></div>
      <div class="fbox"><strong>{f['gave_feedback']}</strong><div style="font-size:12px;color:var(--muted);">Feedback</div></div>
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
      box.innerHTML = `<strong>Weakest step:</strong> ${{x(d.weakest_step)}}<br/><strong>Fix these 2 things:</strong> ${{x(d.two_fixes.join(' · '))}}<br/><strong>Updated message:</strong> ${{x(msg)}} <div style="font-size:11px;color:var(--accent);margin-top:4px;">Nebius: ${{x(d.model)}} · ${{d.latency_ms}}ms</div>`;
    }}
  </script>
</body>
</html>"""


@app.get("/t/{project_id}", response_class=HTMLResponse)
async def tester_page(project_id: str) -> str:
    proj = await get_project_public(project_id)
    if not proj:
        return "<h2>Tester link not found. <a href='/'>Create one on Find-First</a></h2>"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Test {e(proj['name'])} — Find-First</title>
  {STYLE}
</head>
<body>
  <div class="card">
    <div style="font-size:12px;color:var(--accent);">NO LOGIN · 30-SECOND TESTER FEEDBACK</div>
    <h2 style="margin:6px 0;">{e(proj['name'])}</h2>
    <p style="color:var(--muted);margin:0;">{e(proj['description'])}</p>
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

  <footer>Made with <strong>Find-First</strong>. <a href="/">Get your own tester link →</a></footer>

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
        document.getElementById('fcard').innerHTML = "<h3 style='color:var(--ok);margin-top:0;'>Feedback sent!</h3><p>Want your own tester link? <a href='/' style='color:var(--accent);'>Create one on Find-First →</a></p>";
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