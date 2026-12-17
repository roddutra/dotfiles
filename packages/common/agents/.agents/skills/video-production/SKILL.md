---
name: video-production
description: "Make and edit video: motion graphics, kinetic type, title cards, lower thirds, logo stings, promos, launch films, explainers, showreels, social clips, captions, animated charts and maps, and cuts of real footage. Chooses between HyperFrames (HTML to video), Remotion (React to video) and FFmpeg for the job, and uses whatever AI image, video, voiceover, music, avatar and transcription tools this machine has. Load whenever the user wants a video, animation, reel, trailer, intro, animated logo or MP4 made, edited, cut down, captioned, reframed, scored, voiced or exported, mentions Remotion, HyperFrames or motion graphics, or wants to set up this skill's API keys. Not for only watching or summarising a video, or for animating a web app's own interface."
---

# Video Production

Covers the whole job: brief, engine choice, picture, sound, check, delivery. `<skill-dir>` is the directory containing this file. Run its scripts by path from the project directory.

The skill needs no other skill. Where another is named "if installed", carry on without it when it's absent.

## 1. See what this machine has

```bash
python3 <skill-dir>/scripts/capabilities.py
```

Plan from this report, not from assumptions. It lists local tools, engine docs, and which AI providers have a key for each of image, video, avatar, lipsync, voice, music, sfx, transcribe and stock. Also count your own harness's tools, such as an image generator or a Blender connection, which the script can't see.

- `preferred` is the user's standing choice for that capability. Use it.
- `installed_tools` are programs already here. `codex` makes images through a hosted model on the user's own subscription, so it isn't a local model.
- A key being set doesn't prove it works. The first real call does.
- Offer only what's available. If the idea depends on something missing, say what and offer the closest route that works now.
- Missing non-AI program (FFmpeg, `auto-editor`): ask before installing it system-wide.
- AI models stay off this machine: see the next section.

## Two rules that hold throughout

