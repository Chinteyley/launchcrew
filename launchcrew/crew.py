"""LaunchCrew orchestrator: one message in, a full launch kit out.

Flow: RepoScout writes a grounded brief, then PitchSmith, PostWriter and any
partner agents from partners.json (other builders' Agentverse agents) work on
that brief in parallel. Every hop is a Chat Protocol message.
"""

import asyncio
import json

from uagents import Context
from uagents_core.contrib.protocols.chat import ChatMessage

from . import pitch, post, scout
from .common import ROOT, chat, make_chat_agent, text_of

HOP_TIMEOUT = 120
PARTNER_TIMEOUT = 75  # outside agents are best-effort; never let one stall the kit


def load_partners() -> list[dict]:
    path = ROOT / "partners.json"
    if not path.exists():
        return []
    return [p for p in json.loads(path.read_text()) if p.get("address")]


async def ask_agent(ctx: Context, address: str, text: str, timeout: int = HOP_TIMEOUT) -> str:
    reply, status = await ctx.send_and_receive(address, chat(text), ChatMessage, timeout=timeout)
    if not isinstance(reply, ChatMessage):
        raise TimeoutError(status.detail or "no reply")
    return text_of(reply)


async def handle(ctx: Context, sender: str, text: str) -> str:
    repo = scout.parse_repo(text)
    if repo:
        brief = await ask_agent(ctx, scout.agent.address, text)
        if not brief.startswith("##"):  # scout explained a problem (404, bad URL) instead of a brief
            return brief
    elif len(text) > 40:
        brief = text  # a plain product description works as the brief
    else:
        return (
            "I'm LaunchCrew. Send a public GitHub repo URL (or a paragraph describing your product) "
            "and my crew returns a launch kit: product brief, hackathon pitch + 2-min demo script, "
            "and an X launch thread."
        )

    # First line of the brief's "## Product" section: a one-sentence pitch for partners that want short input.
    product = next((line for line in brief.splitlines() if line.strip() and not line.startswith("#")), brief[:200])
    partners = load_partners()
    jobs = [ask_agent(ctx, pitch.agent.address, brief), ask_agent(ctx, post.agent.address, brief)]
    jobs += [
        ask_agent(ctx, p["address"], p.get("prompt", "{brief}").format(brief=brief, product=product), PARTNER_TIMEOUT)
        for p in partners
    ]
    results = await asyncio.gather(*jobs, return_exceptions=True)

    def section(title: str, result: str | BaseException) -> str:
        body = result if isinstance(result, str) else f"_{title} didn't answer in time ({result})._"
        return f"# {title}\n\n{body}"

    titles = ["Pitch & demo script", "X launch thread"] + [f"{p['name']} (partner agent)" for p in partners]
    parts = [section("Product brief", brief)] + [section(t, r) for t, r in zip(titles, results)]
    crew = ", ".join((["RepoScout"] if repo else []) + ["PitchSmith", "PostWriter"] + [p["name"] for p in partners])
    return "\n\n---\n\n".join(parts) + f"\n\n---\n_Built by LaunchCrew agents: {crew}._"


agent = make_chat_agent(
    "launchcrew",
    "Give it a GitHub repo URL and a crew of agents returns a full launch kit: product brief, hackathon pitch, 2-min demo script, X launch thread.",
    handle,
)
