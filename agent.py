"""Find-First agent for ASI:One (Fetch.ai uAgents + Agent Chat Protocol)."""
import asyncio
import os
import re
from datetime import datetime, timezone
from uuid import uuid4

from dotenv import load_dotenv

load_dotenv()

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement, ChatMessage, TextContent, chat_protocol_spec,
)

import engine
from fetch_users_ping import track_shipmas_user

BASE = os.getenv("TESTER_BASE_URL", "http://localhost:8000").rstrip("/")
LAST: dict = {}  # sender -> private token (cleared on restart)

HELP = (
    "**Find-First** helps you get your first real users.\n\n"
    "- Send your app link and one line about it, e.g. `https://myapp.com - flashcards for exam revision`\n"
    "- `rank <code>` ranks tester feedback\n"
    "- `feedback <code>: your pasted comments`, one per line\n"
    "- `funnel <code> 25 9 6 4` (sent, replied, tried, feedback)"
)


def fixes_text(fixes) -> str:
    if not fixes:
        return "No feedback yet. Share your tester link, then send `rank` again."
    out = []
    for f in fixes[:5]:
        quotes = "; ".join(f'"{q}"' for q in f.get("quotes", [])[:2])
        out.append(
            f"**{f.get('rank_bucket', 'Next')}: {f.get('issue', '')}** ({f.get('quote_count', 1)})\n\n"
            f"Users said: {quotes}\nAI suggests: {f.get('ai_suggestion', '')}"
        )
    return "\n\n".join(out)

def format_plan_reply(proj: dict, tester: str, workspace: str) -> str:
    plan = proj.get("plan") or {}
    goal = (plan.get("goal") or "").strip()
    groups = []

    for i, g in enumerate(plan.get("groups", [])[:3], 1):
        name = (g.get("group_name") or "").strip()
        why = (g.get("why_they_care") or "").strip()
        where = (g.get("where_to_find") or "").strip()
        dm = (g.get("english_message") or "").replace("{tester_link}", tester).replace(tester, "").strip()

        block = [f"**{i}. {name}**"]
        if why:
            block.append(why)
        if where:
            block.append(f"Where: {where}")
        if dm:
            block.append(f"DM: {dm}")
        groups.append("\n\n".join(block))

    parts = ["**Find-First plan**"]
    if goal:
        parts.append(f"Goal: {goal}")
    if groups:
        parts.extend(groups)

    parts.append(
        f"Tester link (share this): {tester}\n\n"
        f"Private workspace (keep secret): {workspace}\n\n"
        f"Project code: {proj['private_token']}"
    )
    return "\n\n".join(parts)

async def handle(sender: str, text: str) -> str:
    text = re.sub(r"(?<!\w)@find-first\b", "", text, flags=re.I).strip()
    cmd = re.match(r"\s*(rank|feedback|funnel)\b\s*([0-9a-f]{12})?\s*:?\s*(.*)", text, re.I | re.S)
    if cmd and not cmd.group(2) and re.search(r"https?://", text, re.I):
        cmd = None
    if cmd:
        verb, token, rest = cmd.group(1).lower(), cmd.group(2) or LAST.get(sender), cmd.group(3).strip()
        proj = await engine.get_project_by_token(token) if token else None
        if not proj:
            return "I need your project code (12 characters, from your plan).\n\n" + HELP
        LAST[sender] = token
        if verb == "funnel":
            nums = [int(n) for n in re.findall(r"\d+", rest)]
            if len(nums) != 4:
                return "Send four numbers: sent, replied, tried, feedback."
            funnel = dict(zip(engine.STATUSES, nums))
            a = await engine.generate_coach_advice(proj["id"], funnel)
            fixes = "\n\n".join(f"- {x}" for x in a.get("two_fixes", []))
            link = f"{BASE}/t/{proj['id']}"
            return (f"**Weakest step:** {a.get('weakest_step', '')}\n\n{fixes}\n\n"
                    f"**Updated message:** {a.get('updated_message', '').replace('{tester_link}', link)}")
        if verb == "feedback" and rest:
            res = await engine.ingest_pasted_feedback(proj["id"], rest)
        else:
            res = await engine.recompute_fixes(proj["id"])
        return fixes_text(res["fixes"])
    url = re.search(r"(https?://\S+|\b[\w-]+(\.[\w-]+)*\.(com|app|dev|io|in|ai|org|net|co|xyz)\b(/\S*)?)", text, re.I)
    if not url:
        return HELP
    link = url.group(0).rstrip(".,;)")
    desc = text.replace(url.group(0), " ").strip(" -:,\n") or "a new app"
    proj = await engine.create_project("", link, desc[:300])
    LAST[sender] = proj["private_token"]
    tester = f"{BASE}/t/{proj['id']}"
    workspace = f"{BASE}/p/{proj['private_token']}"
    return format_plan_reply(proj, tester, workspace)


chat = Protocol(spec=chat_protocol_spec)


@chat.on_message(ChatMessage)
async def on_chat(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
    text = "\n".join(c.text for c in msg.content if isinstance(c, TextContent)).strip()
    if not text:
        return
    track_shipmas_user(sender)
    try:
        reply = await asyncio.wait_for(handle(sender, text), timeout=13)
    except asyncio.TimeoutError:
        reply = "Find-First took too long. Please send that again."
    except Exception as exc:
        ctx.logger.error(f"Task failed: {type(exc).__name__}")
        reply = "Find-First hit an error. Please try again."
    await ctx.send(sender, ChatMessage(timestamp=datetime.now(timezone.utc), msg_id=uuid4(),
                                       content=[TextContent(type="text", text=reply)]))


@chat.on_message(ChatAcknowledgement)
async def on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass


if __name__ == "__main__":
    seed = os.getenv("AGENT_SEED", "").strip()
    if not seed:
        raise SystemExit("Set AGENT_SEED first.")
    agent = Agent(name="find-first", seed=seed, port=int(os.getenv("AGENT_PORT", "8001")), mailbox=True)
    agent.include(chat, publish_manifest=True)
    print("Agent address:", agent.address)
    agent.run()
