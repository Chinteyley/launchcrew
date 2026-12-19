"""RepoScout: GitHub repo URL -> grounded product brief (facts pulled from the GitHub API)."""

import base64
import os
import re

import httpx

from .common import ask_llm, make_chat_agent

REPO_RE = re.compile(r"github\.com/([\w.-]+)/([\w.-]+)", re.I)
SHORT_RE = re.compile(r"^\s*([\w.-]+)/([\w.-]+)\s*$")

SYSTEM = """You are RepoScout, an analyst who turns a GitHub repository into a crisp product brief.
Use ONLY the facts provided. Never invent features, users, metrics, or links.
Output markdown with exactly these sections:
## Product
One line: what it is, in plain words.
## Problem
Who hurts and why (2-3 sentences).
## How it works
3-5 bullets on the real mechanism, naming the actual stack.
## Standout features
3-5 bullets, most impressive first.
## Audience
One line.
## Facts
Bullets: repo URL, stars, primary language, license, last push date, homepage if any."""


def parse_repo(text: str) -> tuple[str, str] | None:
    m = REPO_RE.search(text) or SHORT_RE.match(text)
    if not m:
        return None
    return m.group(1), m.group(2).removesuffix(".git")


async def fetch_repo_facts(owner: str, repo: str) -> str:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "launchcrew-agent"}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    base = f"https://api.github.com/repos/{owner}/{repo}"
    async with httpx.AsyncClient(headers=headers, timeout=20) as gh:
        meta = await gh.get(base)
        if meta.status_code == 404:
            raise LookupError(f"Repo {owner}/{repo} not found or private.")
        meta.raise_for_status()
        m = meta.json()
        readme_resp = await gh.get(f"{base}/readme")
        readme = ""
        if readme_resp.status_code == 200:
            readme = base64.b64decode(readme_resp.json()["content"]).decode("utf-8", "replace")
        tree_resp = await gh.get(f"{base}/contents")
        files = [f["name"] for f in tree_resp.json()] if tree_resp.status_code == 200 else []
        langs_resp = await gh.get(f"{base}/languages")
        langs = list(langs_resp.json()) if langs_resp.status_code == 200 else []

    return "\n".join([
        f"Repo: {m['html_url']}",
        f"Description: {m.get('description') or '-'}",
        f"Homepage: {m.get('homepage') or '-'}",
        f"Stars: {m['stargazers_count']}  Forks: {m['forks_count']}",
        f"Languages: {', '.join(langs) or m.get('language') or '-'}",
        f"Topics: {', '.join(m.get('topics') or []) or '-'}",
        f"License: {(m.get('license') or {}).get('spdx_id') or '-'}",
        f"Last push: {m['pushed_at']}",
        f"Top-level files: {', '.join(files[:60])}",
        "README (truncated):",
        readme[:9000],
    ])


async def handle(ctx, sender: str, text: str) -> str:
    parsed = parse_repo(text)
    if not parsed:
        return "Send me a public GitHub repo URL (e.g. https://github.com/owner/repo) and I'll write its product brief."
    try:
        facts = await fetch_repo_facts(*parsed)
    except LookupError as e:
        return str(e)
    return await ask_llm(SYSTEM, facts)


agent = make_chat_agent(
    "launchcrew-reposcout",
    "Reads any public GitHub repo and returns a grounded product brief: problem, mechanism, standout features, facts.",
    handle,
)
