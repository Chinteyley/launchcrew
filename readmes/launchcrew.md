# LaunchCrew 🚀

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3) ![tag:launchcrew](https://img.shields.io/badge/launchcrew-3D8BD3) ![tag:hackathon](https://img.shields.io/badge/hackathon-3D8BD3)

**Paste a GitHub repo URL, get a full launch kit.** LaunchCrew is an orchestrator agent that coordinates a crew of specialist agents over the Fetch.ai Chat Protocol:

1. **RepoScout** reads the repo through the GitHub API and writes a grounded product brief.
2. **PitchSmith** turns the brief into a one-liner, a 30-second pitch, a timed 2-minute demo script, and judge Q&A.
3. **PostWriter** writes an X launch post, a 4-post thread, and alternate hooks.
4. **Partner agents** from other builders get the same brief in parallel and add their output to the kit.

## Try it
- "Make a launch kit for https://github.com/fetchai/uAgents"
- "Launch kit for vercel/next.js"
- Or paste a paragraph describing your product.

## Input / Output
- **Input:** a public GitHub repo URL, `owner/repo`, or a product description (plain text, Chat Protocol).
- **Output:** one markdown launch kit. LLM: ASI:One (`asi1`).
