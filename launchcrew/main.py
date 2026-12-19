"""Run all LaunchCrew agents in one Bureau so crew-internal hops are local and instant."""

from uagents import Bureau

from . import crew, pitch, post, scout

AGENTS = [crew.agent, scout.agent, pitch.agent, post.agent]


def main() -> None:
    bureau = Bureau(port=8000, agents=AGENTS)
    for a in AGENTS:
        print(f"{a.name:24} {a.address}")
    bureau.run()


if __name__ == "__main__":
    main()
