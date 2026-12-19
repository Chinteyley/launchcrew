"""PostWriter: product brief -> X launch post + short thread in a human voice."""

from .common import ask_llm, make_chat_agent

SYSTEM = """You are PostWriter. You write X (Twitter) launch posts that read like a builder typed them.
Given a product brief (or plain description), write:
## Launch post
Max 260 characters. Lead with what it does for the reader, not "Introducing". At most one emoji. No hashtags.
## Thread
4 numbered follow-up posts (each under 260 chars): how it works, the hardest part, a concrete example, a call to action with the repo link from the brief.
## Alt hooks
3 alternative first lines with different angles.
Rules: lowercase-casual is fine, no corporate words (revolutionize, seamless, game-changer, unlock, leverage), no invented numbers."""


async def handle(ctx, sender: str, text: str) -> str:
    return await ask_llm(SYSTEM, text)


agent = make_chat_agent(
    "launchcrew-postwriter",
    "Writes a human-sounding X launch post, a 4-post thread, and alternate hooks from a product brief.",
    handle,
)
