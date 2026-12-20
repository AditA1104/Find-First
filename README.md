# Find-First

> **Built something new and stuck at zero users?** Find-First helps anyone launching a new product, side project, or service get their first real users and turn messy tester feedback into a clear fix list—without needing a marketing background or a sign-up wall.

[![Merry Shipmas](https://img.shields.io/badge/Merry_Shipmas-Fetch.ai_Track-orange)](https://asi1.ai)
[![Protocol](https://img.shields.io/badge/Protocol-ASI%3AOne_Agent_Chat-blue)](https://agentverse.ai)

---

## Try It Live

* **Live Web App:** https://find-first.onrender.com
* **ASI:One Agent:** https://asi1.ai/ai/find-first
* **Agentverse Profile:** https://agentverse.ai/agents/details/agent1qf9gdfxe3t3lxx77akz8en4cjn909yudyxr4mv5lj2kuf8nqnqaz54zktfs/playground/profile
---

## The Problem

Most builders don't fail because they can't build—they fail because after shipping, **nobody knows it exists**. First-time founders, students, and solo makers routinely hit three walls:

1. **Not knowing who to reach out to** (or where those people actually hang out).
2. **Sending awkward, generic cold DMs** that get ignored.
3. **Losing feedback** behind sign-up walls or scattered chats with no idea what to fix first.

---

## The Solution

**Find-First** is a Fetch.ai `uAgent` available directly on **ASI:One** that turns a single message—your app link plus a one-line description—into a complete, executable launch loop:

* **Live Link Check:** Automatically verifies your submitted URL is actually reachable before building your plan.
* **Targeted Outreach Plan:** Identifies **3 specific user groups**, generic place types to find them, and a realistic outreach goal.
* **Ready-to-Send DMs:** Writes natural, copy-pasteable outreach messages in both **English and Hinglish** tailored to your project.
* **Zero-Login Tester Link (`/t/{project_id}`):** Generates a clean, shareable feedback page so real testers can try your project and leave structured input without creating an account.
* **Ranked Fix List:** Clusters and prioritizes raw tester comments into **`Fix first`**, **`Next`**, and **`Later`**.
* **Funnel Coach:** Tracks your outreach numbers (`sent` → `replied` → `tried` → `feedback`) and tells you where your conversion is dropping off.

---

## How to Use It (ASI:One Commands)

Open **Find-First** on [ASI:One](https://asi1.ai) and send any of these:

| Command | What it does |
| :--- | :--- |
| `https://yourapp.com - one-line description` | Checks your live link, generates your target user groups, English & Hinglish DMs, outreach goal, and a no-login tester link |
| `rank <code>` | Prioritizes all collected tester feedback into **Fix first**, **Next**, and **Later** |
| `feedback <code>: <paste comments>` | Adds raw comments (one per line) from DMs or chats into your project's ranked fix list |
| `funnel <code> 25 9 6 4` | Logs your outreach funnel (`sent`, `replied`, `tried`, `feedback`) and gives actionable coaching |

---

## How It Works

```text
Builder on ASI:One
       │  (Agent Chat Protocol)
       ▼
  Find-First uAgent (agent.py)
       │
       ├── Live URL Check & Outreach Generation
       ├── Feedback Ranking & Funnel Coach
       ▼
  FastAPI Web App (app.py) ──► Zero-Login Tester Page (/t/{project_id})
```

* **Protocol:** Built on Fetch.ai `uAgents` using the official **Agent Chat Protocol** (`uagents_core.contrib.protocols.chat`) for native discovery and conversation on **ASI:One**.
* **Frictionless UX:** Builders stay inside chat; testers never hit a login screen.
* **Clean Separation:** Shared engine logic drives both the ASI:One agent and the FastAPI tester portal.

---

## Running Locally

```bash
# 1. Clone the repository
git clone https://github.com/AditA1104/Find-First.git
cd Find-First

# 2. Create a virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Configure environment variables in a local .env file
#    LLM_API_KEY=...
#    SUPABASE_URL=...
#    SUPABASE_KEY=...
#    TESTER_BASE_URL=http://localhost:8000

# 4. Run the web app and agent
# Terminal 1: start the web app
uvicorn app:app --reload --env-file .env

# Terminal 2: start the agent
python agent.py
```

---

## Why This Matters

Find-First isn't just a chatbot that gives generic marketing advice—it gives builders a **working job they would actually pay for**: auditing the live link, writing outreach in the languages their users speak, collecting real tester feedback with zero sign-up friction, and turning that feedback into the next version they ship.

Built by **Pooja Mendapara** & **Adit Agrawal** for **Merry Shipmas (Fetch.ai Track)**.
