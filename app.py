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

..workspace-page > .card:first-of-type {
  background: linear-gradient(135deg, #fffdf8 0%, #e7eee5 100%);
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

/* ===== motion + mascot (additive) ===== */
.art { background:#244237; border-color:#1f3329; }
.m-spark { transform-box:fill-box; transform-origin:center; animation:fxtw 2.4s ease-in-out infinite; } .m-spark.s2 { animation-delay:-.8s; } .m-spark.s3 { animation-delay:-1.6s; }
.m-lens { transform-box:fill-box; transform-origin:30% 40%; animation:fxlens 4s ease-in-out infinite; }
#mascot:hover .m-lens { animation-duration:1s; }
@keyframes fxtw { 0%,100%{transform:scale(.6) rotate(0);opacity:.5} 50%{transform:scale(1.15) rotate(20deg);opacity:1} }
@keyframes fxlens { 0%,100%{transform:rotate(0)} 50%{transform:rotate(-6deg) translateY(-2px)} }
.fx-dot { background:#f0b8a4; } .fx-dot:nth-child(3n) { background:#f4ead9; } .fx-dot:nth-child(3n+1) { background:#a5d1b9; border:0; }

.art { position:relative; overflow:hidden; min-height:300px; display:flex; flex-direction:column; justify-content:flex-end; gap:10px; }
.art::before,.art::after { content:""; position:absolute; border:2px solid var(--ink); border-radius:50%; opacity:.18; animation:fxfloat 7s ease-in-out infinite; }
.art::before { width:90px; height:90px; top:-24px; right:-18px; }
.art::after { width:46px; height:46px; left:18px; top:64px; animation-delay:-3s; border-radius:12px; }
#mascot { position:relative; width:190px; margin:0 auto -4px; cursor:pointer; touch-action:manipulation; animation:fxbob 3.4s ease-in-out infinite; transform-origin:50% 100%; }
#mascot svg { width:100%; height:auto; overflow:visible; display:block; }
#mascot.hop { animation:fxhop .6s ease-out; }
.m-bubble { position:absolute; top:0; left:0; max-width:62%; background:#fff; border:1.5px solid var(--ink); border-radius:14px 14px 14px 4px; box-shadow:3px 4px 0 var(--ink); padding:8px 12px; font-size:13px; font-weight:400; z-index:2; transition:opacity .25s, transform .25s; }
.m-bubble.swap { opacity:0; transform:translateY(6px); }
.m-eye-white { fill:#fff; stroke:var(--ink); stroke-width:3; }
.m-blink { transform-box:fill-box; transform-origin:center; animation:fxblink 4.2s infinite; }
.m-arm { transform-box:fill-box; transform-origin:0% 100%; }
#mascot:hover .m-arm,#mascot.hop .m-arm { animation:fxwave .5s ease-in-out 3; }
.m-ant { transform-box:fill-box; transform-origin:50% 100%; animation:fxsway 2.6s ease-in-out infinite; }
.fx-dot { position:absolute; width:9px; height:9px; border-radius:50%; background:var(--accent); pointer-events:none; left:50%; bottom:90px; animation:fxpop .8s ease-out forwards; }
.fx-dot:nth-child(3n) { background:var(--ink); } .fx-dot:nth-child(3n+1) { background:#fff; border:1.5px solid var(--ink); }
.hero h1 strong { background:linear-gradient(var(--lime),var(--lime)) 0 88%/0% 38% no-repeat; animation:fxmark 1s .5s ease-out forwards; }
.note { animation:fxfloat 6s ease-in-out infinite; } .note + .note { animation-delay:-2.5s; }
.band span { animation:fxpulse 3.2s ease-in-out infinite; } .band span:nth-of-type(2){animation-delay:.3s} .band span:nth-of-type(3){animation-delay:.6s} .band span:nth-of-type(4){animation-delay:.9s}
.card.reveal,.band.reveal,.hero > div.reveal { opacity:0; transform:translateY(26px); transition:opacity .6s, transform .6s cubic-bezier(.2,.8,.2,1); }
.reveal.in,.card.reveal.in,.band.reveal.in,.hero > div.reveal.in { opacity:1; transform:none; }
.card.plan-card:hover,.card.agent-card:hover { transform:translateY(-3px) rotate(-.3deg); transition:transform .2s; }
.hero button.btn-main,.hero > div:first-child button { animation:fxnudge 3.5s 2s ease-in-out infinite; }
@keyframes fxfloat { 0%,100%{transform:translateY(0) rotate(0)} 50%{transform:translateY(-9px) rotate(1.5deg)} }
@keyframes fxbob { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }
@keyframes fxhop { 0%{transform:translateY(0) scale(1,1)} 25%{transform:translateY(0) scale(1.1,.88)} 55%{transform:translateY(-34px) scale(.94,1.08)} 100%{transform:translateY(0) scale(1,1)} }
@keyframes fxblink { 0%,92%,100%{transform:scaleY(1)} 95%{transform:scaleY(.08)} }
@keyframes fxwave { 0%,100%{transform:rotate(0)} 50%{transform:rotate(-28deg)} }
@keyframes fxsway { 0%,100%{transform:rotate(-7deg)} 50%{transform:rotate(7deg)} }
@keyframes fxmark { to { background-size:100% 38%; } }
@keyframes fxpulse { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-4px)} }
@keyframes fxnudge { 0%,90%,100%{transform:none} 93%{transform:rotate(-3deg) scale(1.04)} 96%{transform:rotate(3deg) scale(1.04)} }
@keyframes fxpop { from{transform:translate(0,0) scale(1);opacity:1} to{transform:translate(var(--dx),var(--dy)) scale(.4);opacity:0} }
@media (prefers-reduced-motion: reduce) { *,*::before,*::after { animation:none !important; transition:none !important; } .reveal { opacity:1 !important; transform:none !important; } .hero h1 strong { background-size:100% 38%; } }

/* ===== Fi cursor ===== */
@media (pointer:fine) {
  body.fi-cursor, body.fi-cursor a, body.fi-cursor button, body.fi-cursor label, body.fi-cursor select, body.fi-cursor summary, body.fi-cursor [onclick] { cursor:none; }
  body.fi-cursor input, body.fi-cursor textarea { cursor:text; }
}
#fi-cur { position:fixed; left:0; top:0; width:46px; height:46px; margin:10px 0 0 10px; pointer-events:none; z-index:99999; opacity:0; transition:opacity .2s; will-change:transform; }
#fi-cur.on { opacity:1; } #fi-cur.txt { opacity:0; }
#fi-cur svg { width:100%; height:100%; overflow:visible; transition:transform .15s; transform-origin:30% 30%; }
#fi-cur.hot svg { transform:scale(1.3) rotate(-8deg); } #fi-cur.press svg { transform:scale(.8,.72); }
#fi-dot { position:fixed; left:0; top:0; width:8px; height:8px; margin:-4px 0 0 -4px; border-radius:50%; background:#f0b8a4; border:1.5px solid #1f3329; pointer-events:none; z-index:99999; opacity:0; will-change:transform; }
#fi-dot.on { opacity:1; } #fi-dot.txt { opacity:0; }

/* ===== Fi searching loader ===== */
.fi-load { position:fixed; inset:0; z-index:99990; display:none; align-items:center; justify-content:center; background:rgba(248,247,240,.9); backdrop-filter:blur(3px); }
.fi-load.on { display:flex; }
.fi-load-box { text-align:center; background:#fff; border:1.5px solid var(--ink); border-radius:20px; box-shadow:4px 5px 0 var(--ink); padding:26px 34px; max-width:320px; }
.fi-load svg { width:130px; height:130px; overflow:visible; animation:fxbob 1.6s ease-in-out infinite; }
.ls-lens { transform-box:fill-box; transform-origin:50% 50%; animation:fxsearch 1.8s ease-in-out infinite; }
.fi-load p { margin:10px 0 4px; font-weight:600; min-height:1.5em; }
.fi-load small { color:var(--muted); }
@keyframes fxsearch { 0%,100%{transform:rotate(-14deg) translate(-6px,2px)} 50%{transform:rotate(14deg) translate(8px,-6px)} }

/* ===== first 10 progress ===== */
.ten-row { display:flex; gap:8px; flex-wrap:wrap; margin:6px 0 10px; }
.ten-dot { width:28px; height:28px; border-radius:50%; border:1.5px solid var(--ink); background:#fff; position:relative; }
.ten-dot.on { background:var(--accent); animation:fxdot .5s calc(var(--i) * .12s) backwards cubic-bezier(.3,1.6,.5,1); }
.ten-dot.on::after { content:"✓"; position:absolute; inset:0; display:grid; place-items:center; color:#fff; font-size:14px; font-weight:700; }
.ten-msg { font-weight:600; margin:0 0 4px; }
.ten-card.full .ten-dot.on { background:var(--ok); animation:fxdot .5s calc(var(--i) * .12s) backwards cubic-bezier(.3,1.6,.5,1), fxwiggle .6s 1.4s 2; }
@keyframes fxdot { from { transform:scale(0); } to { transform:scale(1); } }
@keyframes fxwiggle { 0%,100%{transform:rotate(0)} 25%{transform:rotate(-12deg)} 75%{transform:rotate(12deg)} }

/* ===== Fi toast ===== */
.fi-toast { position:fixed; right:18px; bottom:18px; z-index:99980; display:flex; align-items:flex-end; gap:6px; max-width:340px; pointer-events:none; opacity:0; transform:translateY(24px) scale(.9); transition:opacity .3s, transform .35s cubic-bezier(.3,1.5,.5,1); }
.fi-toast.on { opacity:1; transform:none; }
.fi-toast svg { width:78px; height:78px; flex:none; overflow:visible; animation:fxbob 1.4s ease-in-out infinite; }
.fi-toast .ft-msg { position:relative; background:#fff; border:1.5px solid var(--ink); border-radius:14px 14px 4px 14px; box-shadow:3px 4px 0 var(--ink); padding:10px 14px; font-weight:600; font-size:14px; margin-bottom:26px; }
.fi-toast .fx-dot { bottom:50px; left:40px; }

/* ===== slide-in fixes ===== */
.fix-item { animation:fxslide .5s calc(var(--n, 1) * .14s) backwards cubic-bezier(.2,.8,.2,1); }
@keyframes fxslide { from { opacity:0; transform:translateX(-26px); } to { opacity:1; transform:none; } }

/* ===== steps ===== */
.steps { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:14px; margin-top:22px; text-align:left; }
.step { background:#f4ead9; color:var(--ink); border-radius:16px; padding:16px; transition:transform .2s; }
.step:hover { transform:translateY(-4px) rotate(-.6deg); }
.step b { display:grid; place-items:center; width:34px; height:34px; border-radius:50%; background:var(--ink); color:#fff; margin-bottom:10px; }
.step h3 { margin:0 0 4px; font-size:17px; }
.step p { margin:0; font-size:14px; color:var(--muted); }
/* ===== christmas ===== */
.fi-hat { display:none; } html.xmas .fi-hat { display:inline; }
html.xmas .fi-flag, html.xmas .m-arm { display:none; }
.xmas-btn { position:fixed; left:14px; bottom:14px; z-index:99970; font:600 13px Lexend,system-ui,sans-serif; background:#fff; color:var(--ink); border:1.5px solid var(--ink); border-radius:99px; padding:7px 14px; box-shadow:2px 3px 0 var(--ink); cursor:pointer; margin:0; }
html.xmas .xmas-btn { background:#c8352f; color:#fff; }
.xmas-snow { position:fixed; inset:0; pointer-events:none; z-index:99960; overflow:hidden; }
.xmas-snow i { position:absolute; top:-12px; border-radius:50%; background:#fff; box-shadow:0 0 0 1px rgba(36,66,55,.25); animation:fxsnow linear infinite; }
.xmas-lights { position:fixed; top:0; left:0; right:0; height:18px; z-index:99965; pointer-events:none; background:radial-gradient(circle at 10px 9px,#e0443e 5px,transparent 6px) 0 0/60px 18px,radial-gradient(circle at 30px 9px,#3fae6a 5px,transparent 6px) 0 0/60px 18px,radial-gradient(circle at 50px 9px,#f2c14e 5px,transparent 6px) 0 0/60px 18px; animation:fxtwinkle 1.6s ease-in-out infinite alternate; }
@keyframes fxsnow { to { transform:translate(var(--sx,20px),108vh); } }
@keyframes fxtwinkle { from { opacity:.55; } to { opacity:1; } }
/* Compact Christmas toggle */
.xmas-btn {
  min-width: 44px;
  min-height: 44px;
  padding: 8px 11px;
}

.xmas-label {
  display: none;
  margin-left: 4px;
}

/* Reveal the label for mouse hover and keyboard focus */
@media (hover: hover) {
  .xmas-btn:hover .xmas-label {
    display: inline;
  }
}

.xmas-btn:focus-visible .xmas-label {
  display: inline;
}

/* ===== clearer landing page ===== */
.hero.hero2 { flex-direction:row; flex-wrap:wrap; align-items:center; text-align:left; gap:36px; }
.hero.hero2 > .hero-copy { flex:1.3 1 340px; max-width:none; margin:0; }
.hero.hero2 > .art { flex:.8 1 260px; }
.hero.hero2 h1 { font-size:clamp(36px,5.2vw,64px); line-height:1.06; }
.hero.hero2 p.plain { margin:0 0 24px; max-width:540px; font-size:18px; color:var(--ink); }
.hero.hero2 p.plain b { color:var(--accent); }
.kicker { display:inline-block; font-size:13px; font-weight:600; border:1.5px solid var(--ink); border-radius:99px; padding:4px 14px; background:#fff; margin-bottom:16px; }
.cta-row { display:flex; gap:18px; align-items:center; flex-wrap:wrap; margin-bottom:18px; }
.cta-row a { text-decoration:none; }
.ghost-link { font-weight:600; color:var(--ink); border-bottom:2px solid var(--ink); }
.trust { list-style:none; display:flex; gap:8px 18px; flex-wrap:wrap; padding:0; margin:0; font-size:14px; color:var(--muted); }
.trust li::before { content:"✓ "; color:var(--ok); font-weight:700; }
.gets { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; margin:40px 0 24px; }
.get { background:#fff; border:1.5px solid var(--ink); border-radius:18px; box-shadow:4px 5px 0 var(--ink); padding:20px; transition:transform .2s; }
.get:hover { transform:translateY(-4px) rotate(-.5deg); }
.get .gi { font-size:30px; margin-bottom:8px; }
.get h3 { margin:0 0 6px; } .get p { margin:0; color:var(--muted); font-size:15px; }
.ex-grid { display:flex; gap:16px; align-items:center; flex-wrap:wrap; }
.ex-col { flex:1 1 240px; } .ex-col small { font-weight:700; letter-spacing:.08em; color:var(--muted); }
.ex-box { background:#f4f1e6; border:1.5px solid var(--ink); border-radius:14px; padding:12px 14px; margin-top:8px; font-size:14px; overflow-wrap:anywhere; }
.ex-arrow { font-size:28px; font-weight:700; }
@media (max-width:640px) { .ex-arrow { transform:rotate(90deg); margin:0 auto; } }

/* ===== interactive landing ===== */
#scroll-bar { position:fixed; top:0; left:0; height:4px; width:0; background:var(--accent); z-index:99968; pointer-events:none; }
.rot { color:var(--accent); display:inline-block; transition:opacity .25s, transform .25s; } .rot.swap { opacity:0; transform:translateY(8px); }
.hero.hero2 { position:relative; }
.hero.hero2 { overflow-x: clip; }
body { overflow-x: hidden; }
.hero.hero2::before { content:""; position:absolute; inset:-30px; z-index:-1; pointer-events:none; background:radial-gradient(420px circle at var(--mx,70%) var(--my,30%), rgba(240,184,164,.45), transparent 70%); }
.pop { opacity:0; transform:translateY(20px) scale(.97); transition:opacity .5s, transform .5s cubic-bezier(.2,.8,.2,1); }
.pop.in { opacity:1; transform:none; }
.stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:12px; margin:36px 0 10px; text-align:center; }
.stats > div { background:#fff; border:1.5px solid var(--ink); border-radius:16px; padding:14px 8px; }
.stats b { display:block; font-size:34px; line-height:1.1; color:var(--accent); } .stats span { font-size:13px; color:var(--muted); }
.marquee { overflow:hidden; margin:18px 0 6px; border-block:1.5px solid var(--ink); padding:10px 0; position:relative; }
.mq-label { display:block; font-size:12px; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); margin-bottom:8px; text-align:center; }
.mq-track { display:flex; gap:12px; width:max-content; animation:fxmq 32s linear infinite; }
.mq-track span { background:var(--lime); border:1.5px solid var(--ink); border-radius:99px; padding:4px 14px; font-size:14px; white-space:nowrap; }
.marquee:hover .mq-track { animation-play-state:paused; }
@keyframes fxmq { to { transform:translateX(-50%); } }
.ex-tabs { display:flex; gap:8px; flex-wrap:wrap; margin:6px 0 14px; }
.ex-tab { background:#fff; margin:0; padding:7px 16px; font-size:13px; box-shadow:2px 3px 0 var(--ink); }
.ex-tab.on { background:var(--accent); color:#fff; }
#ex-body { transition:opacity .22s, transform .22s; } #ex-body.swap { opacity:0; transform:translateY(8px); }
.faq details { border:1.5px solid var(--ink); border-radius:14px; background:#fff; padding:0 16px; margin-top:10px; }
.faq summary { cursor:pointer; font-weight:600; padding:14px 0; list-style:none; display:flex; justify-content:space-between; gap:10px; }
.faq summary::-webkit-details-marker { display:none; }
.faq summary::after { content:"+"; font-size:22px; line-height:1; transition:transform .25s; }
.faq details[open] summary::after { transform:rotate(45deg); }
.faq details p { margin:0 0 14px; color:var(--muted); animation:fxopen .3s ease-out; }
@keyframes fxopen { from { opacity:0; transform:translateY(-6px); } to { opacity:1; transform:none; } }

/* ===== dark wiggling headline ===== */
.hero h1 strong, .hero.hero2 h1 strong { color:var(--ink) !important; }

/* ===== swipe deck ===== */
.deck { position:relative; height:200px; max-width:380px; margin:28px auto 0; outline-offset:8px; }
.deck .step { position:absolute; inset:0; margin:0; padding:26px; touch-action:pan-y; user-select:none; cursor:grab; transition:transform .35s cubic-bezier(.2,.8,.2,1), opacity .3s; will-change:transform; }
.deck .step:active { cursor:grabbing; }
.deck .step b { width:42px; height:42px; font-size:18px; } .deck .step h3 { font-size:26px; } .deck .step p { font-size:17px; }
.deck .step[data-pos="0"] { z-index:4; transform:none; }
.deck .step[data-pos="1"] { z-index:3; transform:translateY(12px) scale(.96) rotate(2deg); }
.deck .step[data-pos="2"] { z-index:2; transform:translateY(24px) scale(.92) rotate(-2deg); }
.deck .step[data-pos="3"] { z-index:1; transform:translateY(34px) scale(.88); opacity:.6; }
.deck .step.nudge { animation:fxdeck .9s ease-in-out 1; }
@keyframes fxdeck { 0%,100%{transform:none} 35%{transform:translateX(22px) rotate(3deg)} 70%{transform:translateX(-10px) rotate(-1.5deg)} }
.deck-ctl { display:flex; justify-content:center; align-items:center; gap:16px; margin-top:50px; }
.deck-ctl button { background:#f4ead9; color:var(--ink); margin:0; padding:9px 18px; }
.deck-ctl span { color:#fff; font-weight:600; min-width:92px; text-align:center; }
.st-dots { display:flex; justify-content:center; gap:8px; margin-top:14px; }
.st-dots i { width:10px; height:10px; border-radius:99px; background:rgba(255,255,255,.35); transition:width .25s, background .25s; }
.st-dots i.on { width:30px; background:#f4ead9; }
</style>"""


FX_JS = r"""
(function(){
  var rm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var m = document.getElementById('mascot'), bub = document.getElementById('m-bubble');
  if (m) {
    var pupils = m.querySelectorAll('.pupil'), mouth = document.getElementById('m-mouth');
    function look(x, y) {
      pupils.forEach(function(p) {
        var r = p.parentNode.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        var dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy) || 1, k = Math.min(7, d / 18);
        p.setAttribute('transform', 'translate(' + (dx / d * k).toFixed(1) + ' ' + (dy / d * k).toFixed(1) + ')');
      });
    }
    document.addEventListener('pointermove', function(e) { look(e.clientX, e.clientY); });
    function say(t) {
      if (!bub || bub.textContent === t) return;
      bub.classList.add('swap');
      setTimeout(function() { bub.textContent = t; bub.classList.remove('swap'); }, 230);
    }
    var tips = ['Paste your app link and I’ll plan your first 10 users.', 'Try “Fill Demo Project” if you’re just looking.', 'Ask 10 people, not 1000. One at a time.', 'Feedback in, ranked fixes out.'], i = 0;
    if (!rm) setInterval(function() { i = (i + 1) % tips.length; say(tips[i]); }, 5000);
    m.addEventListener('click', function() {
      m.classList.remove('hop'); void m.offsetWidth; m.classList.add('hop');
      setTimeout(function() { m.classList.remove('hop'); }, 700);
      if (mouth) { mouth.setAttribute('d', 'M84 148 Q100 178 116 148 Q100 158 84 148Z'); setTimeout(function() { mouth.setAttribute('d', 'M82 150 Q100 170 118 150'); }, 900); }
      var art = m.parentNode;
      for (var n = 0; n < 12 && !rm; n++) {
        var s = document.createElement('span'); s.className = 'fx-dot';
        var ang = Math.PI * (1 + Math.random()), dist = 50 + Math.random() * 90;
        s.style.setProperty('--dx', (Math.cos(ang) * dist).toFixed(0) + 'px'); s.style.setProperty('--dy', (Math.sin(ang) * dist).toFixed(0) + 'px');
        s.style.marginLeft = (Math.random() * 40 - 20).toFixed(0) + 'px';
        art.appendChild(s); setTimeout(function(el) { el.remove(); }.bind(null, s), 900);
      }
      say('Yay! Now paste your link below.');
    });
    [['link', 'Make sure the link is public.'], ['desc', 'One line: what it does, who it helps.'], ['name', 'Start with your app’s name.']].forEach(function(p) {
      var el = document.getElementById(p[0]); if (el) el.addEventListener('focus', function() { say(p[1]); });
    });
    var go = document.getElementById('go-btn'); if (go) go.addEventListener('mouseenter', function() { say('Ready? Let’s go!'); });
  }
  var els = document.querySelectorAll('.card, .band, .hero > div');
  if ('IntersectionObserver' in window && !rm) {
    var io = new IntersectionObserver(function(es) { es.forEach(function(en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }); }, { threshold: .12 });
    els.forEach(function(el) { el.classList.add('reveal'); io.observe(el); });
    setTimeout(function() { els.forEach(function(el) { el.classList.add('in'); }); }, 2500);
  }
})();

(function(){
  var box = document.createElement('div'); box.className = 'fi-load'; box.setAttribute('role', 'status'); box.setAttribute('aria-live', 'polite');
  box.innerHTML = '<div class="fi-load-box"><svg viewBox="0 0 70 70" aria-hidden="true"><line class="fi-flag" x1="26" y1="22" x2="26" y2="6" stroke="#f4ead9" stroke-width="2.5" stroke-linecap="round"/><rect class="fi-flag" x="26" y="3" width="15" height="9" rx="1.5" fill="#f0b8a4" stroke="#1f3329" stroke-width="1.5"/><ellipse cx="33" cy="42" rx="26" ry="21" fill="#a5d1b9" stroke="#f4ead9" stroke-width="2.5"/><circle cx="21" cy="40" r="6" fill="#fff" stroke="#1f3329" stroke-width="1.6"/><circle cx="22" cy="41" r="2.6" fill="#1f3329"/><g class="ls-lens"><line x1="54" y1="52" x2="64" y2="64" stroke="#1f3329" stroke-width="6" stroke-linecap="round"/><line x1="54" y1="52" x2="64" y2="64" stroke="#f0b8a4" stroke-width="3" stroke-linecap="round"/><circle cx="46" cy="42" r="14" fill="#f0b8a4" stroke="#1f3329" stroke-width="2"/><circle cx="46" cy="42" r="9" fill="#fff" stroke="#1f3329" stroke-width="1.6"/><circle cx="47" cy="42" r="4" fill="#1f3329"/></g><g class="fi-hat"><path d="M30 27 Q38 -4 58 12 Q48 12 52 27Z" fill="#c8352f" stroke="#1f3329" stroke-width="1.6" stroke-linejoin="round"/><path d="M28 28 Q41 34 54 28" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle cx="58" cy="12" r="4.5" fill="#fff" stroke="#1f3329" stroke-width="1.2"/></g></svg><p id="fi-load-msg">Fi is on the case…</p><small>This takes a few seconds.</small></div>';
  document.body.appendChild(box);
  var msg = box.querySelector('#fi-load-msg'), steps = ['Checking your link…', 'Working out who needs this…', 'Finding where they hang out…', 'Writing your messages…', 'Almost there…'], i = 0, t = null;
  window.fiSearch = {
    start: function() { i = 0; msg.textContent = steps[0]; box.classList.add('on'); clearInterval(t); t = setInterval(function() { i = Math.min(i + 1, steps.length - 1); msg.textContent = steps[i]; }, 2200); },
    stop: function() { clearInterval(t); box.classList.remove('on'); },
    done: function() { clearInterval(t); msg.textContent = 'Got it! Opening your plan…'; }
  };
})();
"""

CURSOR_JS = r"""
(function(){
  if (!window.matchMedia || !matchMedia('(pointer: fine)').matches) return;
  var rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cur = document.createElement('div'); cur.id = 'fi-cur'; cur.setAttribute('aria-hidden', 'true');
  cur.innerHTML = '<svg viewBox="0 0 70 70"><line class="fi-flag" x1="26" y1="22" x2="26" y2="6" stroke="#f4ead9" stroke-width="2.5" stroke-linecap="round"/><rect class="fi-flag" x="26" y="3" width="15" height="9" rx="1.5" fill="#f0b8a4" stroke="#1f3329" stroke-width="1.5"/><ellipse cx="33" cy="42" rx="26" ry="21" fill="#a5d1b9" stroke="#f4ead9" stroke-width="2.5"/><circle cx="21" cy="40" r="6" fill="#fff" stroke="#1f3329" stroke-width="1.6"/><circle id="fc-p1" cx="22" cy="41" r="2.6" fill="#1f3329"/><line x1="54" y1="52" x2="64" y2="64" stroke="#1f3329" stroke-width="6" stroke-linecap="round"/><line x1="54" y1="52" x2="64" y2="64" stroke="#f0b8a4" stroke-width="3" stroke-linecap="round"/><circle cx="46" cy="42" r="14" fill="#f0b8a4" stroke="#1f3329" stroke-width="2"/><circle cx="46" cy="42" r="9" fill="#fff" stroke="#1f3329" stroke-width="1.6"/><circle id="fc-p2" cx="47" cy="42" r="4" fill="#1f3329"/><g class="fi-hat"><path d="M30 27 Q38 -4 58 12 Q48 12 52 27Z" fill="#c8352f" stroke="#1f3329" stroke-width="1.6" stroke-linejoin="round"/><path d="M28 28 Q41 34 54 28" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle cx="58" cy="12" r="4.5" fill="#fff" stroke="#1f3329" stroke-width="1.2"/></g></svg>';
  var dot = document.createElement('div'); dot.id = 'fi-dot';
  document.body.appendChild(cur); document.body.appendChild(dot);
  var p1 = cur.querySelector('#fc-p1'), p2 = cur.querySelector('#fc-p2');
  var tx = -100, ty = -100, x = -100, y = -100, started = false;
  function frame() {
    var k = rm ? 1 : 0.22, dx = tx - x, dy = ty - y;
    x += dx * k; y += dy * k;
    cur.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)';
    var d = Math.hypot(dx, dy) || 1, s = Math.min(1.6, d / 40);
    p1.setAttribute('transform', 'translate(' + (dx / d * s).toFixed(1) + ' ' + (dy / d * s).toFixed(1) + ')');
    p2.setAttribute('transform', 'translate(' + (dx / d * s * 1.6).toFixed(1) + ' ' + (dy / d * s * 1.6).toFixed(1) + ')');
    requestAnimationFrame(frame);
  }
  document.addEventListener('pointermove', function(e) {
    if (e.pointerType && e.pointerType !== 'mouse') return;
    tx = e.clientX; ty = e.clientY;
    if (!started) { started = true; x = tx; y = ty; document.body.classList.add('fi-cursor'); cur.classList.add('on'); dot.classList.add('on'); requestAnimationFrame(frame); }
    dot.style.transform = 'translate(' + tx + 'px,' + ty + 'px)';
    var t = e.target;
    var txt = t.closest && t.closest('input, textarea, select');
    cur.classList.toggle('txt', !!txt); dot.classList.toggle('txt', !!txt);
    cur.classList.toggle('hot', !!(t.closest && t.closest('a, button, [onclick], summary, label')));
  });
  document.addEventListener('pointerdown', function() { cur.classList.add('press'); });
  document.addEventListener('pointerup', function() { cur.classList.remove('press'); });
  document.documentElement.addEventListener('mouseleave', function() { cur.classList.remove('on'); dot.classList.remove('on'); });
  document.documentElement.addEventListener('mouseenter', function() { if (started) { cur.classList.add('on'); dot.classList.add('on'); } });
})();

(function(){
  var c = document.querySelector('.ten-card');
  if (!c || +c.dataset.count < 10) return;
  c.classList.add('full');
  var key = 'ten-' + c.dataset.pid, seen = false;
  try { seen = sessionStorage.getItem(key); sessionStorage.setItem(key, '1'); } catch (e) {}
  if (seen || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
  setTimeout(function() {
    for (var n = 0; n < 24; n++) {
      var s = document.createElement('span'); s.className = 'fx-dot';
      var ang = Math.PI * (1 + Math.random()), d = 60 + Math.random() * 120;
      s.style.cssText = 'position:absolute;left:' + (10 + Math.random() * 80) + '%;top:60%;--dx:' + (Math.cos(ang) * d).toFixed(0) + 'px;--dy:' + (Math.sin(ang) * d).toFixed(0) + 'px';
      c.style.position = 'relative'; c.appendChild(s); setTimeout(function(el) { el.remove(); }.bind(null, s), 900);
    }
  }, 1400);
})();

(function(){
  var rm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, timer = null, toast = null;
  var SVG = '<svg viewBox="0 0 70 70" aria-hidden="true"><line class="fi-flag" x1="26" y1="22" x2="26" y2="6" stroke="#f4ead9" stroke-width="2.5" stroke-linecap="round"/><rect class="fi-flag" x="26" y="3" width="15" height="9" rx="1.5" fill="#f0b8a4" stroke="#1f3329" stroke-width="1.5"/><ellipse cx="33" cy="42" rx="26" ry="21" fill="#a5d1b9" stroke="#f4ead9" stroke-width="2.5"/><circle cx="21" cy="40" r="6" fill="#fff" stroke="#1f3329" stroke-width="1.6"/><circle cx="22" cy="41" r="2.6" fill="#1f3329"/><path d="M20 53 Q31 62 44 52" fill="none" stroke="#1f3329" stroke-width="2.2" stroke-linecap="round"/><line x1="54" y1="52" x2="64" y2="64" stroke="#1f3329" stroke-width="6" stroke-linecap="round"/><line x1="54" y1="52" x2="64" y2="64" stroke="#f0b8a4" stroke-width="3" stroke-linecap="round"/><circle cx="46" cy="42" r="14" fill="#f0b8a4" stroke="#1f3329" stroke-width="2"/><circle cx="46" cy="42" r="9" fill="#fff" stroke="#1f3329" stroke-width="1.6"/><circle cx="47" cy="42" r="4" fill="#1f3329"/><g class="fi-hat"><path d="M30 27 Q38 -4 58 12 Q48 12 52 27Z" fill="#c8352f" stroke="#1f3329" stroke-width="1.6" stroke-linejoin="round"/><path d="M28 28 Q41 34 54 28" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle cx="58" cy="12" r="4.5" fill="#fff" stroke="#1f3329" stroke-width="1.2"/></g></svg>';
  window.fiCheer = function(text) {
    if (toast) toast.remove();
    clearTimeout(timer);
    toast = document.createElement('div'); toast.className = 'fi-toast'; toast.setAttribute('role', 'status');
    toast.innerHTML = SVG + '<div class="ft-msg"></div>';
    toast.querySelector('.ft-msg').textContent = text;
    document.body.appendChild(toast);
    requestAnimationFrame(function() { toast.classList.add('on'); });
    for (var n = 0; n < 14 && !rm; n++) {
      var s = document.createElement('span'); s.className = 'fx-dot';
      var ang = Math.PI * (1 + Math.random()), d = 50 + Math.random() * 110;
      s.style.setProperty('--dx', (Math.cos(ang) * d).toFixed(0) + 'px'); s.style.setProperty('--dy', (Math.sin(ang) * d).toFixed(0) + 'px');
      toast.appendChild(s); setTimeout(function(el) { el.remove(); }.bind(null, s), 900);
    }
    var mine = toast;
    timer = setTimeout(function() { mine.classList.remove('on'); setTimeout(function() { mine.remove(); }, 400); }, 4200);
  };
  var msg = null;
  try { msg = sessionStorage.getItem('fi-cheer'); if (msg) sessionStorage.removeItem('fi-cheer'); } catch (e) {}
  if (/[?&]new=1/.test(location.search)) {
    msg = 'Your plan is ready! Share your tester link first.';
    try { history.replaceState(null, '', location.pathname); } catch (e) {}
  }
  if (msg) setTimeout(function() { window.fiCheer(msg); }, 600);
})();

(function(){
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelectorAll('.funnel .fbox strong').forEach(function(el) {
    var end = parseInt(el.textContent, 10);
    if (!(end > 0)) return;
    var t0 = null;
    function step(t) {
      if (t0 === null) t0 = t;
      var p = Math.min(1, (t - t0) / 800);
      el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(step); else el.textContent = end;
    }
    el.textContent = '0'; requestAnimationFrame(step);
  });
})();

(function(){
  var KEY = 'fi-xmas', root = document.documentElement, snow = null, lights = null;
  var rm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var pref = null; try { pref = localStorage.getItem(KEY); } catch (e) {}
  var on = pref ? pref === 'on' : new Date().getMonth() === 11;
  var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'xmas-btn';
  function apply() {
    root.classList.toggle('xmas', on);
    btn.innerHTML = on
      ? '🎄 <span class="xmas-label">Christmas mode: on</span>'
      : '🎄 <span class="xmas-label">Christmas mode: off</span>';
    btn.setAttribute('aria-label', on ? 'Christmas mode on' : 'Christmas mode off');
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    if (snow) { snow.remove(); snow = null; }
    if (lights) { lights.remove(); lights = null; }
    if (!on) return;
    lights = document.createElement('div'); lights.className = 'xmas-lights'; lights.setAttribute('aria-hidden', 'true'); document.body.appendChild(lights);
    if (rm) return;
    snow = document.createElement('div'); snow.className = 'xmas-snow'; snow.setAttribute('aria-hidden', 'true');
    for (var n = 0; n < 34; n++) {
      var f = document.createElement('i'), sz = 4 + Math.random() * 6;
      f.style.cssText = 'left:' + (Math.random() * 100).toFixed(1) + '%;width:' + sz.toFixed(1) + 'px;height:' + sz.toFixed(1) + 'px;opacity:' + (0.55 + Math.random() * 0.4).toFixed(2) + ';animation-duration:' + (7 + Math.random() * 9).toFixed(1) + 's;animation-delay:-' + (Math.random() * 14).toFixed(1) + 's;--sx:' + (Math.random() * 80 - 40).toFixed(0) + 'px';
      snow.appendChild(f);
    }
    document.body.appendChild(snow);
  }
  btn.addEventListener('click', function() {
    on = !on; try { localStorage.setItem(KEY, on ? 'on' : 'off'); } catch (e) {}
    apply();
    if (on && window.fiCheer) window.fiCheer('Merry Christmas! Fi has a new hat.');
  });
  document.body.appendChild(btn); apply();
})();
"""

LAND_JS = r"""
(function(){
  var rm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;


  var deck = document.getElementById('deck');
  if (deck) {
    var order = Array.prototype.slice.call(deck.children), total = order.length, dotsEl = document.getElementById('st-dots'), countEl = document.getElementById('deck-count'), busy = false, dragging = false, sx = 0, sy = 0, dx = 0;
    var orig = order.slice();
    orig.forEach(function() { dotsEl.appendChild(document.createElement('i')); });
    function render() {
      order.forEach(function(c, n) { c.setAttribute('data-pos', n); });
      var cur = orig.indexOf(order[0]);
      countEl.textContent = 'Step ' + (cur + 1) + ' of ' + total;
      Array.prototype.forEach.call(dotsEl.children, function(d, n) { d.classList.toggle('on', n === cur); });
    }
    function reset(c) { c.style.transition = 'none'; c.style.transform = ''; c.style.opacity = ''; void c.offsetWidth; c.style.transition = ''; }
    function next(dir) {
      if (busy) return; busy = true;
      var c = order[0], s = dir || -1;
      c.style.transform = 'translate(' + (s * 520) + 'px,-30px) rotate(' + (s * 18) + 'deg)'; c.style.opacity = '0';
      setTimeout(function() { order.push(order.shift()); reset(c); render(); busy = false; }, rm ? 0 : 300);
    }
    function prev() {
      if (busy) return; busy = true;
      var c = order.pop(); order.unshift(c);
      c.style.transition = 'none'; c.style.transform = 'translateX(-520px) rotate(-18deg)'; c.style.opacity = '0'; void c.offsetWidth;
      render(); c.style.transition = ''; c.style.transform = ''; c.style.opacity = '';
      setTimeout(function() { busy = false; }, rm ? 0 : 320);
    }
    document.getElementById('deck-next').addEventListener('click', function() { next(-1); });
    document.getElementById('deck-prev').addEventListener('click', prev);
    deck.addEventListener('keydown', function(e) { if (e.key === 'ArrowRight') { e.preventDefault(); next(-1); } if (e.key === 'ArrowLeft') { e.preventDefault(); prev(); } });
    deck.addEventListener('pointerdown', function(e) {
      if (busy || e.target.closest('button')) return;
      dragging = true; sx = e.clientX; sy = e.clientY; dx = 0;
      order[0].style.transition = 'none'; try { deck.setPointerCapture(e.pointerId); } catch (err) {}
    });
    deck.addEventListener('pointermove', function(e) {
      if (!dragging) return; dx = e.clientX - sx;
      order[0].style.transform = 'translate(' + dx + 'px,' + ((e.clientY - sy) * .25) + 'px) rotate(' + (dx / 16) + 'deg)';
    });
    function release() {
      if (!dragging) return; dragging = false;
      var c = order[0]; c.style.transition = '';
      if (Math.abs(dx) > 80) next(dx > 0 ? 1 : -1); else { c.style.transform = ''; }
    }
    deck.addEventListener('pointerup', release); deck.addEventListener('pointercancel', release);
    render();
    if (!rm && 'IntersectionObserver' in window) {
      var hint = new IntersectionObserver(function(es) { if (es[0].isIntersecting) { hint.disconnect(); setTimeout(function() { order[0].classList.add('nudge'); setTimeout(function() { order[0].classList.remove('nudge'); }, 1000); }, 500); } }, { threshold: .7 });
      hint.observe(deck);
    }
  }
  var bar = document.createElement('div'); bar.id = 'scroll-bar'; bar.setAttribute('aria-hidden', 'true'); document.body.appendChild(bar);
  function prog() { var h = document.documentElement.scrollHeight - innerHeight; bar.style.width = (h > 0 ? scrollY / h * 100 : 0) + '%'; }
  addEventListener('scroll', prog, { passive: true }); prog();
  var pops = document.querySelectorAll('.pop');
  if ('IntersectionObserver' in window && !rm) {
    var io = new IntersectionObserver(function(es) { es.forEach(function(en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } }); }, { threshold: .15 });
    pops.forEach(function(el, n) { el.style.transitionDelay = ((n % 4) * 90) + 'ms'; io.observe(el); });
    setTimeout(function() { pops.forEach(function(el) { el.classList.add('in'); }); }, 3500);
  } else pops.forEach(function(el) { el.classList.add('in'); });
  var rot = document.getElementById('rot-word');
  if (rot && !rm) {
    var words = ['an app', 'a game', 'a website', 'a project', 'a startup'], w = 0;
    setInterval(function() { rot.classList.add('swap'); setTimeout(function() { w = (w + 1) % words.length; rot.textContent = words[w]; rot.classList.remove('swap'); }, 260); }, 2600);
  }
  var hero = document.querySelector('.hero2');
  if (hero && !rm) hero.addEventListener('pointermove', function(e) { var r = hero.getBoundingClientRect(); hero.style.setProperty('--mx', (e.clientX - r.left) + 'px'); hero.style.setProperty('--my', (e.clientY - r.top) + 'px'); });
  if (!rm) {
    var so = new IntersectionObserver(function(es) { es.forEach(function(en) {
      if (!en.isIntersecting) return; so.unobserve(en.target);
      var el = en.target.querySelector('b'), end = +el.dataset.n, t0 = null;
      if (!end) return;
      el.textContent = '0';
      (function step(t) { if (t0 === null) t0 = t; var p = Math.min(1, (t - t0) / 900); el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(step); else el.textContent = end; })(performance.now());
    }); }, { threshold: .6 });
    document.querySelectorAll('.stats > div').forEach(function(el) { so.observe(el); });
  }
  if (!rm && matchMedia('(pointer: fine)').matches) {
    document.querySelectorAll('.get, .example').forEach(function(el) {
      el.addEventListener('pointermove', function(e) {
        var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        el.style.transition = 'transform .08s'; el.style.transform = 'perspective(700px) rotateX(' + (-y * 7).toFixed(1) + 'deg) rotateY(' + (x * 9).toFixed(1) + 'deg) translateY(-3px)';
      });
      el.addEventListener('pointerleave', function() { el.style.transition = 'transform .35s'; el.style.transform = ''; });
    });
    var btn = document.querySelector('.cta-row button');
    if (btn) document.addEventListener('pointermove', function(e) {
      var r = btn.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2), d = Math.hypot(dx, dy);
      btn.style.transform = d < 120 ? 'translate(' + (dx * .12).toFixed(1) + 'px,' + (dy * .2).toFixed(1) + 'px)' : '';
    });
  }
  var S = [
    ['notes-app.com', '“A notes app for students”', 'college students', 'class WhatsApp groups', '“Hey! I built a small notes app. Could you try it for 2 minutes and tell me where you got stuck?”', 'first screen is unclear (4 people)'],
    ['workout-log.app', '“A workout log for beginners”', 'people new to the gym', 'hostel and college fitness groups', '“Hi! I made a simple workout log. Would you try it for 2 minutes and tell me what felt confusing?”', 'logging a workout takes too many taps (3 people)'],
    ['trip-split.app', '“Split trip expenses with friends”', 'friend groups planning trips', 'trip-planning group chats', '“Hey! I built a tool to split trip costs. Can you try it for 2 minutes and tell me where you got stuck?”', 'not sure what to type in the first box (2 people)']
  ];
  var ids = ['ex-app', 'ex-desc', 'ex-who', 'ex-where', 'ex-msg', 'ex-fix'], body = document.getElementById('ex-body');
  document.querySelectorAll('.ex-tab').forEach(function(tab) {
    tab.addEventListener('click', function() {
      document.querySelectorAll('.ex-tab').forEach(function(t) { t.classList.remove('on'); t.setAttribute('aria-selected', 'false'); });
      tab.classList.add('on'); tab.setAttribute('aria-selected', 'true');
      var d = S[+tab.dataset.i];
      if (body) body.classList.add('swap');
      setTimeout(function() { ids.forEach(function(id, n) { var el = document.getElementById(id); if (el) el.textContent = d[n]; }); if (body) body.classList.remove('swap'); }, rm ? 0 : 220);
    });
  });
})();
"""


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

  <div class="hero hero2">
    <div class="hero-copy">
      <h1>Built <span class="rot" id="rot-word">an app</span>? <strong>Find your first real users.</strong></h1>
      <p class="plain">Paste your app link. Find who to ask, what to say and what to fix.</p>
      <div class="cta-row"><a href="#create-plan"><button type="button">Get my free plan →</button></a></div>
    </div>
    <div class="art" aria-hidden="true">
      <div class="m-bubble" id="m-bubble">Hi! I’m Fi. Click me!</div>
      <div id="mascot">
        <svg viewBox="0 0 230 230" role="img">
          <g class="m-spark"><path d="M24 60l4 11 11 4-11 4-4 11-4-11-11-4 11-4z" fill="#f0b8a4"/></g>
          <g class="m-spark s2"><path d="M204 44l3 8 8 3-8 3-3 8-3-8-8-3 8-3z" fill="#f0b8a4"/></g>
          <g class="m-spark s3"><path d="M200 156l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" fill="#f4ead9"/></g>
          <ellipse cx="78" cy="212" rx="26" ry="10" fill="#1f3329" stroke="#f4ead9" stroke-width="3"/>
          <ellipse cx="136" cy="212" rx="26" ry="10" fill="#1f3329" stroke="#f4ead9" stroke-width="3"/>
          <line class="fi-flag" x1="84" y1="76" x2="84" y2="30" stroke="#f4ead9" stroke-width="4" stroke-linecap="round"/>
          <g class="m-arm"><rect x="84" y="22" width="48" height="26" rx="3" fill="#f0b8a4" stroke="#1f3329" stroke-width="3"/><text x="108" y="42" text-anchor="middle" font-size="17" font-weight="700" fill="#1f3329" font-family="Lexend,sans-serif">1</text></g>
          <ellipse cx="108" cy="148" rx="84" ry="68" fill="#a5d1b9" stroke="#f4ead9" stroke-width="5"/>
          <ellipse cx="68" cy="104" rx="30" ry="11" fill="#fff" opacity=".28" transform="rotate(-18 68 104)"/>
          <g class="m-blink"><circle class="m-eye-white" cx="68" cy="136" r="19"/><circle class="pupil" cx="70" cy="138" r="8" fill="#1f3329"/></g>
          <path id="m-mouth" d="M70 168 Q98 184 128 164" fill="none" stroke="#1f3329" stroke-width="4" stroke-linecap="round"/>
          <g class="m-lens">
            <line x1="172" y1="158" x2="206" y2="196" stroke="#1f3329" stroke-width="16" stroke-linecap="round"/>
            <line x1="172" y1="158" x2="206" y2="196" stroke="#f0b8a4" stroke-width="9" stroke-linecap="round"/>
            <circle cx="150" cy="130" r="42" fill="#f0b8a4" stroke="#1f3329" stroke-width="4"/>
            <circle cx="150" cy="130" r="31" fill="#f4ead9" stroke="#1f3329" stroke-width="3"/>
            <g class="m-blink"><circle class="m-eye-white" cx="150" cy="130" r="25"/><circle class="pupil" cx="153" cy="130" r="12" fill="#1f3329"/><circle cx="148" cy="124" r="3.5" fill="#fff"/></g>
          </g>
        <g class="fi-hat"><path d="M78 92 Q92 24 150 56 Q124 54 134 94Z" fill="#c8352f" stroke="#1f3329" stroke-width="3.5" stroke-linejoin="round"/><path d="M72 95 Q108 110 142 93" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round"/><circle cx="152" cy="56" r="11" fill="#fff" stroke="#1f3329" stroke-width="3"/></g></svg>
      </div>
      <div class="note">Tester: “Where do I click first?”</div>
      <div class="note">Fix first: unclear first screen</div>
    </div>
  </div>
  <div class="gets" id="what-you-get">
    <div class="get pop"><div class="gi" aria-hidden="true">👥</div><h3>Who to ask</h3><p>3 likely user groups</p></div>
    <div class="get pop"><div class="gi" aria-hidden="true">💬</div><h3>What to say</h3><p>Ready-to-send messages</p></div>
    <div class="get pop"><div class="gi" aria-hidden="true">🛠️</div><h3>What to fix</h3><p>Feedback, ranked</p></div>
  </div>

  <div class="band" id="how-it-works">
    <h2>How it works</h2>
    <div class="deck" id="deck" tabindex="0" aria-label="How it works. Swipe the card or use the buttons to see each step.">
      <div class="step"><b>1</b><h3>Plan</h3><p>Paste your link</p></div>
      <div class="step"><b>2</b><h3>Reach out</h3><p>Copy your messages</p></div>
      <div class="step"><b>3</b><h3>Collect feedback</h3><p>Share your tester link</p></div>
      <div class="step"><b>4</b><h3>Fix and grow</h3><p>See what to fix</p></div>
    </div>
    <div class="deck-ctl">
      <button type="button" id="deck-prev" aria-label="Previous step">←</button>
      <span id="deck-count" aria-live="polite" style="color:#1d3b30;">Step 1 of 4</span>
      <button type="button" id="deck-next" aria-label="Next step">→</button>
    </div>
    <div class="st-dots" id="st-dots" aria-hidden="true"></div>
  </div>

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
      if (window.fiSearch) fiSearch.start();
      let r;
      try {{ r = await fetch('/api/projects', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{
          name: document.getElementById('name').value.trim(),
          link,
          description,
          target_users: document.getElementById('target').value.trim()
        }})
      }}); }} catch (err) {{ r = {{ ok: false }}; }}
      let d = {{}};
      try {{ d = await r.json(); }} catch (err) {{ d = {{}}; }}
      if (!r.ok || !d.private_token) {{
        if (window.fiSearch) fiSearch.stop();
        btn.disabled = false; btn.textContent = "Try again →";
        alert("Something went wrong. Please check your link and try again.");
        return;
      }}
      if (window.fiSearch) fiSearch.done();
      window.location.href = `/p/${{d.private_token}}?new=1`;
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
<script>{FX_JS}{LAND_JS}{CURSOR_JS}</script>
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
    fb_count = len(proj["feedback"])
    shown = min(fb_count, 10)
    dots_html = "".join(
        f'<span class="ten-dot{" on" if n < shown else ""}" style="--i:{n}"></span>' for n in range(10)
    )
    if fb_count == 0:
        ten_msg = "No responses yet. Share your tester link to light the first dot."
    elif fb_count < 10:
        ten_msg = f"{fb_count} of 10 responses. {10 - fb_count} to go."
    else:
        ten_msg = "10 of 10! You have your first 10 responses. Now fix the top issue."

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
        <div class="subcard fix-item" style="--n:{rank};{done_style}">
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
        
    status_labels = {"sent": "Messaged", "replied": "Replied", "tried": "Tried the app", "gave_feedback": "Gave feedback"}
    outreach_rows_html = ""
    for o in proj["outreach"]:
        opts = "".join(
            f"<option value='{st}' {'selected' if o['status']==st else ''}>{status_labels[st]}</option>"
            for st in ("sent", "replied", "tried", "gave_feedback")
        )
        outreach_rows_html += f"""
        <tr>
          <td>{e(o['who'])}</td>
          <td>{e(o['channel'])}</td>
          <td><select onchange="updOutreach({o['id']}, this.value)">{opts}</select></td>
        </tr>"""

    if not outreach_rows_html:
        outreach_rows_html = "<tr><td colspan='3' style='color:var(--muted);'>Nothing logged yet. Add the first person or group you messaged above.</td></tr>"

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

  <div class="card ten-card" data-count="{fb_count}" data-pid="{e(proj['id'])}">
    <h3 style="margin-top:0;">Your first 10</h3>
    <div class="ten-row" role="img" aria-label="{fb_count} of 10 feedback responses">{dots_html}</div>
    <p class="ten-msg" aria-live="polite">{ten_msg}</p>
    <p style="font-size:12px;color:var(--muted);margin:0;">Counts tester-page and pasted responses.</p>
  </div>

  <div class="card">
    <h3 style="margin-top:0;">1. Ranked Fix List ({len(proj['feedback'])} tester responses)</h3>
    {fixes_html}
    <div style="margin-top:12px;">
      <textarea id="paste-fb" rows="3" style="width:100%;box-sizing:border-box;" placeholder="Paste messy WhatsApp feedback (one comment per line)..."></textarea>
      <button style="margin-top:6px;" onclick="pasteFb(this)">Add & Re-Rank Fixes</button>
    </div>
  </div>

  <div class="card">
    <h3 style="margin-top:0;">2. Outreach Plan & Copy-Paste Messages</h3>
    <p style="font-size:13px;">Live link check: {link_check}</p>
    <p style="color:var(--ok);font-weight:600;margin-top:0;">Goal: {e(plan.get('goal',''))}</p>
    {groups_html}
  </div>

  <div class="card">
    <h3 style="margin-top:0;">3. Track your outreach</h3>
    <p style="color:var(--muted);font-size:14px;margin:0 0 14px;">Add each person or group you message. Update their status as they reply and try your app. Then see where you are losing people.</p>
    <div class="funnel">
      <div class="fbox"><strong>{f['sent']}</strong><div style="font-size:12px;color:var(--muted);">Messaged</div></div>
      <div class="fbox"><strong>{f['replied']}</strong><div style="font-size:12px;color:var(--muted);">Replied</div></div>
      <div class="fbox"><strong>{f['tried']}</strong><div style="font-size:12px;color:var(--muted);">Tried it</div></div>
      <div class="fbox"><strong>{f['gave_feedback']}</strong><div style="font-size:12px;color:var(--muted);">Gave feedback</div></div>
    </div>
    <p style="color:var(--muted);font-size:12px;margin:-4px 0 14px;">Counts add up: someone who tried your app also counts as messaged and replied.</p>
    <div style="display:flex;gap:6px;flex-wrap:wrap;">
      <input id="owho" placeholder="Who? e.g. CS club Discord" />
      <input id="ochan" placeholder="Where? e.g. WhatsApp" />
      <select id="ostat"><option value="sent">Messaged</option><option value="replied">Replied</option><option value="tried">Tried the app</option><option value="gave_feedback">Gave feedback</option></select>
      <button onclick="addOut()">Add to list</button>
      <button class="btn-sm" style="padding:9px 13px;" onclick="runCoach()">Where am I losing people?</button>
    </div>
    <div id="coach-box" class="subcard" style="display:none;"></div>
    <table><tr><th>Who</th><th>Via</th><th>Status</th></tr>{outreach_rows_html}</table>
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
    async function pasteFb(btn) {{
      const raw = document.getElementById('paste-fb').value.trim();
      if (!raw || btn.disabled) return;

      btn.disabled = true;
      btn.textContent = 'Adding feedback…';

      try {{
        const response = await fetch('/api/projects/{private_token}/paste-feedback', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify({{ raw }})
        }});

        if (!response.ok) throw new Error('Request failed');
        location.reload();
      }} catch (error) {{
        btn.textContent = 'Check before retrying';
        alert('Something went wrong. Your feedback may have been saved. Refresh and check the list before trying again.');
      }}
    }}
    async function toggleFix(id) {{
      const wasChecked = !!(document.activeElement && document.activeElement.checked);
      await fetch(`/api/projects/{private_token}/fixes/${{id}}/toggle`, {{ method: 'POST' }});
      try {{ if (wasChecked) sessionStorage.setItem('fi-cheer', 'Fix shipped! Nice work.'); }} catch (err) {{}}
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
      if ({f['sent']} === 0) {{ box.textContent = 'Add a few people you messaged first, then I can show where you are losing them.'; return; }}
      box.innerHTML = 'Looking at your numbers...';
      const r = await fetch('/api/projects/{private_token}/coach', {{ method: 'POST' }});
      const d = await r.json();
      const msg = (d.updated_message || '').replace('{{tester_link}}', '{tester_url}');
      const x = s => String(s).replace(/[&<>]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;'}})[c]);
      box.innerHTML = `<strong>Weakest step:</strong> ${{x(d.weakest_step)}}<br/><strong>Fix these 2 things:</strong> ${{x(d.two_fixes.join(' · '))}}<br/><strong>Updated message:</strong> ${{x(msg)}} <div style="font-size:11px;color:var(--accent);margin-top:4px;">Model: ${{x(d.model)}} · ${{d.latency_ms}}ms</div>`;
    }}
  </script>
<script>{CURSOR_JS}</script>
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

    <button class="submit" onclick="sendFb(this)">Submit Feedback</button>
  </div>

  <footer>Made with <strong>Find-First</strong>. <a href="/">Get your own tester link →</a></footer>

  <script>
    const st = {{ understood: "", use_again: "" }};
    function pick(btn, v) {{
      btn.parentElement.querySelectorAll('.opt').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      st[btn.parentElement.dataset.g] = v;
    }}
    async function sendFb(btn) {{
      const payload = {{
        understood: st.understood || "kind_of",
        stuck_where: document.getElementById('stuck').value.trim(),
        use_again: st.use_again || "maybe",
        one_fix: document.getElementById('fix').value.trim()
      }};

      if (!payload.one_fix && !payload.stuck_where) {{
        alert("Tell us at least one thing to fix or where you got stuck!");
        return;
      }}

      if (btn.disabled) return;
      btn.disabled = true;
      btn.textContent = "Sending feedback…";

      try {{
        const r = await fetch('/api/t/{project_id}/feedback', {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify(payload)
        }});

        if (!r.ok) throw new Error('Request failed');

        if (window.fiCheer) fiCheer("Thank you! Your feedback helps this builder.");
        document.getElementById('fcard').innerHTML = "<h3 style='color:var(--ok);margin-top:0;'>Feedback sent!</h3><p>Want your own tester link? <a href='/' style='color:var(--accent);'>Create one on Find-First →</a></p>";
      }} catch (error) {{
        btn.textContent = "Check before retrying";
        alert("Something went wrong. Your feedback may have been sent. Please check with the builder before submitting again.");
      }}
    }}
      
  </script>
<script>{CURSOR_JS}</script>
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