"""Builds everything a call needs, with made-up keys and no network: run before each deployment.
    LIVEKIT_URL=wss://x LIVEKIT_API_KEY=k LIVEKIT_API_SECRET=s INWORLD_API_KEY=k ANTHROPIC_API_KEY=a uv run python tests/smoke.py"""
import asyncio
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import agent  # noqa: E402
from livekit.agents import AgentSession, TurnHandlingOptions, inference, llm  # noqa: E402
from livekit.plugins import inworld  # noqa: E402


async def main() -> None:
    session = AgentSession(
        stt=inference.STT(model=agent.STT_MODEL),
        llm=agent.brain(""),
        tts=inworld.TTS(model=agent.VOICE_MODEL, voice="v", speaking_rate=1.0),
        turn_handling=TurnHandlingOptions(turn_detection=inference.TurnDetector(), endpointing={"min_delay": 0.2, "max_delay": 1.5},
                                          preemptive_generation={"enabled": True, "preemptive_tts": True}),
    )
    for choice in ("", "dg", "aai", "flux"):
        e = agent.ears(choice, ["Thank you", "Hello"])
        assert e is not None, choice
    assert agent.ears("", []) is not None
    agent.Tutor("instructions", "learner")
    for choice in ("", "gemini", "direct"):
        assert agent.brain(choice) is not None, choice
    got: list[str] = []
    marks = agent.Marks(got.append)
    out = "".join(marks.feed(x) for x in ["Hello. [", "[phrase: Hello | Bon", "jour]] ok [[bye]]"]) + marks.rest()
    assert out == "Hello.  ok " and got == ["phrase: Hello | Bonjour", "bye"], (out, got)
    assert isinstance(session.llm, llm.LLM)
    print("smoke ok:", type(session.llm).__name__, agent.VOICE_MODEL, agent.STT_MODEL)


asyncio.run(main())
