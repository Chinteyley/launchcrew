"""Shared plumbing: ASI:One LLM client, chat-protocol helpers, and an agent factory.

Every LaunchCrew agent speaks the Fetch.ai Chat Protocol so it is callable from
ASI:One, from other Agentverse agents, and from the LaunchCrew orchestrator.
"""

import os
from collections.abc import Awaitable, Callable
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from openai import AsyncOpenAI
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
# asi1-mini answers in seconds; asi1 can burn its whole budget on hidden reasoning and return nothing.
ASI_MODEL = os.getenv("ASI_ONE_MODEL", "asi1-mini")
_llm = AsyncOpenAI(
    base_url="https://api.asi1.ai/v1",
    api_key=os.getenv("ASI_ONE_API_KEY", "missing"),
    timeout=90,
)

Handler = Callable[[Context, str, str], Awaitable[str]]


async def ask_llm(system: str, user: str, max_tokens: int = 3000) -> str:
    for _ in range(2):  # retry once on an empty completion
        resp = await _llm.chat.completions.create(
            model=ASI_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_tokens=max_tokens,
            temperature=0.7,
        )
        if text := (resp.choices[0].message.content or "").strip():
            return text
    raise RuntimeError("ASI:One returned an empty completion twice")


def text_of(msg: ChatMessage) -> str:
    return "\n".join(c.text for c in msg.content if isinstance(c, TextContent)).strip()


def chat(text: str, end_session: bool = True) -> ChatMessage:
    content: list = [TextContent(type="text", text=text)]
    if end_session:
        content.append(EndSessionContent(type="end-session"))
    return ChatMessage(timestamp=datetime.now(timezone.utc), msg_id=uuid4(), content=content)


def seed_for(name: str) -> str:
    # One secret in .env derives a stable, distinct identity per agent.
    return f"{os.environ['LAUNCHCREW_SEED']}/{name}"


def make_chat_agent(name: str, description: str, handler: Handler) -> Agent:
    """Build a mailbox agent whose chat replies come from `handler(ctx, sender, text)`."""
    agent = Agent(
        name=name,
        seed=seed_for(name),
        mailbox=True,
        description=description,
        readme_path=str(ROOT / "readmes" / f"{name}.md"),
        publish_agent_details=True,
    )
    proto = Protocol(spec=chat_protocol_spec)

    @proto.on_message(ChatMessage)
    async def on_chat(ctx: Context, sender: str, msg: ChatMessage):
        await ctx.send(
            sender,
            ChatAcknowledgement(timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id),
        )
        text = text_of(msg)
        if not text:
            return
        ctx.logger.info(f"chat from {sender[:16]}…: {text[:120]!r}")
        try:
            reply = await handler(ctx, sender, text)
        except Exception:
            ctx.logger.exception("handler failed")
            reply = "Sorry, something went wrong on my side. Please try again in a moment."
        await ctx.send(sender, chat(reply))

    @proto.on_message(ChatAcknowledgement)
    async def on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
        pass

    agent.include(proto, publish_manifest=True)
    return agent
