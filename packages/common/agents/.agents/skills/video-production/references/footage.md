# Editing Footage

For interviews, talking heads, podcasts, tutorials, screen recordings and multiple takes. Adapted in part from [video-use](https://github.com/browser-use/video-use) (MIT, Browser Use).

## Order of work

1. **Inventory.** `ffprobe` every source: length, size, frame rate (and whether it varies), rotation, audio tracks, colour. Build a contact sheet of each with `qc.py --sheet`.
2. **Transcribe** anything with speech at word level (`sound.md`). Cache it beside the source and reuse it.
3. **Read the transcript** and note retakes, slips, strong lines and natural structure. Look at frames only where the words don't settle a choice.
4. **Propose the cut** in plain language: what stays, the order, the length, the graphics, the sound. Wait for a yes.
5. **Write a cut list**, then assemble.
6. **Grade, graphics, captions, sound**, in that order.
7. **Check every join**: stills just before and after, and listen by measurement (`qc.py`, or a waveform image).

## Cut list

Keep it as `edit/cuts.json`, one entry per kept range: source, start, end, the words spoken and why it's in. It's what you revise when the user gives notes, so never re-derive the edit from the render.

## Cutting speech

- Cut between words, never inside one. Leave 30 to 200 ms of padding, since transcript times drift by 50 to 100 ms.
- Silences over 0.4 s are the cleanest places to cut. Under 0.15 s is usually mid-phrase.
- Keep some breaths. Removing every pause sounds robotic.
- Hold on reactions: the laugh after the line is part of it.
- Cover a jump cut with a cutaway or a 10 to 15% punch-in, or leave it when the style allows.
- Let sound lead or trail the picture by a few frames at scene joins.

## Assembly

Put the clips on an engine timeline when the user may want to adjust them or graphics sit on top. Use FFmpeg for a straight assembly.

With FFmpeg, these prevent faults that are easy to miss:

- Fade audio in and out by about 30 ms at each join, or it clicks.
- Conform all segments to one size, frame rate, pixel format and sample rate before joining. Convert variable frame rate to constant first.
- Extract segments with the grade applied, then join. Don't re-encode the whole video for each change.
- Shift overlays with `setpts=PTS-STARTPTS+<start>/TB`, or they show their middle.
- Recalculate caption times for the edited timeline.
- Add captions last, above every overlay.

HyperFrames' upstream docs include `transcript-cut.mjs`, which removes fillers, silences and chosen ranges from one file using a word-level transcript. `auto-editor` does a fast silence pass when installed.

## Screen recordings

Zoom to what's being used, and never below one source pixel per output pixel. Speed up typing and loading. Cover personal details, notifications and keys with a solid shape, because blur can be reversed.

## Colour

Fix exposure and white balance per shot before any look, matching neighbouring shots. Change one thing, look at a frame, repeat. Check skin tones. Leave the colour alone if nobody asked and nothing is wrong. Phone footage in HDR needs converting to SDR (`delivery.md`).
