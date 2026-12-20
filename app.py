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


:root {
  --bg: #f8f4ef;
  --ink: #332841;
  --muted: #6f6575;
  --accent: #765795;
  --lav: #e8e0f3;
  --lime: #e68a76;
}

body {
  background: var(--bg);
  color: var(--ink);
}

.card {
  background: #f1eaf6;
  border-color: #ded1e6;
  box-shadow: 0 8px 25px rgba(51, 40, 65, 0.06);
}

.band {
  background: #332841;
  color: #f8f4ef;
}
/* More polished page layout */
body {
  max-width: 1200px;
  padding: 28px 32px 90px;
  font-weight: 400;
}

/* Small, understated information pills */
.pill-row {
  justify-content: center;
  gap: 8px;
  margin-bottom: 54px;
}

.pill {
  background: #f1eaf6;
  border: 1px solid #e1d5e9;
  color: #675676;
  padding: 7px 14px;
  font-size: 12px;
}

/* Large, centred hero */
.hero {
  display: flex;
  flex-direction: column;
  text-align: center;
  gap: 42px;
}

.hero > div {
  flex: initial;
}

.hero > div:first-child {
  max-width: 800px;
  margin: 0 auto;
}

.hero h1 {
  font-size: clamp(48px, 7vw, 88px);
  line-height: 1.02;
  letter-spacing: -0.055em;
  margin-bottom: 22px;
}

.hero h1 strong {
  color: #9874b5;
}

.hero p {
  max-width: 560px;
  margin: 0 auto 28px;
  color: var(--muted);
  font-size: 17px;
  line-height: 1.7;
}

/* A calmer product preview beneath the headline */
.art {
  width: min(100%, 740px);
  margin: 0 auto;
  padding: 30px;
  display: flex;
  gap: 14px;
  text-align: left;
  background: #e8e0f3;
  border: 1px solid #ded1e6;
  border-radius: 22px;
}

.note,
.note + .note {
  flex: 1;
  margin: 0;
  padding: 22px;
  background: #faf7fc;
  border: 1px solid #e3d9e9;
  border-radius: 14px;
  box-shadow: none;
  color: #51435c;
}

/* Cleaner cards and form fields */
.card {
  background: #fffdfb;
  border: 1px solid #e8dfea;
  border-radius: 22px;
  box-shadow: 0 12px 40px rgba(51, 40, 65, 0.06);
  padding: 32px;
  margin: 28px auto;
  max-width: 900px;
}

input, textarea, select {
  background: #faf7fb;
  border: 1px solid #ddd2e2;
  border-radius: 10px;
  padding: 14px 16px;
}

/* Softer, more professional buttons */
button, .try-btn {
  border: 0;
  box-shadow: none;
  background: #60436f;
  color: #fff;
  padding: 14px 24px;
}

.btn-ghost, .btn-sm, .opt {
  background: #f0e9f4;
  color: #44324f;
}

button:hover, .try-btn:hover {
  filter: brightness(0.94);
}

button:active {
  transform: translateY(1px);
  box-shadow: none;
}

/* Process section */
.band {
  margin: 70px calc(50% - 50vw);
  padding: 50px 24px;
  background: #332841;
}

.band h2 {
  font-size: 30px;
  margin: 0 0 20px;
}

.band span {
  background: #e8e0f3;
  color: #44324f;
  border-radius: 99px;
  padding: 9px 18px;
  margin: 5px;
}

@media (max-width: 600px) {
  body {
    padding: 20px 18px 60px;
  }

  .hero h1 {
    font-size: 46px;
  }

  .art {
    flex-direction: column;
    padding: 18px;
  }

  .card {
    padding: 22px;
  }
}
/* Find-First navigation */
.site-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 14px 20px;
  margin-bottom: 76px;
  border: 1.5px solid #6f557d;
  border-radius: 18px;
  background: #f3edf6;
}

