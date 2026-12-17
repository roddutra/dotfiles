# HyperFrames

Renders HTML to video by seeking a paused GSAP timeline one frame at a time. Needs Node.js 22.19+ and FFmpeg.

If `capabilities.py` shows `docs_installed: true`, read the `read_first` file and follow its routing table: it's more detailed and current than this page. Its neighbours (`/hyperframes-cli`, `/media-use` and so on) are sibling folders there, not loaded skills, so open their `SKILL.md` by path. Otherwise use this page plus `npx hyperframes docs <topic>` and <https://hyperframes.heygen.com>, and offer to fetch the full docs (`setup.md`) for anything beyond a simple piece.

## Commands

| Step | Command |
| --- | --- |
| New project | `npx hyperframes init <dir> --skip-skills` |
| Capture a website as source | `npx hyperframes capture <url> --json` |
| Find a ready-made effect, caption style or chart | `npx hyperframes catalog --query "<what>" --json`, then `add` |
| Gate after edits | `npx hyperframes check --json` |
| See frames | `npx hyperframes snapshot --at 1.5,4` |
| Show the user | `npx hyperframes preview --background` |
| Render | `npx hyperframes render --quality looks -o out.mp4` (`draft`, `delivery`) |
| Problems with the machine | `npx hyperframes doctor --json` |

With the upstream docs installed, run the CLI through their launcher instead of plain `npx`, as they describe. In a project received from someone else this matters: the launcher ignores that project's own npm settings.

Use the CLI's own `--help` when a flag is refused. Versions move quickly.

## Contract

- The root element has `data-composition-id`, `data-width`, `data-height` and `data-duration` in seconds. The duration is the video's length.
- Every timed element has `class="clip"`, `data-start` and `data-duration`. Paint order is `z-index`.
- Each composition builds one paused timeline and registers it: `window.__timelines["<composition id>"] = tl`.
- What's visible depends only on timeline time. No `Date.now()`, unseeded `Math.random()`, timers, network fetches or `repeat: -1`.
- Never tween `display`, `visibility` or `autoAlpha` on a `.clip`. Animate a child.
- Don't set a CSS `transform` on an element GSAP transforms. Animate transforms, not `left`, `top`, `width` or `height`.
- Never play, pause or seek media yourself. A `<video>` is `muted` unless it has `data-has-audio="true"`. Every `<audio>` needs an `id`.
- Footage is a `<video class="clip">` with `data-start`, `data-duration` and `data-media-start` (where in the source it begins). Time the `<video>`, not a wrapper. Move or scale a wrapper inside the clip, never the timed element.
- Fonts other than the bundled ones need an `@font-face` pointing at a file in the project.
- One scene per file in `compositions/`, with its styles, markup and script inside `<template>`. Host id, scene root and timeline key all match.
- Use `fromTo` rather than `from` inside scenes, so seeking backwards stays correct.

Keep copy, colours and swappable media as composition variables so the user can change them in the editor.

## Stopping automatic local models

Several HyperFrames media commands choose a source by themselves, and with no HeyGen sign-in they install and run local models: MusicGen with PyTorch for music, Kokoro for voice, FLUX for images, LTX for video, whisper.cpp or Parakeet for transcripts. That breaks this skill's rule on local models, so:

- Don't run the audio engine (`audio.mjs`) or `media-use resolve --type voice|image|video` without an explicit hosted `--provider`.
- For music through the audio engine, set `bgm.mode` to `retrieve` (catalogue only, skipped when not signed in) or `none`. Never leave it unset, which generates locally.
- Don't run `tts`, `transcribe`, `remove-background` or `models install` unless the user asked for that local model.
- `beats` and `audio <file> --only ...` only analyse an existing file. They're fine to run.
- Outside those commands, fetch media yourself from a provider in `capabilities.py` and place the file in `assets/`.

Where the upstream docs say the engine "falls back on its own", treat that as something to prevent.

## Things to raise with the user

- **Usage data**: the CLI sends usage events to HeyGen, linked to their account when signed in. Before the first `hyperframes` command of a job, tell the user that and ask whether to turn it off. If yes, set `HYPERFRAMES_NO_TELEMETRY=1` on every command.
- **Plan usage**: `usage --json` reads the coding tool's sign-in file. It isn't needed to make a video, so run it only if the user asks.
- **HeyGen sign-in**: optional (`npx hyperframes auth login`, checked with `auth status`). Separate from a `HEYGEN_API_KEY`, which bills API credits instead. It adds a music and asset catalogue, voices and paid generation. Offer it only when the job needs those and the tools already on the machine don't cover them. Choose media sources from `capabilities.py` first, and never treat a missing sign-in as a reason to generate locally.
