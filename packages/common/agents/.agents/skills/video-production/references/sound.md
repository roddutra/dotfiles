# Sound, Transcription and Captions

## Order of work

Sound starts after the user approves the picture (SKILL.md, "Picture first, sound last"). Until then, plan it in words and time the picture like this:

- **Narration**: lay scenes out from the script at 150 words a minute, plus half a second of air per sentence. After approval, generate the voice and adjust each scene's hold to the real lengths. Expect to move cuts by a few frames, not to recut.
- **Music-led pieces**: agree a tempo, build a beat grid from it (`showreel.md`) and cut the picture to the grid. After approval, find or generate a track at that tempo. If the user already has the track, cut to it from the start: it's source material.
- **Effects**: note in the cut list which visible events will carry one.

Transcribing recorded speech and writing captions aren't sound generation, so they can happen during the picture stage.

You can't hear the result. Measure it, say so, and have the user listen to each voice and track before the final render.

## Where sound comes from

In this order:

1. Audio the user supplies or already licenses.
2. A hosted provider from `capabilities.py`, using `preferred` when set.
3. Nothing. Deliver silent and say which provider would add it.

Never a local model unless the user asks for one in this job, and never an engine tool that might fall back to one (`hyperframes.md`). Look up the provider's current models and prices before the first call (`generation.md`), state the cost and get a yes.

| Need | Hosted routes |
| --- | --- |
| Voiceover | ElevenLabs, OpenAI, Gemini, xAI, HeyGen, Runway, or a speech model on fal or Replicate |
| Music | ElevenLabs, Gemini, Runway, a music model on fal or Replicate, or HeyGen's licensed catalogue |
| Sound effects | ElevenLabs, Runway, fal, or free libraries: Openverse (no account, credit CC BY sounds) and the effect sets both engines document |
| Transcription | ElevenLabs, OpenAI, Gemini, xAI, or a speech-to-text model on fal or Replicate |

Hosted calls return in seconds to a few minutes. Run them one at a time and wait for each. Don't start one in the background and move on.

## Music

- If the mood isn't settled, ask with two contrasting directions rather than choosing "upbeat". Generate one short sample of each before a full-length track.
- Request the approved cut's length plus a few seconds, at the agreed tempo, instrumental unless asked otherwise.
- Check the result before placing it: length, and tempo against the beat grid. Slide the track so a strong beat lands on the first cut, then recheck two later cuts.
- End on the track's ending or a clean fade, never an abrupt stop.
- Record title, source, prompt and licence. Don't use commercial tracks without a licence.

## Voiceover

- Write for the ear: short sentences, with numbers and abbreviations written as spoken.
- The script was agreed in the plan. Offer two or three voices reading the same opening line and let the user choose. Match the accent to the audience.
- Generate by paragraph, so a change doesn't mean redoing everything. Keep voice, model and settings the same throughout.
- Fit the picture to the voice by adjusting holds. Stretch speech by no more than 5 to 10%.

## Effects

Tie each one to something visible, and use few: about one every 2 s at most, with none on most text. Line up the loudest instant, not the start of the file, with the frame it belongs to. Vary repeated sounds. Prefer a library sound to a generated one.

## Mix

| Element | Level |
| --- | --- |
| Voice | the reference |
| Music under voice | 12 to 18 dB below it |
| Music alone | rises to nearly voice level |
| Effects | below the voice's peaks |

- Lower the music just before speech starts, and raise it over about half a second after.
- Roll off below 80 Hz on voice recordings. Use noise reduction lightly.
- Normalise once, on the finished mix: -14 LUFS and -1 dBTP for online video (`delivery.md`).
- Measure sections separately. A quiet end card or an effect louder than speech won't show in the overall figure.

## Transcription

Needed for cutting speech, captions, and timing graphics to words. Get word-level times, with fillers kept when you're cutting: tidied transcripts hide the "ums" you need to remove.

Use a hosted service from the report. It uploads the recording, so name the service first. With none configured, or for a confidential recording, ask the user to choose between adding a key and approving a local speech model, and give the model's download size. `whisper-cli` already on the machine with a model already downloaded is fine to use.

Cache each transcript beside its source. Fix names, products and jargon by hand, and confirm spellings you can't find in the project.

## Captions

- Burn in for social, where most viewing is muted. Supply an `.srt` as well for YouTube and accessibility.
- Social style: 1 to 4 words at a time, large, in the lower-middle third, clear of the platform's buttons. Standard subtitles: up to 2 lines of about 42 characters, 1 to 6 s each.
- Break at phrase boundaries. Never leave one shown for under about 0.3 s.
- Contrast comes from an outline, shadow or solid box, so it holds over any shot.
- Don't change the speaker's words to fit. Match the speaker's spelling conventions, or the brand's.
