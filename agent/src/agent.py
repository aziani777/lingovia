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
    TurnHandlingOptions,
    cli,
    get_job_context,
    inference,
    llm,
)
import openai as openai_sdk
from livekit.plugins import anthropic, inworld, openai

load_dotenv(".env.local")
log = logging.getLogger("tutor")
server = AgentServer()

MODEL = os.environ.get("TUTOR_MODEL", "anthropic/claude-haiku-5-5")
VOICE_MODEL = os.environ.get("TUTOR_VOICE_MODEL", "inworld-tts-2-flash")
STT_MODEL = os.environ.get("TUTOR_STT_MODEL", "deepgram/nova-3")
EARS = {"dg": "deepgram/nova-3", "aai": "assemblyai/universal-streaming-multilingual", "flux": "deepgram/flux-general-multi"}


def ears(choice: str = "", terms: list | None = None):
    """The listening. A learner answers with one or two words of the language they are learning, said with an accent:
    the words of the lesson are given to the listening model, so that it expects them and does not drop them."""
    model = EARS.get(choice, STT_MODEL)
    words = [str(t)[:60] for t in (terms or []) if str(t).strip()][:40]
    spare = "assemblyai/universal-streaming-multilingual"
    if model.startswith("deepgram/"):
        extra = {"keyterm": words} if words else {}
        return inference.STT(model=model, language="multi", extra_kwargs=extra,
                             fallback=[{"model": spare, "extra_kwargs": {"keyterms_prompt": words} if words else {}}])
    return inference.STT(model=model, extra_kwargs={"keyterms_prompt": words} if words else {})
ROUTER_KEY = os.environ.get("INWORLD_ROUTER_KEY") or os.environ.get("INWORLD_API_KEY", "")   # one Inworld key can serve the voice and the router
# the app may ask for another model for one call (?brain=...), to compare them
MODELS = {"claude": "anthropic/claude-haiku-5-5", "haiku45": "anthropic/claude-haiku-4-5-20251001", "gemini": "google-ai-studio/gemini-3.5-flash-lite",
          "gemini2": "google-ai-studio/gemini-2.5-flash-lite", "openai": "openai/gpt-5.4-nano", "mistral": "mistral/mistral-small-latest"}


def brain(choice: str = ""):
    """Claude through Inworld's router (ten times cheaper per word than the direct line, and no silent thinking).
    If the router refuses (a key without that right, a breakdown), Claude is asked directly, so the call goes on."""
    direct = anthropic.LLM(model="claude-haiku-4-5", caching="ephemeral", max_tokens=400) if os.environ.get("ANTHROPIC_API_KEY") else None
    if not ROUTER_KEY or choice == "direct":
        return direct
    client = openai_sdk.AsyncClient(api_key="unused", base_url="https://api.inworld.ai/v1",
                                    default_headers={"Authorization": f"Basic {ROUTER_KEY}"})
    router = openai.LLM(model=MODELS.get(choice, MODEL), client=client, max_completion_tokens=400, extra_body={"reasoning_effort": "none"})
    return llm.FallbackAdapter([router, direct], attempt_timeout=6.0) if direct else router


# What the tutor shows on the learner's screen is written inside its own sentence, as a marker: [[phrase: Hello | Bonjour]].
# A marker is taken out before the words are spoken and passed on to the app. The model answers once per turn: asking it to "call a
# tool" made it stop after two words and wait for the result, so the learner heard a silence.
MARKS = {"phrase": ("show_phrase", ["dutch", "french"]), "fix": ("show_correction", ["said", "correct", "why"]),
         "react": ("react", ["reaction"]), "done": ("lesson_done", ["praise"]), "bye": ("hang_up", ["reason"])}


