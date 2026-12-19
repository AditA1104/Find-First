import asyncio
import ipaddress
import json
import os
import re
import socket
import sqlite3
import time
import uuid
from urllib.parse import urljoin, urlparse
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
import httpx

DB_PATH = os.getenv("DB_PATH", "first_ten.db")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.groq.com/openai/v1/chat/completions")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")


SUPABASE_URL = os.getenv("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


if not SUPABASE_URL:  # local development only
    with _conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, private_token TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
              link TEXT NOT NULL, description TEXT NOT NULL, target_users TEXT DEFAULT '', plan_json TEXT NOT NULL,
              last_model TEXT DEFAULT '', last_latency_ms INTEGER DEFAULT 0, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS outreach (id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT NOT NULL, who TEXT NOT NULL,
              channel TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'sent', created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT NOT NULL,
              source TEXT NOT NULL DEFAULT 'tester_page', understood TEXT DEFAULT '', stuck_where TEXT DEFAULT '',
              use_again TEXT DEFAULT '', one_fix TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS fix_list (id INTEGER PRIMARY KEY AUTOINCREMENT, project_id TEXT NOT NULL,
              rank_bucket TEXT NOT NULL, issue TEXT NOT NULL, quote_count INTEGER NOT NULL DEFAULT 1,
              quotes_json TEXT NOT NULL, ai_suggestion TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open');
            """
        )


async def _db(op: str, table: str, where: Optional[Dict[str, Any]] = None, data: Any = None, order: str = "") -> List[Dict[str, Any]]:
    """select / insert / update / delete on Supabase, or SQLite when SUPABASE_URL is unset.
    Table and column names only ever come from this file."""
    where = where or {}
    if SUPABASE_URL:
        params = {k: f"eq.{v}" for k, v in where.items()}
        if order:
            params["order"] = order.replace(" ", ".").lower()
        method = {"select": "GET", "insert": "POST", "update": "PATCH", "delete": "DELETE"}[op]
        headers = {"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}", "Prefer": "return=representation"}
        async with httpx.AsyncClient(timeout=4.0) as client:
            r = await client.request(method, f"{SUPABASE_URL}/rest/v1/{table}", params=params, json=data, headers=headers)
            r.raise_for_status()
            return r.json()
    cond = " AND ".join(f"{k} = ?" for k in where) or "1=1"
    args = list(where.values())
    with _conn() as c:
        if op == "select":
            q = f"SELECT * FROM {table} WHERE {cond}" + (f" ORDER BY {order}" if order else "")
            return [dict(r) for r in c.execute(q, args).fetchall()]
        if op == "insert":
            for row in data if isinstance(data, list) else [data]:
                c.execute(f"INSERT INTO {table} ({','.join(row)}) VALUES ({','.join('?' * len(row))})", list(row.values()))
        elif op == "update":
            c.execute(f"UPDATE {table} SET {', '.join(f'{k} = ?' for k in data)} WHERE {cond}", list(data.values()) + args)
        else:
            c.execute(f"DELETE FROM {table} WHERE {cond}", args)
    return []


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _public_url(url: str) -> bool:
    p = urlparse(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return False
    try:
        infos = socket.getaddrinfo(p.hostname, None)
        return all(ipaddress.ip_address(i[4][0].split("%")[0]).is_global for i in infos)
    except (OSError, ValueError):
        return False


async def check_builder_link(url: str) -> Dict[str, Any]:
    t0 = time.perf_counter()

    async def run() -> Dict[str, Any]:
        current = url
        async with httpx.AsyncClient(timeout=3.0, follow_redirects=False) as client:
            for _ in range(4):
                if not await asyncio.to_thread(_public_url, current):
                    return {"ok": False, "summary": "Not checked: not a public web address"}
                async with client.stream("GET", current) as r:
                    if r.is_redirect:
                        current = urljoin(current, r.headers.get("location", ""))
                        continue
                    body = b""
                    async for chunk in r.aiter_bytes():
                        body += chunk
                        if len(body) > 100_000:
                            break
                    m = re.search(rb"<title[^>]*>(.*?)</title>", body, re.I | re.S)
                    title = " ".join(m.group(1).decode("utf-8", "ignore").split())[:100] if m else ""
                    ms = int((time.perf_counter() - t0) * 1000)
                    ok = r.status_code < 400
                    label = "Reachable" if ok else "Problem"
                    return {"ok": ok, "summary": f"{label}: HTTP {r.status_code} in {ms} ms, page title: {title or 'none found'}"}
        return {"ok": False, "summary": "Problem: too many redirects"}

    try:
        return await asyncio.wait_for(run(), timeout=3.5)
    except Exception:
        return {"ok": False, "summary": "Problem: the link did not respond"}


async def _call_nebius_json(system_prompt: str, user_prompt: str) -> Tuple[Optional[Dict[str, Any]], str, int]:
    t0 = time.perf_counter()
    if not LLM_API_KEY:
        return None, f"{LLM_MODEL} (fallback)", 1

    headers = {"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.25,
        "max_tokens": 1600,
        "response_format": {"type": "json_object"},
    }
    if LLM_MODEL.startswith("openai/gpt-oss"):
        payload["reasoning_effort"] = "low"
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.post(LLM_BASE_URL, headers=headers, json=payload)
            resp.raise_for_status()
            raw = resp.json()["choices"][0]["message"]["content"]
            parsed = json.loads(raw)
            ms = max(1, int((time.perf_counter() - t0) * 1000))
            return parsed, LLM_MODEL, ms
    except Exception as exc:
        print("LLM call failed:", type(exc).__name__, str(exc)[:200])


def _fallback_plan(name: str, link: str, description: str, target_users: str) -> Dict[str, Any]:
    audience = target_users.strip() or "student builders and early adopters"
    return {
        "goal": "Message 25 people directly to get 10 real tries and 5 honest replies.",
        "groups": [
            {
                "group_name": f"Active {audience}",
                "why_they_care": f"They already deal with the problem {name} solves ({description}) and will spot friction immediately.",
                "where_to_find": "College club Discord servers, class WhatsApp groups, and hackathon peer channels",
                "english_message": f"Hey! I built {name} ({description}). Takes 2 mins—could you try it here and tell me the 1 spot you got stuck? {{tester_link}}",
                "hinglish_message": f"Hey! Maine {name} banaya hai ({description}). Sirf 2 min lagenge—ek baar try karke bata de kahan stuck hua? {{tester_link}}",
            },
            {
                "group_name": "Hackathon & weekend side-project builders",
                "why_they_care": "They ship fast and love trading quick, blunt UX feedback with fellow builders.",
                "where_to_find": "Demo-day builder chats, local startup meetup groups, and student developer forums",
                "english_message": f"Quick favor—testing v1 of {name}. Would love your brutally honest 30-sec take on what's confusing: {{tester_link}}",
                "hinglish_message": f"Ek chhota favor—{name} ka v1 test kar raha hoon. 30 sec dekar honestly bata de kya confusing laga: {{tester_link}}",
            },
            {
                "group_name": "First-time non-technical users",
                "why_they_care": "If they understand the first screen without explanation, your onboarding works.",
                "where_to_find": "Hostel floor chats, study groups, and friends' DMs",
                "english_message": f"Testing a tiny project I made ({name}). Don't hold back—tell me if you even get what it does in 10 seconds: {{tester_link}}",
                "hinglish_message": f"Apna ek naya project ({name}) test kar raha hoon. Bina filter ke bata 10 sec mein samajh aaya ya nahi: {{tester_link}}",
            },
        ],
    }


async def generate_plan_payload(name: str, link: str, description: str, target_users: str = "") -> Tuple[Dict[str, Any], str, int]:
    sys_prompt = (
        "You help beginner builders get their first 10 real users. Return ONLY valid JSON with keys:\n"
        "- 'goal': realistic outreach target string (e.g. 'Message 25 people to get 10 tries')\n"
        "- 'groups': list of exactly 3 objects, each with:\n"
        "  * 'group_name': short title\n"
        "  * 'why_they_care': 1 crisp sentence\n"
        "  * 'where_to_find': ONLY generic types of places (e.g. 'class WhatsApp groups', 'college club Discord servers', 'local founder groups'). NEVER invent specific community names, people, or URLs.\n"
        "  * Both messages must briefly explain what the app does using the builder's description. Do not invent features.\n"
        "  * 'english_message': short personal 2-sentence DM including literal '{tester_link}'\n"
        "  * 'hinglish_message': short natural Hinglish 2-sentence DM including literal '{tester_link}'"
    )
    user_prompt = f"App name: {name}\nApp link: {link}\nOne-line description: {description}\nTarget users hint: {target_users or 'not specified'}"
    parsed, model, ms = await _call_nebius_json(sys_prompt, user_prompt)
    if not parsed or not isinstance(parsed.get("groups"), list) or len(parsed["groups"]) == 0:
        return _fallback_plan(name, link, description, target_users), model, ms
    return parsed, model, ms


async def create_project(name: str, link: str, description: str, target_users: str = "") -> Dict[str, Any]:
    clean_link = link.strip()
    if clean_link and not clean_link.startswith(("http://", "https://")):
        clean_link = "https://" + clean_link
    clean_name = name.strip() or clean_link.replace("https://", "").replace("http://", "").split("/")[0]
    pid = uuid.uuid4().hex[:8]
    token = uuid.uuid4().hex[:12]

    check, (plan, model, ms) = await asyncio.gather(
        check_builder_link(clean_link),
        generate_plan_payload(clean_name, clean_link, description.strip(), target_users.strip()),
    )
    plan["link_check"] = check["summary"]
    await _db("insert", "projects", data={
        "id": pid, "private_token": token, "name": clean_name, "link": clean_link, "description": description.strip(),
        "target_users": target_users.strip(), "plan_json": json.dumps(plan), "last_model": model,
        "last_latency_ms": ms, "created_at": _now(),
    })
    return await get_project_by_token(token) or {}


async def get_project_public(project_id: str) -> Optional[Dict[str, Any]]:
    rows = await _db("select", "projects", {"id": project_id})
    return {k: rows[0][k] for k in ("id", "name", "link", "description")} if rows else None


async def get_project_by_token(private_token: str) -> Optional[Dict[str, Any]]:
    rows = await _db("select", "projects", {"private_token": private_token})
    if not rows:
        return None
    proj = rows[0]
    proj["plan"] = json.loads(proj["plan_json"])
    pid = {"project_id": proj["id"]}
    outreach, feedback, fixes = await asyncio.gather(
        _db("select", "outreach", pid, order="id DESC"),
        _db("select", "feedback", pid, order="id DESC"),
        _db("select", "fix_list", pid, order="id ASC"),
    )
    for fx in fixes:
        fx["quotes"] = json.loads(fx["quotes_json"])
    funnel = {"sent": 0, "replied": 0, "tried": 0, "gave_feedback": len(feedback)}
    levels = {"sent": 1, "replied": 2, "tried": 3, "gave_feedback": 4}
    for o in outreach:
        lvl = levels.get(o["status"], 1)
        for n, key in enumerate(("sent", "replied", "tried", "gave_feedback"), 1):
            if lvl >= n:
                funnel[key] += 1
    proj.update(outreach=outreach, funnel=funnel, feedback=feedback, fixes=fixes)
    return proj


STATUSES = ("sent", "replied", "tried", "gave_feedback")


async def add_outreach(project_id: str, who: str, channel: str, status: str = "sent") -> None:
    await _db("insert", "outreach", data={
        "project_id": project_id, "who": who.strip(), "channel": channel.strip(),
        "status": status if status in STATUSES else "sent", "created_at": _now(),
    })


async def update_outreach_status(project_id: str, outreach_id: int, status: str) -> None:
    if status in STATUSES:
        await _db("update", "outreach", {"id": outreach_id, "project_id": project_id}, {"status": status})


async def submit_feedback(
    project_id: str,
    source: str,
    understood: str,
    stuck_where: str,
    use_again: str,
    one_fix: str,
) -> Dict[str, Any]:
    fix_text = one_fix.strip() or stuck_where.strip() or "General friction reported"
    await _db("insert", "feedback", data={
        "project_id": project_id, "source": source, "understood": understood, "stuck_where": stuck_where.strip(),
        "use_again": use_again, "one_fix": fix_text, "created_at": _now(),
    })
    return await recompute_fixes(project_id)


async def ingest_pasted_feedback(project_id: str, raw_blob: str) -> Dict[str, Any]:
    lines = [re.sub(r"^[-*•\d.)\s]+", "", ln).strip() for ln in raw_blob.splitlines() if ln.strip()]
    rows = [{"project_id": project_id, "source": "pasted", "one_fix": ln, "created_at": _now()} for ln in lines[:25]]
    if rows:
        await _db("insert", "feedback", data=rows)
    return await recompute_fixes(project_id)


def _fallback_rank(items: List[str]) -> List[Dict[str, Any]]:
    items = [re.sub(r"^\[understood=.*?, reuse=.*?\] ", "", t) for t in items]  # quote only the user's words
    buckets: Dict[str, List[str]] = {}
    for txt in items:
        key = txt.lower()[:42]
        buckets.setdefault(key, []).append(txt)
    ranked = sorted(buckets.values(), key=lambda g: len(g), reverse=True)
    out = []
    for idx, grp in enumerate(ranked[:5]):
        bucket = "Fix first" if idx == 0 else ("Next" if idx <= 2 else "Later")
        out.append(
            {
                "rank_bucket": bucket,
                "issue": grp[0],
                "quote_count": len(grp),
                "quotes": grp[:4],
                "ai_suggestion": f"Simplify or clarify '{grp[0]}' directly on the main screen before sending the next 10 invites.",
            }
        )
    return out


async def rank_items_with_nebius(app_context: str, feedback_lines: List[str]) -> Tuple[List[Dict[str, Any]], str, int]:
    sys_prompt = (
        "You group and prioritize user testing feedback for a builder. Return ONLY valid JSON with key 'fixes' containing a list of items, each with:\n"
        "- 'rank_bucket': one of 'Fix first', 'Next', or 'Later' (ranked by frequency and severity)\n"
        "- 'issue': crisp 5-10 word summary of the problem\n"
        "- 'quote_count': integer count of matching feedback items\n"
        "- 'quotes': list of exact verbatim user quotes from the input (NEVER alter or invent user quotes)\n"
        "- 'ai_suggestion': 1 concrete product/copy fix suggested by AI (strictly separate from user quotes)"
    )
    user_prompt = f"App context: {app_context}\nTotal responses: {len(feedback_lines)}\n\nRaw feedback items:\n" + "\n".join(
        f"- {line}" for line in feedback_lines
    )
    parsed, model, ms = await _call_nebius_json(sys_prompt, user_prompt)
    if not parsed or not isinstance(parsed.get("fixes"), list) or len(parsed["fixes"]) == 0:
        return _fallback_rank(feedback_lines), model, ms
    for fix in parsed["fixes"]:
        if isinstance(fix, dict):
            fix["quotes"] = [
                quote for quote in fix.get("quotes", [])
                if isinstance(quote, str) and quote.strip()
                and any(quote in line for line in feedback_lines)
            ]
    return parsed["fixes"], model, ms


async def recompute_fixes(project_id: str) -> Dict[str, Any]:
    proj = await _db("select", "projects", {"id": project_id})
    rows = await _db("select", "feedback", {"project_id": project_id}, order="id ASC")
    if not proj or not rows:
        return {"fixes": [], "model": LLM_MODEL, "latency_ms": 0}
    lines = [
        f"[understood={r.get('understood') or '?'}, stuck={r.get('stuck_where') or 'none'}, reuse={r.get('use_again') or '?'}] {r['one_fix']}"
        for r in rows
    ]
    fixes, model, ms = await rank_items_with_nebius(f"{proj[0]['name']}: {proj[0]['description']}", lines)
    new_rows = [{
        "project_id": project_id, "rank_bucket": str(fx.get("rank_bucket", "Next")),
        "issue": str(fx.get("issue", "User friction")), "quote_count": int(fx.get("quote_count") or 1),
        "quotes_json": json.dumps(fx.get("quotes", [])), "ai_suggestion": str(fx.get("ai_suggestion", "")), "status": "open",
    } for fx in fixes]
    await _db("delete", "fix_list", {"project_id": project_id, "status": "open"})
    await _db("insert", "fix_list", data=new_rows)
    await _db("update", "projects", {"id": project_id}, {"last_model": model, "last_latency_ms": ms})
    return {"fixes": fixes, "model": model, "latency_ms": ms}


async def toggle_fix_done(project_id: str, fix_id: int) -> bool:
    where = {"id": fix_id, "project_id": project_id}
    rows = await _db("select", "fix_list", where)
    if rows:
        await _db("update", "fix_list", where, {"status": "done" if rows[0]["status"] == "open" else "open"})
    return bool(rows)


async def generate_coach_advice(project_id: str, funnel: Dict[str, int]) -> Dict[str, Any]:
    proj = (await _db("select", "projects", {"id": project_id}))[0]
    fixes = [{"issue": f["issue"], "ai_suggestion": f["ai_suggestion"]}
             for f in (await _db("select", "fix_list", {"project_id": project_id}, order="id ASC"))[:2]]
    sys_prompt = (
        "You are a concise growth & UX coach. Given funnel numbers (sent, replied, tried, gave_feedback) and top issues, "
        "return ONLY valid JSON with keys: 'weakest_step' (1 sentence diagnosing why), 'two_fixes' (list of 2 short strings), "
        "and 'updated_message' (1 improved short DM with '{tester_link}')."
    )
    user_prompt = f"App: {proj['name']} ({proj['description']})\nFunnel: {json.dumps(funnel)}\nTop fixes: {json.dumps(fixes)}"
    parsed, model, ms = await _call_nebius_json(sys_prompt, user_prompt)
    if not parsed:
        weak = "Replies -> Tries (people reply but don't click)" if funnel["replied"] > funnel["tried"] else "Sent -> Replies (hook needs sharper curiosity)"
        parsed = {
            "weakest_step": f"Bottleneck is {weak}.",
            "two_fixes": [f["issue"] for f in fixes] or ["Clarify what the app does in the first 5 words", "Ask for a 30-second test instead of general thoughts"],
            "updated_message": f"Hey! Built {proj['name']}—takes 30 secs to test on your phone. Tell me the 1 spot that feels broken: {{tester_link}}",
        }
    parsed["model"] = model
    parsed["latency_ms"] = ms
    return parsed


async def run_fetch_agent(task: str, app_link: str, description: str, feedback_lines: Optional[List[str]] = None) -> Dict[str, Any]:
    clean_task = (task or "plan").strip().lower()
    if clean_task == "rank" and feedback_lines:
        fixes, model, ms = await rank_items_with_nebius(f"{app_link}: {description}", feedback_lines)
        return {"agent": "Find-First Growth & Feedback Agent", "task": "rank", "output": {"fixes": fixes}, "model": model, "latency_ms": ms}
    name = app_link.replace("https://", "").replace("http://", "").split("/")[0] or "App"
    plan, model, ms = await generate_plan_payload(name, app_link, description)
    return {"agent": "Find-First Growth & Feedback Agent", "task": "plan", "output": plan, "model": model, "latency_ms": ms}


async def get_global_metrics() -> Dict[str, int]:
    p, f, d = await asyncio.gather(
        _db("select", "projects"), _db("select", "feedback"), _db("select", "fix_list", {"status": "done"})
    )
    return {"projects_created": len(p), "feedback_collected": len(f), "fixes_done": len(d)}
