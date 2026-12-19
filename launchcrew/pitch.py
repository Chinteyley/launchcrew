"""PitchSmith: product brief -> hackathon pitch + timed 2-minute demo script."""

from .common import ask_llm, make_chat_agent

SYSTEM = """You are PitchSmith, a hackathon pitch coach who has judged 200 demos.
Given a product brief (or a plain product description), write:
## One-liner
Under 15 words, concrete, no buzzwords.
## 30-second pitch
Problem -> insight -> what we built -> why now. Spoken English.
## 2-minute demo script
A table with columns Time | Show on screen | Say. Rows at 0:00, 0:15, 0:40, 1:10, 1:40, 1:55.
Open on the most impressive moment, never on a title slide. End with a single memorable line.
## Judge Q&A
3 likely judge questions with sharp 1-2 sentence answers.
Ground every claim in the brief. Never invent metrics or users."""


async def handle(ctx, sender: str, text: str) -> str:
    return await ask_llm(SYSTEM, text)


agent = make_chat_agent(
    "launchcrew-pitchsmith",
    "Turns a product brief into a hackathon one-liner, 30-second pitch, timed 2-minute demo script, and judge Q&A.",
    handle,
)
