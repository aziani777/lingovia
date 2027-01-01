# Lip sync with LTX-2.3 on a rented GPU (test pipeline)

Makes the tutor's clips from one portrait and the voice file of each sentence. Tested on Youssef, bust framing 576x768.

1. `install.sh` on the pod (needs `HF_TOKEN` for Gemma): installs LTX-2, downloads the distilled model, the upscaler and Gemma.
2. `make_clips.py` on the pod: reads `/workspace/in/clips.json` and `/workspace/in/<clip>_long.wav`, writes `/workspace/out/<clip>.mp4`.
   Run with `S2=0.909375,0.421875,0.0 MODE=defer COMPILE=1 VAR=loop SUF=_long`.
   - `VAR=loop`: the portrait is the first and the last frame, so every clip starts and ends on the same pose.
   - `SUF=_long`: each clip is at least 97 frames (0.5 s of silence before the sentence, silence after). Shorter clips come out with a frozen mouth.
3. `assemble_demo.py`: cuts each clip once the tutor is back at rest with the mouth shut and still, and joins clips with a 3-frame dissolve.

Measured on an L40S: about 9 s of compute for a 4 s clip, 32 s for a 14 s clip at 576x1024.
