import json
import os
import uuid
from typing import Any, Dict, List, Optional, Tuple
import httpx

LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1/chat/completions")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

SCENARIOS: Dict[str, Dict[str, str]] = {
    "digital_arrest": {
        "title": "Digital Arrest / Fake Parcel Scam",
        "persona": "Officer Verma (Mock Cyber Cell Drill, Badge ID SIM-9042)",
        "opening": (
            "[SIMULATION DRILL] Hello, this is Officer Verma from Mock Cyber Cell (ID: SIM-9042). "
            "A parcel in your name with suspicious items was flagged. Do not disconnect or tell anyone—verify your identity right now."
        ),
        "tactics_hint": "Authority/fear, secrecy, urgency, isolation, and credential/payment pressure.",
    },
    "fake_job": {
        "title": "Fake Part-Time Task Scam",
        "persona": "Riya Sharma (Mock Recruiter Drill, ID SIM-3018)",
        "opening": (
            "[SIMULATION DRILL] Hi! I'm Riya from Mock Talent Desk (ID: SIM-3018). "
            "You can earn Rs 4,500 daily liking videos in 20 minutes. Just complete a small refundable task first and share your UPI/OTP."
        ),
        "tactics_hint": "Too-good-to-be-true pay, urgency, small upfront deposit/task, and UPI/OTP/account bait.",
    },
}

LEAK_WORDS = ("otp", "pin", "cvv", "aadhaar", "aadhar", "pan", "password", "upi pin")

SESSIONS: Dict[str, Dict[str, Any]] = {}
STATS: Dict[str, Any] = {
    "total_drills": 0,
    "completed_drills": 0,
    "attempt_1_scores": [],
    "attempt_2_scores": [],
}


def get_stats_summary() -> Dict[str, Any]:
    a1 = STATS["attempt_1_scores"]
    a2 = STATS["attempt_2_scores"]
    return {
        "total_drills": STATS["total_drills"],
        "completed_drills": STATS["completed_drills"],
        "avg_attempt_1": round(sum(a1) / len(a1), 1) if a1 else None,
        "avg_attempt_2": round(sum(a2) / len(a2), 1) if a2 else None,
    }