class Marks:
    """Takes [[...]] markers out of a text that arrives in pieces."""

    def __init__(self, found) -> None:
        self.buf, self.found = "", found

    def feed(self, text: str) -> str:
        self.buf += text
        out = ""
        while True:
            i = self.buf.find("[[")
            if i < 0:
                keep = 1 if self.buf.endswith("[") else 0          # the next piece may start the marker
                out += self.buf[:len(self.buf) - keep]
                self.buf = self.buf[len(self.buf) - keep:]
                break
            out += self.buf[:i]
            j = self.buf.find("]]", i)
            if j < 0:
                self.buf = "" if len(self.buf) - i > 400 else self.buf[i:]   # never closed: dropped rather than read aloud
                break
            try:
                self.found(self.buf[i + 2:j])
            except Exception:
                log.exception("marker")
            self.buf = self.buf[j + 2:]
        return out

    def rest(self) -> str:
        rest, self.buf = self.buf, ""
        return "" if rest.startswith("[[") else rest


class Tutor(Agent):
    def __init__(self, instructions: str, learner: str) -> None:
        super().__init__(instructions=instructions)
        self._learner = learner

    def _show(self, raw: str) -> None:
        name, _, rest = raw.partition(":")
        spec = MARKS.get(name.strip().lower())
        if not spec:
            return
        parts = [x.strip() for x in rest.split("|")] if rest.strip() else []
        payload = json.dumps({"name": spec[0], "args": {k: (parts[n] if n < len(parts) else "") for n, k in enumerate(spec[1])}})

        async def go() -> None:
            try:
                await get_job_context().room.local_participant.perform_rpc(
                    destination_identity=self._learner, method="lv.tool", payload=payload, response_timeout=5)
            except Exception:
                log.warning("marker %s not delivered", spec[0])
        asyncio.create_task(go())   # the tutor does not wait for the screen

    async def llm_node(self, chat_ctx, tools, model_settings):
        marks = Marks(self._show)
        async for chunk in Agent.default.llm_node(self, chat_ctx, tools, model_settings):
            if isinstance(chunk, str):
                text = marks.feed(chunk)
                if text:
                    yield text
            elif isinstance(chunk, llm.ChatChunk) and chunk.delta and chunk.delta.content:
                chunk.delta.content = marks.feed(chunk.delta.content)
                yield chunk
            else:
                yield chunk
        rest = marks.rest()
        if rest:
            yield rest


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
        stt=ears(str(cfg.get("ears") or ""), cfg.get("terms") or []),
        llm=brain(str(cfg.get("brain") or "")),
        # one voice in both languages: less randomness, so that it does not drift when the tutor switches language
        tts=inworld.TTS(model="inworld-tts-2" if cfg.get("steady") == "2" else VOICE_MODEL, voice=str(cfg.get("voice") or "Ashley"),
                        speaking_rate=max(0.7, min(1.3, float(cfg.get("speed") or 1))),
                        temperature=0.6, **({"delivery_mode": "STABLE"} if cfg.get("steady") in ("1", "2") else {})),
        turn_handling=TurnHandlingOptions(
            turn_detection=inference.TurnDetector(),
            endpointing={"min_delay": 0.2, "max_delay": 1.5},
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

    def used() -> list:
        """What the call has used so far (tokens, characters spoken, seconds heard), so that its cost is counted, not guessed."""
        out = []
        try:
            for u in session.usage.model_usage:
                d = u.model_dump() if hasattr(u, "model_dump") else dict(getattr(u, "__dict__", {}))
                out.append({k: (round(v, 2) if isinstance(v, float) else v) for k, v in d.items()
                            if k in ("type", "model") or (isinstance(v, (int, float)) and not isinstance(v, bool) and v)})
        except Exception:
            pass
        return out

    @session.on("conversation_item_added")
    def on_item(ev) -> None:                # what each turn took, for our measurements (no words are sent)
        m = getattr(ev.item, "metrics", None)
        if not m:
            return
        d = m if isinstance(m, dict) else getattr(m, "__dict__", {})
        send("lv.metrics", {"role": getattr(ev.item, "role", ""), "use": used(), **{k: round(v, 3) for k, v in d.items() if isinstance(v, (int, float))}})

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
