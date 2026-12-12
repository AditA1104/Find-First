import json
import os
import re
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
import httpx

DB_PATH = os.getenv("DB_PATH", "first_ten.db")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.studio.nebius.com/v1/chat/completions")
LLM_MODEL = os.getenv("LLM_MODEL", "meta-llama/Meta-Llama-3.1-70B-Instruct")


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id TEXT PRIMARY KEY,
                private_token TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                link TEXT NOT NULL,
                description TEXT NOT NULL,
                target_users TEXT DEFAULT '',
                plan_json TEXT NOT NULL,
                last_model TEXT DEFAULT '',
                last_latency_ms INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS outreach (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                who TEXT NOT NULL,
                channel TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'sent',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                source TEXT NOT NULL DEFAULT 'tester_page',
                understood TEXT DEFAULT '',
                stuck_where TEXT DEFAULT '',
                use_again TEXT DEFAULT '',
                one_fix TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS fix_list (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                rank_bucket TEXT NOT NULL,
                issue TEXT NOT NULL,
                quote_count INTEGER NOT NULL DEFAULT 1,
                quotes_json TEXT NOT NULL,
                ai_suggestion TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'open'
            );
            """
        )


init_db()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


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
        "max_tokens": 900,
        "response_format": {"type": "json_object"},
    }
    try:
        async with httpx.AsyncClient(timeout=22.0) as client:
            resp = await client.post(LLM_BASE_URL, headers=headers, json=payload)
            resp.raise_for_status()
            raw = resp.json()["choices"][0]["message"]["content"]
            parsed = json.loads(raw)
            ms = max(1, int((time.perf_counter() - t0) * 1000))
            return parsed, LLM_MODEL, ms
    except Exception:
        ms = max(1, int((time.perf_counter() - t0) * 1000))
        return None, f"{LLM_MODEL} (fallback)", ms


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

    plan, model, ms = await generate_plan_payload(clean_name, clean_link, description.strip(), target_users.strip())
    with _conn() as c:
        c.execute(
            """
            INSERT INTO projects (id, private_token, name, link, description, target_users, plan_json, last_model, last_latency_ms, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (pid, token, clean_name, clean_link, description.strip(), target_users.strip(), json.dumps(plan), model, ms, _now()),
        )
    return get_project_by_token(token) or {}


def get_project_public(project_id: str) -> Optional[Dict[str, Any]]:
    with _conn() as c:
        row = c.execute("SELECT id, name, link, description FROM projects WHERE id = ?", (project_id,)).fetchone()
        return dict(row) if row else None


def get_project_by_token(private_token: str) -> Optional[Dict[str, Any]]:
    with _conn() as c:
        row = c.execute("SELECT * FROM projects WHERE private_token = ?", (private_token,)).fetchone()
        if not row:
            return None
        proj = dict(row)
        proj["plan"] = json.loads(proj["plan_json"])
        pid = proj["id"]

        outreach_rows = [dict(r) for r in c.execute("SELECT * FROM outreach WHERE project_id = ? ORDER BY id DESC", (pid,)).fetchall()]
        fb_rows = [dict(r) for r in c.execute("SELECT * FROM feedback WHERE project_id = ? ORDER BY id DESC", (pid,)).fetchall()]
        fix_rows = []
        for r in c.execute("SELECT * FROM fix_list WHERE project_id = ? ORDER BY id ASC", (pid,)).fetchall():
            d = dict(r)
            d["quotes"] = json.loads(d["quotes_json"])
            fix_rows.append(d)

        funnel = {"sent": 0, "replied": 0, "tried": 0, "gave_feedback": len(fb_rows)}
        order_map = {"sent": 1, "replied": 2, "tried": 3, "gave_feedback": 4}
        for o in outreach_rows:
            lvl = order_map.get(o["status"], 1)
            if lvl >= 1:
                funnel["sent"] += 1
            if lvl >= 2:
                funnel["replied"] += 1
            if lvl >= 3:
                funnel["tried"] += 1
            if lvl >= 4:
                funnel["gave_feedback"] += 1

        proj["outreach"] = outreach_rows
        proj["funnel"] = funnel
        proj["feedback"] = fb_rows
        proj["fixes"] = fix_rows
        return proj


def add_outreach(project_id: str, who: str, channel: str, status: str = "sent") -> None:
    with _conn() as c:
        c.execute(
            "INSERT INTO outreach (project_id, who, channel, status, created_at) VALUES (?, ?, ?, ?, ?)",
            (project_id, who.strip(), channel.strip(), status, _now()),
        )


def update_outreach_status(outreach_id: int, status: str) -> None:
    with _conn() as c:
        c.execute("UPDATE outreach SET status = ? WHERE id = ?", (status, outreach_id))


async def submit_feedback(
    project_id: str,
    source: str,
    understood: str,
    stuck_where: str,
    use_again: str,
    one_fix: str,
) -> Dict[str, Any]:
    fix_text = one_fix.strip() or stuck_where.strip() or "General friction reported"
    with _conn() as c:
        c.execute(
            """
            INSERT INTO feedback (project_id, source, understood, stuck_where, use_again, one_fix, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (project_id, source, understood, stuck_where.strip(), use_again, fix_text, _now()),
        )
    return await recompute_fixes(project_id)


async def ingest_pasted_feedback(project_id: str, raw_blob: str) -> Dict[str, Any]:
    lines = [re.sub(r"^[-*•\d.)\s]+", "", ln).strip() for ln in raw_blob.splitlines() if ln.strip()]
    with _conn() as c:
        for ln in lines[:25]:
            c.execute(
                "INSERT INTO feedback (project_id, source, one_fix, created_at) VALUES (?, 'pasted', ?, ?)",
                (project_id, ln, _now()),
            )
    return await recompute_fixes(project_id)


def _fallback_rank(items: List[str]) -> List[Dict[str, Any]]:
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
    return parsed["fixes"], model, ms


async def recompute_fixes(project_id: str) -> Dict[str, Any]:
    with _conn() as c:
        proj = c.execute("SELECT name, description FROM projects WHERE id = ?", (project_id,)).fetchone()
        fb_rows = c.execute("SELECT understood, stuck_where, use_again, one_fix FROM feedback WHERE project_id = ?", (project_id,)).fetchall()
        if not proj or not fb_rows:
            return {"fixes": [], "model": LLM_MODEL, "latency_ms": 0}

        lines = []
        for r in fb_rows:
            prefix = f"[understood={r['understood'] or '?'}, stuck={r['stuck_where'] or 'none'}, reuse={r['use_again'] or '?'}] "
            lines.append(prefix + r["one_fix"])

    fixes, model, ms = await rank_items_with_nebius(f"{proj['name']}: {proj['description']}", lines)
    with _conn() as c:
        c.execute("DELETE FROM fix_list WHERE project_id = ? AND status = 'open'", (project_id,))
        for fx in fixes:
            c.execute(
                """
                INSERT INTO fix_list (project_id, rank_bucket, issue, quote_count, quotes_json, ai_suggestion, status)
                VALUES (?, ?, ?, ?, ?, ?, 'open')
                """,
                (
                    project_id,
                    fx.get("rank_bucket", "Next"),
                    fx.get("issue", "User friction"),
                    int(fx.get("quote_count", 1)),
                    json.dumps(fx.get("quotes", [])),
                    fx.get("ai_suggestion", ""),
                ),
            )
        c.execute("UPDATE projects SET last_model = ?, last_latency_ms = ? WHERE id = ?", (model, ms, project_id))
    return {"fixes": fixes, "model": model, "latency_ms": ms}


def toggle_fix_done(fix_id: int) -> None:
    with _conn() as c:
        row = c.execute("SELECT status FROM fix_list WHERE id = ?", (fix_id,)).fetchone()
        if row:
            nxt = "done" if row["status"] == "open" else "open"
            c.execute("UPDATE fix_list SET status = ? WHERE id = ?", (nxt, fix_id))


async def generate_coach_advice(project_id: str, funnel: Dict[str, int]) -> Dict[str, Any]:
    with _conn() as c:
        proj = c.execute("SELECT name, description FROM projects WHERE id = ?", (project_id,)).fetchone()
        fixes = [dict(r) for r in c.execute("SELECT issue, ai_suggestion FROM fix_list WHERE project_id = ? LIMIT 2", (project_id,)).fetchall()]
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
        return {"agent": "First Ten Growth & Feedback Agent", "task": "rank", "output": {"fixes": fixes}, "model": model, "latency_ms": ms}
    name = app_link.replace("https://", "").replace("http://", "").split("/")[0] or "App"
    plan, model, ms = await generate_plan_payload(name, app_link, description)
    return {"agent": "First Ten Growth & Feedback Agent", "task": "plan", "output": plan, "model": model, "latency_ms": ms}


def get_global_metrics() -> Dict[str, int]:
    with _conn() as c:
        p = c.execute("SELECT COUNT(*) FROM projects").fetchone()[0]
        f = c.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]
        d = c.execute("SELECT COUNT(*) FROM fix_list WHERE status = 'done'").fetchone()[0]
    return {"projects_created": p, "feedback_collected": f, "fixes_done": d}