.brand {
  color: #332841;
  text-decoration: none;
  font-size: 24px;
  font-weight: 700;
  letter-spacing: -0.06em;
}

.brand span {
  color: #9874b5;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 28px;
}

.nav-links a {
  color: #574b5f;
  text-decoration: none;
  font-size: 13px;
  font-weight: 600;
}

.nav-links a:hover {
  color: #9874b5;
}

.nav-cta {
  background: #60436f;
  color: #fff;
  text-decoration: none;
  padding: 10px 18px;
  border-radius: 99px;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
}

.nav-cta:hover {
  background: #765795;
}

@media (max-width: 600px) {
  .site-nav {
    margin-bottom: 50px;
    padding: 12px 14px;
  }

  .nav-links {
    gap: 12px;
  }

  .nav-links a {
    font-size: 11px;
  }

  .nav-cta {
    padding: 9px 12px;
    font-size: 11px;
  }

  .brand {
    font-size: 20px;
  }
}
/* More definition for cards and inputs */
.card {
  border: 1.5px solid #ad98b8;
}

.art {
  border: 1.5px solid #a88eb8;
}

.note,
.note + .note {
  border: 1.5px solid #b8a4c3;
}

input, textarea, select {
  border: 1.5px solid #b8a4c3;
}
/* Private workspace */
.workspace-page {
  max-width: 1100px;
}

.workspace-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 15px 20px;
  margin-bottom: 32px;
  border: 1.5px solid #a88eb8;
  border-radius: 16px;
  background: #f3edf6;
}

.workspace-label {
  color: #765795;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.1em;
}

.workspace-home {
  color: #60436f;
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
}

.workspace-page > .card {
  max-width: none;
  margin-bottom: 20px;
  border: 1.5px solid #ad98b8;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.workspace-page > .card:hover {
  border-color: #765795;
  box-shadow: 0 14px 34px rgba(51, 40, 65, 0.09);
}

.workspace-page > .card:first-of-type {
  background: #eee5f3;
}

.workspace-page .subcard {
  background: #faf7fb;
  border: 1px solid #c7b5d0;
  border-radius: 14px;
}

.workspace-page .fbox {
  background: #eee5f3;
  border: 1px solid #bda9c8;
  border-radius: 14px;
}

@media (max-width: 600px) {
  .workspace-label {
    display: none;
  }

  .workspace-page .funnel {
    flex-wrap: wrap;
  }

  .workspace-page .fbox {
    flex: 1 1 40%;
  }
}
/* Audience navigator */
.workspace-page .audience-card {
  background: #44324f;
  border: 1.5px solid #6f557d;
  border-radius: 20px;
  color: #f8f4fa;
  padding: 32px;
  text-align: center;
}

.workspace-page .audience-card h4 {
  color: #ffffff;
  font-size: 22px;
}

.workspace-page .audience-card > p {
  color: #eee5f3;
  max-width: 760px;
  margin-left: auto;
  margin-right: auto;
}

/* The audience label and location text have inline colours,
   so override those for contrast on the dark card. */
.workspace-page .audience-card > p[style] {
  color: #e5cbed !important;
}

.workspace-page .audience-card .msg-box {
  background: #f3edf6;
  border: 1.5px solid #d8c6e1;
  border-radius: 16px;
  color: #332841;
  padding: 18px;
  text-align: left;
}

.workspace-page .audience-card .btn-sm {
  background: #ded0e8;
  color: #44324f;
}

#audience-controls {
  text-align: center;
}

#audience-controls button {
  width: 46px;
  height: 46px;
  padding: 0;
  margin: 0 12px;
  font-size: 20px;
  border: 1.5px solid #a88eb8;
}

#audience-controls button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

#audience-position {
  color: #60436f;
  font-weight: 600;
}

@media (max-width: 600px) {
  .workspace-page .audience-card {
    padding: 22px 18px;
  }
}
/* Plan creation card */
.plan-card {
  background: #44324f;
  border: 1.5px solid #6f557d;
  border-radius: 22px;
  color: #f8f4fa;
  padding: 36px;
}