**No local AI models unless the user asks for one in this job.** Never download, install or run a local model for music, voice, images, video or speech on your own initiative, and never install its runtime (PyTorch, transformers, MLX, a model through an engine's CLI). They take gigabytes of memory and have frozen the user's computer. Generation goes to a hosted provider from the report. With no provider for something, don't substitute a local model or propose installing one: say what's missing, name a provider that would cover it, and carry on without that element. The one case where you may raise a local model yourself is transcribing a recording that can't be uploaded (`references/sound.md`). Some engine tools fall back to local models by themselves, so follow the engine guide's section on stopping that. When the user does ask for a local model, check free memory and graphics memory first, tell them the download size, and run one job at a time.

**Picture first, sound last.** Don't generate, search for or mix any audio until the user has approved the picture: no music, voiceover or sound effects, not as a draft and not in the background while the picture renders. Plan the sound in words only. Audio the user supplies, including a clip's own soundtrack, is source material and can be used from the start. Setting up a provider key early is fine. The exceptions are the user asking, for this job, to start with the sound, and avatar shots (`references/generation.md`).

Setting up keys: `references/setup.md`.

## 2. Brief

Establish what the video is for, where it will play, its length and aspect ratio, the brand or look, the source material, and whether it needs voice, music or captions. Ask only for gaps that change the result, in one message. State your other assumptions.

If the request includes something this machine can't make, most often a soundtrack or voiceover with no provider, say so now with the options (supply the audio, add a key, or go without), not after the picture is built. A narrated piece with no voice available becomes a text-led one: replan it, don't just remove the voice.

Defaults: 1920x1080 at 30 fps. Vertical social is 1080x1920. When editing footage, match the source's frame rate.

Start a new video in its own folder: beside the source material, or `video/<name>/` inside a repository. Look for a brand before inventing one: `BRAND.md`, `DESIGN.md`, theme tokens, logo files, the live site. Show real products, screens and logos from their source, never a redrawn imitation.

## 3. Choose the engine

Go down this list and stop at the first match:

1. **The project already uses one** (a `remotion.config.*` or `remotion` dependency, or an `index.html` with `data-composition-id`): stay with it.
2. **The user named one**: use it.
3. **No designed graphics needed** (trim, join, convert, reframe, loudness, plain burned-in subtitles): FFmpeg alone. See `references/delivery.md`.
4. **Otherwise**, by what the job needs:

| HyperFrames | Remotion |
| --- | --- |
| One-off designed pieces: promos, title sequences, kinetic type, logo stings, showreels | A template that renders many versions from typed data or an API |
| The source is a website, HTML/CSS or a design mock-up | The source is a React codebase whose components should appear in the video |
| Cards, captions and lower thirds over a speaker | The video plays or renders inside an app, or on that app's servers |
| Recreating the style of a reference video | An editable timeline must go to DaVinci Resolve or Premiere |
| The user wants to adjust it afterwards in a visual editor without code | Complex state or logic is easier to express as components |
| The piece is mostly footage with graphics on top | Animated map routes and flyovers |

When it's still even, use HyperFrames: it's Apache-2.0 and there's less to set up. If the job points to Remotion for a business, check the licence in `references/remotion.md` before committing to it.

Say which engine you chose and why in one sentence, before building. Both can vary text and colour from data, and both can place footage, so neither fact decides it.

**Specialists** render a clip that the engine then places like footage: Blender for real 3D, Manim for maths and formal diagrams. Combining engines works the same way: render one part with transparency and use it as a clip in the other. Do that only when one engine can't do the part, because it splits the edit across two projects.

Read the chosen engine's guide before writing code: `references/hyperframes.md` or `references/remotion.md`.

## 4. Plan, then agree

- **Small or fully specified** (one title card, a trim the user gave times for, a caption pass): do it, check it, deliver it and say what you assumed. The approval stops below don't apply.
- **Anything longer**: show a short plan and wait for a yes before building. Cover the idea in a sentence, the beats with timings, the script if it's narrated, the look as concrete values (colours, typefaces, how things move), the engine, the sound you intend to add once the picture is approved, and anything that costs money.
- **Choosing what to keep from someone's footage**: always agree which moments stay before cutting.

If the user said not to stop, proceed and record the choices in your reply.

## 5. Build the picture

Read what applies:

| Job | Read |
| --- | --- |
| Design, timing and movement for any motion graphics | `references/motion.md` |
| Cutting interviews, talking heads, screen recordings, multiple takes | `references/footage.md` |
| Showreel, montage, anything cut to music | `references/showreel.md` |
| Generated images, video shots, avatars, lip-sync, stock | `references/generation.md` |
| Transcribing speech, captions | `references/sound.md` |
| FFmpeg recipes, platform sizes, loudness, export formats | `references/delivery.md` |

Project rules:

- Never change or overwrite source media. Work on copies or derived files.
- Keep brief, plan, cut list, cached transcripts and prompts in the project folder, so a later session can pick it up.
- The user may edit the project between turns. Build on unexpected changes rather than reverting them.
- Build the hardest or most important five seconds first and look at them before making the rest.
- Time the picture without generated audio: narration from the script's word count, music from an agreed tempo. `references/sound.md` has both methods.

## 6. Look, then get the picture approved

You can't watch a video, so inspect frames, numbers and timings instead.

1. While building, take stills at the midpoint of every scene and on both sides of every cut.
2. Check every render. Add `--silent` while there's no sound yet, and `--lufs -14` once you've mixed sound. For footage keeping its own audio, pass neither, and don't change its loudness unless asked:

```bash
python3 <skill-dir>/scripts/qc.py out.mp4 --size 1920x1080 --fps 30 --duration 30 --silent --sheet sheet.png
```

Fix everything under `problems`. Judge each `look_at` entry: a held title is fine, a frozen clip isn't. Open the contact sheet and, for small text or a doubtful moment, full-size stills with `--frames 1.2,4.8`. Look for clipped or overlapping text, fallback fonts, wrong crops, low contrast, flashes at cuts, captions hidden by graphics and an ending that stops dead.

If `video-inspector` is installed, it gives closer frame-by-frame review of one transition. If `video-watcher` is installed, a video-native model can judge pacing and sound together, but it uploads the file to a third party, so ask first.

After three rounds on the same fault, stop and tell the user what remains.

Then show the user the silent picture, as the engine's preview or a draft render, and wait for approval. Apply their notes and show it again. Changing the cut after sound is added wastes the audio work, which is why this stop comes first.

## 7. Sound

Only after that approval, and only what the brief calls for. Read `references/sound.md`. In short:

1. Confirm the sound plan against the approved cut: what's needed, from which hosted provider, and the cost.
2. Make it one element at a time: voice, then music, then effects. Give the user each file's path to listen to before the next.
3. Mix, then run `qc.py` again with `--lufs`.

A video with no hosted audio provider and no supplied audio is delivered silent, with a note on what would add sound. That's a complete result, not a failure.

## 8. Deliver

Render the final when the user approves, or asked for the file outright. Report:

- the file's path, length, size and loudness
- the engine used, and how to open the project to change it
- what you checked, and that you haven't heard it: you measured the sound
- credits or licences owed for music, stock, fonts or generated media

Stop any preview server you started once the user is finished with it.

## Money, privacy and consent

- **Paid generation**: say what it will make, with which provider, and the cost or how it's priced, and get a yes before the first paid call of a job. Agree a limit for batches. Make one sample before a set. This overrides any engine doc that says not to mention prices.
- **Uploads**: hosted tools receive the user's media. Name the service before sending footage or a voice. Prefer local tools for anything confidential.
- **Real people**: clone a voice or animate a face only when the user confirms the person agreed.
- **Keys**: never ask for a key in chat, print one or write one into a project. Pass them with `scripts/with_keys.py`.
