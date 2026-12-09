"""Lingovia tutor on LiveKit: hears the learner, decides when they have finished, asks Claude, speaks with the tutor's voice.
The app sends what this call needs (instructions, greeting, voice) right after it joins the room; nothing about a learner is stored here."""
import asyncio
import json
import logging
import os

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    RunContext,
    TurnHandlingOptions,
    cli,
    get_job_context,
    inference,
)
import openai as openai_sdk
from livekit.agents.llm import StopResponse, function_tool
from livekit.plugins import anthropic, inworld, openai

load_dotenv(".env.local")
log = logging.getLogger("tutor")
server = AgentServer()

MODEL = os.environ.get("TUTOR_MODEL", "anthropic/claude-haiku-5-5")
ROUTER_KEY = os.environ.get("INWORLD_ROUTER_KEY", "")


def brain():
    """Claude through Inworld's router (ten times cheaper per word than the direct line, and no silent thinking).
    Without a router key, Claude is asked directly."""
    if ROUTER_KEY:
        client = openai_sdk.AsyncClient(api_key="unused", base_url="https://api.inworld.ai/v1",
                                        default_headers={"Authorization": f"Basic {ROUTER_KEY}"})
        return openai.LLM(model=MODEL, client=client, max_completion_tokens=400, extra_body={"reasoning_effort": "none"})
    return anthropic.LLM(model="claude-haiku-4-5", caching="ephemeral", max_tokens=400)
VOICE_MODEL = os.environ.get("TUTOR_VOICE_MODEL", "inworld-tts-2-flash")
STT_MODEL = os.environ.get("TUTOR_STT_MODEL", "assemblyai/universal-streaming-multilingual")


class Tutor(Agent):
    """The five tools only show things on the learner's screen: each one is passed on to the app."""

    def __init__(self, instructions: str, learner: str) -> None:
        super().__init__(instructions=instructions)
        self._learner = learner

    def _show(self, name: str, args: dict) -> str:
        async def go() -> None:
            try:
                await get_job_context().room.local_participant.perform_rpc(
                    destination_identity=self._learner, method="lv.tool",
                    payload=json.dumps({"name": name, "args": args}), response_timeout=5)
            except Exception:
                log.warning("tool %s not delivered", name)
        asyncio.create_task(go())   # the tutor does not wait for the screen
        raise StopResponse()        # and is not asked to speak again: it has already said its sentence in this turn

    @function_tool
    async def show_phrase(self, context: RunContext, dutch: str, french: str) -> str:
        """Show a phrase and its meaning on the learner's screen.

        Args:
            dutch: The phrase in the language being learned.
            french: Its meaning in the learner's language.
        """
        self._show("show_phrase", {"dutch": dutch, "french": french})

    @function_tool
    async def show_correction(self, context: RunContext, said: str, correct: str, why: str) -> str:
        """Show a correction on the learner's screen.

        Args:
            said: What the learner said.
            correct: The correct sentence.
            why: Short reason, in the learner's language.
        """
        self._show("show_correction", {"said": said, "correct": correct, "why": why})

    @function_tool
    async def lesson_done(self, context: RunContext, praise: str) -> str:
        """Record that today's goal is reached. Does not end the call.

        Args:
            praise: What the learner did well.
        """
        self._show("lesson_done", {"praise": praise})

    @function_tool
    async def react(self, context: RunContext, reaction: str) -> str:
        """React with your face or hands.

        Args:
            reaction: smile, laugh, surprised, thinking, wink, nod, shake_head, wave, thumbs_up, ok, shrug, proud or oops
        """
        self._show("react", {"reaction": reaction})

    @function_tool
    async def hang_up(self, context: RunContext, reason: str) -> str:
        """End the call, only when the learner wants to stop.

        Args:
            reason: Why.
        """
        self._show("hang_up", {"reason": reason})


@server.rtc_session(agent_name="lingovia-tutor")
async def tutor(ctx: JobContext) -> None:
    ctx.log_context_fields = {"room": ctx.room.name}
    setup: asyncio.Future = asyncio.get_event_loop().create_future()

    def on_setup(reader, identity: str) -> None:
        async def read() -> None:
            try:
                data = json.loads(await reader.read_all())
                if not setup.done():
                    setup.set_result(data)
            except Exception:
                log.exception("setup not readable")
        asyncio.create_task(read())

    ctx.room.register_text_stream_handler("lv.setup", on_setup)   # before joining, so that it cannot be missed
    await ctx.connect()
    learner = await ctx.wait_for_participant()
    try:
        cfg = await asyncio.wait_for(setup, 15)
    except asyncio.TimeoutError:
        log.error("no setup received")
        return

    session = AgentSession(
        stt=inference.STT(model=STT_MODEL),
        llm=brain(),
        tts=inworld.TTS(model=VOICE_MODEL, voice=str(cfg.get("voice") or "Ashley"),
                        speaking_rate=max(0.7, min(1.3, float(cfg.get("speed") or 1)))),
        turn_handling=TurnHandlingOptions(
            turn_detection=inference.TurnDetector(),
            endpointing={"min_delay": 0.3, "max_delay": 2.0},
            preemptive_generation={"enabled": True, "preemptive_tts": True},
        ),
    )

    def send(topic: str, data: dict) -> None:
        async def go() -> None:
            try:
                await ctx.room.local_participant.send_text(json.dumps(data), topic=topic)
            except Exception:
                pass
        asyncio.create_task(go())

    @session.on("conversation_item_added")
    def on_item(ev) -> None:                # what each turn took, for our measurements (no words are sent)
        m = getattr(ev.item, "metrics", None)
        if not m:
            return
        d = m if isinstance(m, dict) else getattr(m, "__dict__", {})
        send("lv.metrics", {"role": getattr(ev.item, "role", ""), **{k: round(v, 3) for k, v in d.items() if isinstance(v, (int, float))}})

    async def on_end() -> None:
        try:
            u = session.usage
            log.info("usage %s", u)
        except Exception:
            pass
    ctx.add_shutdown_callback(on_end)

    await session.start(agent=Tutor(str(cfg.get("instructions") or ""), learner.identity), room=ctx.room)
    if cfg.get("greeting"):
        session.say(str(cfg["greeting"]), allow_interruptions=False)


if __name__ == "__main__":
    cli.run_app(server)
