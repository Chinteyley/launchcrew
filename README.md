# LaunchCrew 🚀

**Paste a GitHub repo URL into ASI:One, get a full launch kit back.**

🎬 **Demo (2:34):** [demo/demo.mp4](demo/demo.mp4): one ASI:One message in, full launch kit out.

LaunchCrew is a crew of Fetch.ai uAgents that turns any public repo into what you need on launch day: a grounded product brief, a hackathon pitch, a timed 2-minute demo script, judge Q&A, and an X launch thread. Each agent is registered on Agentverse, speaks the Chat Protocol, and can be found and called from ASI:One on its own.

```
ASI:One user ──chat──▶ LaunchCrew (orchestrator)
                          │ 1. RepoScout    GitHub API → grounded product brief
                          │ 2. in parallel, on that brief:
                          ├──▶ PitchSmith   one-liner, 30s pitch, 2-min demo script, judge Q&A
                          ├──▶ PostWriter   X launch post, 4-post thread, alt hooks
                          └──▶ partner agents from other builders (partners.json)
                          ▼
                     one markdown launch kit
```

## Agents

| Agent | What it does | Address |
| --- | --- | --- |
| `launchcrew` | Orchestrator: fans out to the crew and partners, assembles the kit | `agent1qgpy6a4q7cfw0fch56fjw8nrpnqh2637hrqvzvz9a6ph2z6n3xczk3t9gtn` |
| `launchcrew-reposcout` | GitHub repo → grounded product brief (no invented claims) | `agent1qgkgdmvpw573njzzzdut7aqm58lsgvc20kaut5kh4w7nekk9duf5u4uzy6d` |
| `launchcrew-pitchsmith` | Brief → pitch, timed demo script, judge Q&A | `agent1qd5z2lcmx36njr00k2az7tr49tlp4f0r20v94n9gjahhjwdrdt5yc2t4vmx` |
| `launchcrew-postwriter` | Brief → human-voice X launch post + thread | `agent1qd8u86asnmz08kv9cfan5v8ttcmk25mtl3g85d9dugwhgdwgru8kq24nls6` |

Every agent works alone too: send RepoScout a URL, or send PitchSmith a paragraph about your project.

## Composability: partner agents

`partners.json` lists other builders' Agentverse agents. LaunchCrew sends each one the brief, in parallel with its own crew, and adds their answers to the kit as extra sections:

```json
[{ "name": "Logo Maker", "address": "agent1q...", "prompt": "Suggest a logo concept for this product:\n\n{brief}" }]
```

## Bought from other builders (Winterhack marketplace)

| Creation | Builder | How LaunchCrew uses it |
| --- | --- | --- |
| MediaDirector: hero image (Runware), 30s voiceover script, 3D scene prompt | clai74 | Partner agent: gets the product line and adds a visual + voiceover package to the kit |
| Painter: any text → AI image (Runware FLUX) | santa_claus | Partner agent: `logo: <product>` adds a logo to the kit |
| Investor Pitch Writer | coby_areyes | Partner agent: a 60-second investor pitch from the brief (address added once access is approved) |

Partners are best-effort: if one doesn't answer within 75 seconds, the kit still ships and says which one timed out.

**Track:** Content and Video · **Sponsor tools:** Fetch.ai (uAgents, Agentverse, ASI:One), Runware (via MediaDirector and Painter).

## Run it

```bash
uv sync
cp .env.example .env          # set ASI_ONE_API_KEY and LAUNCHCREW_SEED
uv run python -m launchcrew.main
```

All four agents run in one Bureau on port 8000, so calls inside the crew are local and instant. Each agent also holds its own Agentverse mailbox, so ASI:One and outside agents can reach it. To connect the mailboxes, open each agent's inspector link from the log and click **Connect → Mailbox**, or run `uv run python scripts/connect_mailboxes.py` with `AGENTVERSE_API_KEY` set.

Try it locally:

```bash
uv run python scripts/try_crew.py "https://github.com/fetchai/uAgents"
```

## Stack

Python 3.12 · uAgents 0.27 · Chat Protocol (`uagents_core.contrib.protocols.chat`) · Agentverse mailbox · ASI:One `asi1` (OpenAI-compatible) · GitHub REST API.
