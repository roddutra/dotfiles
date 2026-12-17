# Setup

## Keys and preferences

One optional file per machine: `~/.config/video-production/config.env`. Environment variables override it. The skill reads no project `.env` and no other skill's config.

```bash
python3 <skill-dir>/scripts/config.py init                  # create it, with every name commented out
python3 <skill-dir>/scripts/config.py set-key fal           # hidden prompt, or pipe a file on stdin
python3 <skill-dir>/scripts/config.py prefer voice elevenlabs
```

Getting a key in without it passing through the conversation, in order of preference:

1. A secret-entry tool in your harness that delivers a file: `config.py set-key <provider> < <file>`.
2. The user runs `set-key` in their own terminal, or edits the file.
3. A command that fetches it when needed: `FAL_KEY_CMD=op read op://Vault/item/field`. It can raise an approval prompt. If it fails, stop and tell the user rather than retrying.

| Provider | Variable | Covers | Docs index |
| --- | --- | --- | --- |
| fal | `FAL_KEY` | image, video, avatar, lipsync, voice, music, sfx, transcribe | <https://fal.ai/docs/llms.txt> |
| Replicate | `REPLICATE_API_TOKEN` | image, video, lipsync, voice, music, transcribe | <https://replicate.com/docs/llms.txt> |
| ElevenLabs | `ELEVENLABS_API_KEY` | voice, transcribe, sfx, music | <https://elevenlabs.io/docs/llms.txt> |
| Gemini | `GEMINI_API_KEY` | image, video, voice, music, transcribe | <https://aistudio.google.com/docs/llms.txt> |
| OpenAI | `OPENAI_API_KEY` | image, voice, transcribe | <https://platform.openai.com/docs/llms.txt> |
| Runway | `RUNWAYML_API_SECRET` | video, image, avatar, voice, music, sfx | <https://docs.dev.runwayml.com/llms.txt> |
| xAI | `XAI_API_KEY` | image, video, voice, transcribe | <https://docs.x.ai/llms.txt> |
| HeyGen | `HEYGEN_API_KEY` | avatar, lipsync, voice, video, translate, music, sfx | <https://developers.heygen.com/llms.txt> |
| Pexels | `PEXELS_API_KEY` | stock video and photos | <https://www.pexels.com/api/documentation/> |

If the user asks which to get: fal alone reaches the most kinds of media with one key, including music, voice and transcription. ElevenLabs is the one to add for the best voices and word-level transcripts. With neither, videos are delivered silent, because this skill doesn't run local audio models.

## Using a key

```bash
python3 <skill-dir>/scripts/with_keys.py fal,elevenlabs -- python3 make_shots.py
```

Adds only the named keys to that command. In the script, read them from the environment. Don't print headers or the environment.

## Engine docs

Each engine publishes detailed agent docs. Fetch them once per machine, with the user's agreement the first time, because it downloads third-party instructions and helper scripts:

```bash
python3 <skill-dir>/scripts/engines.py install              # both, or name one; rerun to update
```

They go to `~/.local/share/video-production/engines`, so they don't appear as separate skills. `capabilities.py` reports the `read_first` path of each. Without them, the guides in this folder are enough for ordinary work, and both engines have public docs.

Where an upstream doc conflicts with this skill on cost, consent or uploads, this skill wins. On syntax and commands, upstream wins.
