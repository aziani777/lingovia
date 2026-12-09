# Lingovia tutor on LiveKit

The tutor that answers calls made with `?engine=livekit`: it hears the learner (speech recognition through LiveKit),
decides when they have finished (LiveKit's turn detector), asks Claude, and speaks with the tutor's Inworld voice.
The app hands it the instructions, the greeting and the voice at the start of each call.

## Put it online (LiveKit Cloud)

    brew install livekit-cli
    lk cloud auth                      # opens the browser: choose the Lingovia project
    cd agent
    cp .env.example .env.local         # then write the two keys in .env.local (never commit this file)
    lk agent create --secrets-file .env.local

Later, after a change to the code: `lk agent deploy`. To read what it says: `lk agent logs`.

## Settings (optional, as secrets)

- `TUTOR_MODEL` (default `claude-haiku-4-5`)
- `TUTOR_VOICE_MODEL` (default `inworld-tts-2-flash`)
- `TUTOR_STT_MODEL` (default `assemblyai/universal-streaming-multilingual`)