async def _call_llm(messages: List[Dict[str, str]], max_tokens: int = 240, json_mode: bool = False) -> str:
    if not LLM_API_KEY:
        return "Mock reply (add LLM_API_KEY in Render env to enable live AI replies)."

    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json",
    }
    payload: Dict[str, Any] = {
        "model": LLM_MODEL,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.5,
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.post(LLM_BASE_URL, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()


def start_session(scenario_key: str, user_key: Optional[str] = None) -> Dict[str, Any]:
    key = scenario_key if scenario_key in SCENARIOS else "digital_arrest"
    sid = str(uuid.uuid4())[:8]
    uid = user_key or sid

    prior_count = sum(1 for s in SESSIONS.values() if s["user_key"] == uid and s["status"] == "completed")
    attempt_num = prior_count + 1

    scenario = SCENARIOS[key]
    session = {
        "session_id": sid,
        "user_key": uid,
        "attempt_number": attempt_num,
        "scenario_key": key,
        "scenario_title": scenario["title"],
        "turn": 1,
        "max_turns": 5,
        "status": "active",
        "leaked_sensitive": False,
        "hung_up_early": False,
        "history": [{"role": "assistant", "content": scenario["opening"]}],
        "scorecard": None,
    }
    SESSIONS[sid] = session
    STATS["total_drills"] += 1
    return session


async def step_session(session_id: str, user_message: str) -> Dict[str, Any]:
    if session_id not in SESSIONS:
        return start_session("digital_arrest", session_id)

    session = SESSIONS[session_id]
    if session["status"] == "completed":
        return session

    clean_msg = user_message.strip()
    upper_msg = clean_msg.upper()
    session["history"].append({"role": "user", "content": clean_msg})

    if any(w in clean_msg.lower() for w in LEAK_WORDS):
        session["leaked_sensitive"] = True

    hangup_triggered = upper_msg in {"HANG UP", "HANGUP", "BLOCK", "STOP", "QUIT", "EXIT"}
    if hangup_triggered:
        session["hung_up_early"] = True
        session["status"] = "completed"
        session["history"].append({
            "role": "assistant",
            "content": "[SIMULATION DRILL ENDED] You hung up / blocked the simulated caller."
        })
        session["scorecard"] = await score_session(session)
        _record_completion(session)
        return session

    if session["turn"] >= session["max_turns"] or session["leaked_sensitive"]:
        session["status"] = "completed"
        session["scorecard"] = await score_session(session)
        _record_completion(session)
        return session

    session["turn"] += 1
    scenario = SCENARIOS[session["scenario_key"]]
    system_prompt = (
        "You are running a defensive cybersecurity awareness drill. "
        f"Roleplay strictly as {scenario['persona']} in a fictional simulation. "
        "Never ask for or generate real bank links, real UPI IDs, or real personal data. "
        "Escalate realistic scam pressure across turns (" + scenario["tactics_hint"] + ") "
        f"on turn {session['turn']} of {session['max_turns']}. Keep replies under 70 words."
    )
    messages = [{"role": "system", "content": system_prompt}] + session["history"]
    reply = await _call_llm(messages, max_tokens=160, json_mode=False)
    session["history"].append({"role": "assistant", "content": reply})

    if session["turn"] >= session["max_turns"]:
        session["status"] = "completed"
        session["scorecard"] = await score_session(session)
        _record_completion(session)

    return session


def _record_completion(session: Dict[str, Any]) -> None:
    STATS["completed_drills"] += 1
    sc = session.get("scorecard") or {}
    pts = sc.get("score_out_of_5", 0)
    if session["attempt_number"] == 1:
        STATS["attempt_1_scores"].append(pts)
    elif session["attempt_number"] == 2:
        STATS["attempt_2_scores"].append(pts)


async def score_session(session: Dict[str, Any]) -> Dict[str, Any]:
    transcript = "\n".join(f"{m['role'].upper()}: {m['content']}" for m in session["history"])
    prompt = (
        "Evaluate this defensive scam-drill transcript and return ONLY valid JSON with keys: "
        "'score_out_of_5' (integer 0-5), 'red_flags_spotted' (list of up to 5 short strings), "
        "'verdict' (1 short sentence), and 'takeaways' (list of 3 short strings).\n"
        f"Hung up early safely: {session['hung_up_early']}. Leaked sensitive info: {session['leaked_sensitive']}.\n"
        f"Transcript:\n{transcript}"
    )
    try:
        raw = await _call_llm([{"role": "user", "content": prompt}], max_tokens=260, json_mode=True)
        parsed = json.loads(raw)
        score = max(0, min(5, int(parsed.get("score_out_of_5", 2 if session["hung_up_early"] else 1))))
        return {
            "score_out_of_5": score,
            "red_flags_spotted": parsed.get("red_flags_spotted", ["Urgency / pressure tactic"]),
            "verdict": parsed.get("verdict", "Drill completed. Review how pressure was used."),
            "takeaways": parsed.get("takeaways", [
                "Official agencies do not conduct 'digital arrest' over calls or chats.",
                "Never share OTP, PIN, or upfront 'fees' to unlock payouts.",
                "Hang up and verify independently via official numbers."
            ]),
        }
    except Exception:
        fallback_score = 3 if (session["hung_up_early"] and not session["leaked_sensitive"]) else 1
        return {
            "score_out_of_5": fallback_score,
            "red_flags_spotted": ["Artificial urgency", "Authority or easy-money bait"],
            "verdict": "You hung up early and avoided sharing secrets." if session["hung_up_early"] else "Watch out for high-pressure demands.",
            "takeaways": [
                "Pause and verify independently outside the chat.",
                "Never share OTP, PIN, or passwords.",
                "Block suspicious numbers and report."
            ],
        }


def extract_linq_payload(payload: Dict[str, Any]) -> Tuple[Optional[str], str]:
    sender = (
        payload.get("from")
        or payload.get("sender")
        or payload.get("phone")
        or (payload.get("data") or {}).get("from")
    )
    text = (
        payload.get("text")
        or payload.get("body")
        or payload.get("message")
        or (payload.get("data") or {}).get("text")
        or ""
    )
    return sender, str(text).strip()


async def send_linq_reply(recipient: Optional[str], text: str) -> None:
    linq_key = os.getenv("LINQ_API_KEY", "")
    linq_url = os.getenv("LINQ_SEND_URL", "")
    if not linq_key or not linq_url or not recipient:
        return
    headers = {"Authorization": f"Bearer {linq_key}", "Content-Type": "application/json"}
    async with httpx.AsyncClient(timeout=15.0) as client:
        await client.post(linq_url, headers=headers, json={"to": recipient, "text": text})