.plan-card strong {
  color: #fff;
  font-size: 20px;
}

.plan-card input {
  background: #f3edf6;
  border: 1.5px solid #d8c6e1;
  border-radius: 12px;
  color: #332841;
  padding: 15px 16px;
}

.plan-card input::placeholder {
  color: #75677b;
}

.plan-card input:focus {
  outline: 3px solid #91b99a;
  outline-offset: 2px;
}

.plan-card .btn-ghost {
  background: #ede1f3;
  color: #44324f;
}

.plan-card .btn-main {
  background: #e8d4f0;
  color: #332841;
  margin-top: 10px;
}

@media (max-width: 600px) {
  .plan-card {
    padding: 24px 18px;
  }
}
/* ASI:One and feedback demo card */
.agent-card {
  background: #44324f;
  border: 1.5px solid #6f557d;
  color: #f8f4fa;
}

.agent-card h2 {
  color: #fff;
  margin: 8px 0 12px;
}

.agent-eyebrow {
  color: #e5cbed;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.1em;
}

.agent-link {
  display: inline-block;
  background: #e8d4f0;
  color: #332841;
  border-radius: 99px;
  padding: 13px 20px;
  margin: 12px 0 24px;
  font-weight: 700;
  text-decoration: none;
}

.demo-panel {
  background: #f3edf6;
  border: 1.5px solid #d8c6e1;
  border-radius: 18px;
  color: #332841;
  padding: 24px;
}

.demo-panel h3 {
  margin: 0 0 8px;
}

.demo-panel p,
.demo-panel label {
  color: #675676;
  font-size: 13px;
}

.demo-panel label {
  display: block;
  font-weight: 600;
  margin-top: 16px;
}

.demo-panel textarea {
  background: #fffdfb;
}

#agent-out {
  color: #332841;
}
/* Sage editorial palette */
:root {
  --bg: #f8f7f0;
  --ink: #243d35;
  --muted: #64766f;
  --accent: #476f60;
  --lav: #dce9df;
  --lime: #f2bfaa;
  --ok: #34785d;
}

body {
  background: #f8f7f0;
  color: #243d35;
}

/* Navigation */
.site-nav,
.workspace-nav {
  background: #e7eee5;
  border-color: #9eb5a3;
}

.brand,
.workspace-home {
  color: #243d35;
}

.brand span,
.workspace-label {
  color: #668d78;
}

.nav-links a {
  color: #526b5c;
}

.nav-cta,
button,
.try-btn {
  background: #315b49;
  color: #fff;
}

.nav-cta:hover {
  background: #476f60;
}

/* Main cards and the hero preview */
.card {
  background: #fffdf8;
  border-color: #b6c9b8;
}

.art {
  background: #e2ece1;
  border-color: #a8bfae;
}

.note,
.note + .note {
  background: #f9fbf6;
  border-color: #b9cdbb;
  color: #314a3d;
}

/* Dark feature cards */
.plan-card,
.agent-card,
.workspace-page .audience-card {
  background: #294a3b;
  border-color: #426d55;
  color: #f7faf4;
}

.workspace-page .audience-card h4,
.agent-card h2,
.plan-card strong {
  color: #fff;
}

.workspace-page .audience-card > p {
  color: #edf4ec;
}

.workspace-page .audience-card > p[style] {
  color: #d4e8d6 !important;
}

/* Light panels and form fields */
.plan-card input,
.demo-panel,
.workspace-page .audience-card .msg-box {
  background: #f4f7ef;
  border-color: #c1d4c2;
  color: #243d35;
}

.plan-card input::placeholder {
  color: #687d70;
}

/* Peach action and secondary accents */
.plan-card .btn-main,
.agent-link {
  background: #f2bfaa;
  color: #243d35;
}

