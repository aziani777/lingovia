# Lip sync with LTX-2.3 on a rented GPU (test pipeline)

Makes the tutor's clips from one portrait and the voice file of each sentence. Tested on Youssef, bust framing 576x768.

1. `install.sh` on the pod (needs `HF_TOKEN` for Gemma): installs LTX-2, downloads the distilled model, the upscaler and Gemma.
2. `make_clips.py` on the pod: reads `/workspace/in/clips.json` and `/workspace/in/<clip>_long.wav`, writes `/workspace/out/<clip>.mp4`.
   Run with `S2=0.909375,0.421875,0.0 MODE=defer COMPILE=1 VAR=loop SUF=_long`.
   - `VAR=loop`: the portrait is the first and the last frame, so every clip starts and ends on the same pose.
   - `SUF=_long`: each clip is at least 97 frames (0.5 s of silence before the sentence, silence after). Shorter clips come out with a frozen mouth.
3. `assemble_demo.py`: cuts each clip once the tutor is back at rest with the mouth shut and still, and joins clips with a 3-frame dissolve.

Measured on an L40S: about 9 s of compute for a 4 s clip, 32 s for a 14 s clip at 576x1024.

## A whole level (tested on A0, Youssef, fr-en)

1. `build_list.py`: the clips of the level, split into shared clips. "Pour dire X, on dit" (learner's language, `n_…`) and the sentence itself (language learnt, `x_…`) are two clips, so each is filmed once and reused in every course.
2. `voice.py`: the voice of each clip, with 0.5 s of silence before and at least 97 frames in all.
3. `run_pod.sh` on the pod: `make_clips.py`, then `cut.py`.
4. `qc.py`: follows the face and measures how far the mouth opens while the tutor speaks. Under 6 the mouth is frozen, above 12 it is fine.
   About 5 % of the clips come out frozen: run them again with another `SEED` (`ONLY=list.json SEED=7`).
5. `lesson_preview.py THEME LESSON out.mp4`: a whole lesson joined end to end, to look at.

Measured on A0: 407 clips, 53 min of compute on an L40S (7.8 s per clip), 19 clips redone.

## Whole course (Youssef, fr-en, A0 to C2): what was learnt

- 2 883 clips, 177 min of useful video, all checked by `cutqc.py`.
- Only the shortest clips (97 frames) come out with a frozen mouth, about 1 in 8 of them. `run_pod.sh` now redoes those at 121 frames, then 145: that repairs them, where another seed often does not.
- 24 GB cards: `GEMMA_OFFLOAD=1 MODE=keep` (the text model does not fit otherwise). 48 GB cards: `MODE=defer COMPILE=1`, about a third faster.
- Clips and their list are in `assets/lessons_ltx/youssef/` on this branch. The app does not play them yet.

## Lips that stop while the voice goes on (found after the whole course was made)

`lipmove.py` follows the head over the whole picture and measures the movement of the lips against the sound.
With the portrait forced as the last frame (`VAR=loop`), the tutor goes back to that pose too early on long sentences and stands still,
mouth shut, while the voice goes on: 1 012 clips out of 2 883 (35 %), up to 86 % of the longest ones.

Tested on the 20 worst clips, against 40 production clips synced by fal (lips still for 10 % of the voice, stop 0.7 frame before the end):

| setting | lips still | stop before the end |
|---|---|---|
| `VAR=loop` (used for the course) | 29 % | 12.9 frames |
| `VAR=guide` (last frame as a soft guide, 0.7) | 20 % | 3.2 |
| `VAR=loop A2V=3` | 16 % | 6.3 |
| `VAR=guide A2V=3` | 11 % | 1.9 |

`VAR=guide A2V=3` is the setting to use: it still comes back to the starting pose, and costs about a quarter more compute.

## Course redone with `VAR=guide A2V=3` (1 201 clips)

`run_pod.sh` now makes the clips with that setting, checks each one with `cutqc.py` (lips against the sound) and
redoes the ones that fail with another seed, then with a softer last frame (`GS=0.4`), keeping the best take.

Whole course after the redo (2 883 clips), same measure as the fal reference:
lips still for 7 % of the voice (fal: 10 %), stop 0.4 frame before the end (fal: 0.7),
58 clips (2 %) still stop more than 0.3 s early or stall 0.5 s mid-sentence; they are listed by `lips` in `manifest.json`.
