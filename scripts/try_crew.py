"""Send one chat message to a LaunchCrew agent and print the reply.

Usage: uv run python scripts/try_crew.py "https://github.com/fetchai/uAgents" [agent-name | agent1... address]
Requires the Bureau (`uv run python -m launchcrew.main`) to be running.
"""

import os
import sys

from uagents import Agent, Context
from uagents.crypto import Identity
from uagents_core.contrib.protocols.chat import ChatAcknowledgement, ChatMessage

from launchcrew.common import chat, seed_for, text_of

text = sys.argv[1] if len(sys.argv) > 1 else "https://github.com/fetchai/uAgents"
target_name = sys.argv[2] if len(sys.argv) > 2 else "launchcrew"
target = target_name if target_name.startswith("agent1") else Identity.from_seed(seed_for(target_name), 0).address

client = Agent(name="try-client", seed=seed_for("try-client"), port=8100, endpoint=["http://127.0.0.1:8100/submit"])


@client.on_event("startup")
async def go(ctx: Context):
    ctx.logger.info(f"-> {target_name} {target}")
    status = await ctx.send(target, chat(text))
    ctx.logger.info(f"send: {status.status} {status.detail}")


@client.on_message(ChatAcknowledgement)
async def ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.info("ack received")


@client.on_message(ChatMessage)
async def reply(ctx: Context, sender: str, msg: ChatMessage):
    print("\n" + text_of(msg) + "\n", flush=True)
    os._exit(0)


if __name__ == "__main__":
    client.run()