.btn-ghost,
.btn-sm,
.opt,
.plan-card .btn-ghost,
.workspace-page .audience-card .btn-sm {
  background: #dce9df;
  color: #294a3b;
}

/* Secondary colours */
.band {
  background: #294a3b;
}

.band span {
  background: #e8e0b7;
  color: #294a3b;
}

.workspace-page .fbox {
  background: #dce9ef;
  border-color: #afc8d1;
}
/* Sage headline and card gradients */
.hero h1 strong {
  color: #759b7e;
}

.brand span {
  color: #759b7e;
}

/* Light cards */
.card {
  background: linear-gradient(135deg, #fffdf8 0%, #edf4e9 100%);
}

/* Dark feature cards */
.plan-card,
.agent-card,
.workspace-page .audience-card {
  background: linear-gradient(135deg, #234438 0%, #416c52 100%);
  color: #f7faf4;
}

/* Light message bubbles on the dark audience card */
.workspace-page .audience-card .msg-box,
.demo-panel {
  background: linear-gradient(135deg, #fbfcf7 0%, #e5f0e2 100%);
}
/* More visible gradients and gentle movement */
.plan-card,
.agent-card,
.workspace-page .audience-card {
  background: linear-gradient(
    125deg,
    #203e32 0%,
    #3d7053 55%,
    #6f9980 100%
  );
  background-size: 150% 150%;
  background-position: left center;
  transition: background-position 0.45s ease, box-shadow 0.3s ease;
}

.plan-card:hover,
.agent-card:hover,
.workspace-page .audience-card:hover {
  background-position: right center;
  box-shadow: 0 18px 38px rgba(36, 61, 53, 0.18);
}

.site-nav a,
.workspace-nav a,
button,
.agent-link {
  transition: transform 0.2s ease, filter 0.2s ease;
}

button:hover:not(:disabled),
.agent-link:hover,
.nav-cta:hover {
  transform: translateY(-2px);
  filter: brightness(1.05);
}

/* Keep navigation changes subtle for people who prefer less motion */
@media (prefers-reduced-motion: reduce) {
  .plan-card,
  .agent-card,
  .workspace-page .audience-card,
  button,
  .agent-link {
    transition: none;
  }

  button:hover,
  .agent-link:hover {
    transform: none;
  }
}
/* Replace remaining purple accents with sage and forest */
.site-nav,
.workspace-nav,
.card,
.workspace-page > .card,
.art,
.note,
.note + .note,
.subcard,
.msg-box,
input,
textarea,
select {
  border-color: #9eb5a3;
}

.nav-links a,
.workspace-home,
.workspace-label,
#audience-position {
  color: #476f60;
}

.nav-links a:hover {
  color: #294a3b;
}

button,
.try-btn,
.nav-cta {
  background-color: #315b49;
  color: #ffffff;
}

.btn-ghost,
.btn-sm,
.opt,
.plan-card .btn-ghost,
.workspace-page .audience-card .btn-sm {
  background-color: #dce9df;
  color: #294a3b;
}

.plan-card .btn-main,
.agent-link {
  background-color: #f2bfaa;
  color: #243d35;
}

#audience-controls button {
  background-color: #dce9df;
  border-color: #9eb5a3;
  color: #294a3b;
}

:focus-visible {
  outline-color: #628b70;
}
/* Green outlines for workspace cards */
.workspace-page > .card {
  border-color: #9eb5a3;
}

.workspace-page > .card:hover {
  border-color: #476f60;
}
/* Mobile layout fixes */
@media (max-width: 600px) {
  input,
  textarea,
  select {
    max-width: 100%;
    min-width: 0;
    box-sizing: border-box;
    font-size: 16px;
  }

  textarea {
    width: 100%;
    resize: vertical;
  }

  .card,
  .subcard,
  .msg-box {
    min-width: 0;
    overflow-wrap: anywhere;
  }

  button,
  .try-btn {
    max-width: 100%;
    white-space: normal;
    overflow-wrap: anywhere;
  }

  .row,
  .funnel {
    flex-wrap: wrap;
  }

  table {
    display: block;
    max-width: 100%;
    overflow-x: auto;
  }
}
</style>"""


def e(value) -> str:
    return html.escape(str(value))


app = FastAPI(title="Find-First — Get Your First 10 Real Users")


@app.get("/", response_class=HTMLResponse)
async def home() -> str:
    m = await get_global_metrics()
    asi_url = os.getenv("ASI_ONE_AGENT_URL", "https://asi1.ai/ai/find-first")
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Find-First — Get Your First 10 Real Users</title>
  {STYLE}
</head>
<body>
  <nav class="site-nav" aria-label="Main navigation">
    <a class="brand" href="/">find<span>first.</span></a>
    <div class="nav-links">
      <a href="#how-it-works">How it works</a>
      <a href="#create-plan">Get started</a>
    </div>
    <a class="nav-cta" href="{asi_url}" target="_blank"
       rel="noopener noreferrer">Open agent ↗</a>
  </nav>

  <div class="hero">
    <div>
      <h1>Find your first <strong>10 users</strong></h1>
      <p>Paste your app link. Get a plan, a tester link and a ranked list of what to fix.</p>
      <a href="#create-plan"><button type="button">Get started</button></a>
    </div>
    <div class="art" aria-hidden="true">
      <div class="note">Tester: “Where do I click first?”</div>
      <div class="note">Fix first: unclear first screen</div>
    </div>
  </div>
  <div class="band" id="how-it-works"><h2>How it works</h2><span>Plan</span><span>Reach out</span><span>Collect feedback</span><span>Fix and repeat</span></div>

  <div class="card plan-card" id="create-plan">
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

      <div class="card agent-card">
    <p class="agent-eyebrow">YOUR AI GROWTH COMPANION</p>
    <h2>Meet Find-First on ASI:One</h2>
    <p>Get an outreach plan, collect feedback and decide what to improve next.</p>

    <a class="agent-link" href="{asi_url}" target="_blank"
       rel="noopener noreferrer">
      Chat with Find-First in ASI:One ↗
    </a>

    <div class="demo-panel">
      <h3>See the feedback ranker in action</h3>
      <p>Try it with sample feedback, one comment per line.</p>

      <label for="demo-feedback">Sample feedback</label>
      <textarea id="demo-feedback" rows="4">First screen took 10 seconds to understand
Not sure what button to click first
Loaded a bit slow on mobile data</textarea>

      <button type="button" class="btn-ghost" onclick="testAgent()">
        Show me what to fix →
      </button>

      <p>Demo feedback is sent for analysis and isn’t saved to your project.</p>
      <div id="agent-out" style="display:none;margin-top:16px;"></div>
    </div>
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
      btn.disabled = true; btn.textContent = "Generating plan...";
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
      out.textContent = 'Analysing sample feedback...';

      try {{
        const r = await fetch('/api/agent', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{
            task: 'rank',
            app_link: window.location.origin,
            description: 'Find-First user feedback ranker',
            feedback_lines: document.getElementById('demo-feedback').value
              .split(String.fromCharCode(10))
              .map(line => line.trim())
              .filter(line => line.length > 0)
          }})
        }});

        if (!r.ok) throw new Error('Request failed');
        const data = await r.json();
        const fixes = data.output?.fixes;

        if (!Array.isArray(fixes) || fixes.length === 0) {{
          out.textContent = 'No sample results were returned. Please try again.';
          return;
        }}

        out.textContent = '';
        const heading = document.createElement('strong');
        heading.textContent = 'Sample feedback results';
        out.appendChild(heading);

        fixes.forEach((fix) => {{
          const item = document.createElement('div');
          item.style.marginTop = '16px';

          const title = document.createElement('strong');
          title.textContent = (fix.rank_bucket || 'Suggestion') + ': ' + (fix.issue || 'Feedback');

          const quote = document.createElement('p');
          const quotes = Array.isArray(fix.quotes) ? fix.quotes : [];
          quote.textContent = 'Tester said: ' + (quotes.join('; ') || 'No quote available');

          const suggestion = document.createElement('p');
          suggestion.textContent = 'AI suggests: ' + (fix.ai_suggestion || 'No suggestion available');

          item.append(title, quote, suggestion);
          out.appendChild(item);
        }});
      }} catch (error) {{
        out.textContent = 'Could not load the sample results. Please try again.';
      }}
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

    groups = plan.get("groups", [])
    groups_html = ""

    for index, g in enumerate(groups):
        eng = e(g.get("english_message", "").replace("{tester_link}", tester_url))
        hin = e(g.get("hinglish_message", "").replace("{tester_link}", tester_url))

        groups_html += f"""
        <div class="subcard audience-card">
          <p style="font-size:12px;color:var(--accent);font-weight:700;">
            AUDIENCE {index + 1} OF {len(groups)}
          </p>
          <h4 style="margin:0 0 10px;">{e(g.get('group_name', ''))}</h4>
          <p><strong>Why they care:</strong> {e(g.get('why_they_care', ''))}</p>
          <p style="color:var(--accent);">
            <strong>Where to find them:</strong> {e(g.get('where_to_find', ''))}
          </p>
          <div class="msg-box">
            <strong>English:</strong> <span class="mtxt">{eng}</span>
            <button type="button" class="btn-sm" onclick="copyTxt(this)">Copy</button>
          </div>
          <div class="msg-box">
            <strong>Hinglish:</strong> <span class="mtxt">{hin}</span>
            <button type="button" class="btn-sm" onclick="copyTxt(this)">Copy</button>
          </div>
        </div>"""

    if groups:
        groups_html += """
        <div id="audience-controls" style="display:none; margin-top:16px;">
          <button type="button" class="btn-ghost" id="audience-prev" aria-label="Previous audience">←</button>
          <span id="audience-position" aria-live="polite"></span>
          <button type="button" class="btn-ghost" id="audience-next" aria-label="Next audience">→</button>
        </div>
        <script>
          (function () {
            const cards = Array.from(document.querySelectorAll('.audience-card'));
            const controls = document.getElementById('audience-controls');
            const prev = document.getElementById('audience-prev');
            const next = document.getElementById('audience-next');
            const position = document.getElementById('audience-position');
            let current = 0;

            function showAudience() {
              cards.forEach((card, i) => { card.hidden = i !== current; });
              prev.disabled = current === 0;
              next.disabled = current === cards.length - 1;
              position.textContent = (current + 1) + ' / ' + cards.length;
            }

            prev.addEventListener('click', () => {
              if (current > 0) { current--; showAudience(); }
            });
            next.addEventListener('click', () => {
              if (current < cards.length - 1) { current++; showAudience(); }
            });

            controls.style.display = cards.length > 1 ? 'block' : 'none';
            showAudience();
          })();
        </script>
        """

    fixes_html = ""
    for rank, fx in enumerate(proj["fixes"], start=1):
        quotes_li = "".join(f"<li>“{e(q)}”</li>" for q in fx.get("quotes", []))
        done_style = "opacity:0.5;text-decoration:line-through;" if fx["status"] == "done" else ""
        chk = "checked" if fx["status"] == "done" else ""
        fixes_html += f"""
        <div class="subcard" style="{done_style}">
          <div style="display:flex;justify-content:space-between;align-items:center;">
           <span><strong>#{rank}</strong> · <span class="tag">{e(fx['rank_bucket'])}</span> <strong>{e(fx['issue'])}</strong> — {e(fx['quote_count'])} comment(s)</span>
            <label style="font-size:13px;cursor:pointer;"><input type="checkbox" {chk} onchange="toggleFix({fx['id']})" /> Done</label>
          </div>
          <p style="margin:8px 0 2px;font-size:12px;color:var(--muted);">WHAT USERS ACTUALLY SAID:</p>
          <ul style="margin:2px 0 8px;padding-left:18px;font-size:13px;">{quotes_li}</ul>
          <p style="margin:0;font-size:13px;color:var(--ok);"><strong>AI Suggested Fix:</strong> {e(fx['ai_suggestion'])}</p>
        </div>"""
    if not fixes_html:
          fixes_html = (
            "<p style='color:var(--muted);font-size:14px;'>"
            "No feedback yet—share your tester link or paste feedback below."
            "</p>"
            "<div class='subcard' style='background:#294a3b;border:1px solid #426d55;"
            "border-radius:18px;color:#f7faf4;padding:24px;'>"
            "<p style='color:#c9e3ce;font-size:12px;font-weight:700;letter-spacing:.08em;"
            "margin:0 0 12px;'>SAMPLE ONLY · NOT REAL FEEDBACK</p>"
            "<span class='tag'>Fix first</span> "
            "<strong style='color:#fff;'>Unclear first screen</strong> (1)"
            "<div style='background:#f3f7ef;color:#243d35;border-radius:14px;"
            "padding:16px;margin-top:16px;'>"
            "<p style='font-size:12px;font-weight:700;margin:0 0 8px;'>"
            "EXAMPLE TESTER COMMENT</p>"
            "<p style='margin:0;'>“Where do I click first?”</p>"
            "</div>"
            "<p style='color:#e1f0e3;margin:16px 0 0;'>"
            "<strong>Example AI suggestion:</strong> Make one button obvious on the first screen."
            "</p>"
            "</div>"
        )
        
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
<body class="workspace-page">
  <nav class="workspace-nav" aria-label="Workspace navigation">
    <a class="brand" href="/">find<span>first.</span></a>
    <span class="workspace-label">YOUR PRIVATE WORKSPACE</span>
    <a class="workspace-home" href="/">← Home</a>
  </nav>
  <div class="card">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <h2 style="margin:0;">{e(proj['name'])}</h2>
    </div>
    <p style="color:var(--muted);margin:4px 0 12px;">{e(proj['description'])}</p>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
     <button type="button" data-copy="{e(tester_url)}" onclick="copyLink(this)">Copy Public Tester Link</button>
      <a href="{tester_url}" target="_blank"><button type="button" class="btn-sm" style="padding:9px 13px;">Open Tester Page ↗</button></a>
      <button type="button" class="btn-sm" style="padding:9px 13px;" data-copy="{e(priv_url)}" onclick="copyLink(this)">Copy Private Workspace Link</button>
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
      async function copyLink(button) {{
      const originalText = button.textContent;

      try {{
        await navigator.clipboard.writeText(button.dataset.copy);
        button.textContent = "Copied ✓";
      }} catch (error) {{
        button.textContent = "Could not copy";
      }}

      setTimeout(() => {{
        button.textContent = originalText;
      }}, 1500);
    }}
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
      box.innerHTML = 'Analyzing funnel...';
      const r = await fetch('/api/projects/{private_token}/coach', {{ method: 'POST' }});
      const d = await r.json();
      const msg = (d.updated_message || '').replace('{{tester_link}}', '{tester_url}');
      const x = s => String(s).replace(/[&<>]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;'}})[c]);
      box.innerHTML = `<strong>Weakest step:</strong> ${{x(d.weakest_step)}}<br/><strong>Fix these 2 things:</strong> ${{x(d.two_fixes.join(' · '))}}<br/><strong>Updated message:</strong> ${{x(msg)}} <div style="font-size:11px;color:var(--accent);margin-top:4px;">Model: ${{x(d.model)}} · ${{d.latency_ms}}ms</div>`;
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


@app.api_route("/health", methods=["GET", "HEAD"])
async def health() -> JSONResponse:
    return JSONResponse({"ok": True, **(await get_global_metrics())})