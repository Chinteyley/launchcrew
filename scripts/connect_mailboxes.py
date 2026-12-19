"""Connect every running LaunchCrew agent to its Agentverse mailbox.

Does what the inspector's "Connect -> Mailbox" button does: POST /connect on the
local Bureau with the Agentverse API key, once per agent address.
"""

import os

import httpx
from dotenv import load_dotenv

from launchcrew.main import AGENTS

load_dotenv()
key = os.environ["AGENTVERSE_API_KEY"]

for agent in AGENTS:
    r = httpx.post(
        "http://127.0.0.1:8000/connect",
        json={"user_token": key, "agent_type": "mailbox"},
        headers={"x-uagents-address": agent.address},
        timeout=60,
    )
    print(f"{agent.name:24} {r.status_code} {r.text[:200]}")
