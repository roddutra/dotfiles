# Showreels and Montages

The reel's job is to make someone want to see more. Cut harder than feels comfortable.

## Before cutting

- Ask who it's for, what work they should hire or remember the person for, and the length. 60 to 90 s is usual, 30 s for social.
- Ask which pieces they're proudest of, which are off limits (client approval, confidentiality, credit), and what role they had in each.
- Ask whether they have a track. If so, get it and its licence now and cut to it. If not, agree a tempo and mood, cut to a beat grid, and source the track after the picture is approved (`sound.md`). Commercial tracks get muted or claimed on social platforms.

## Selects

1. Contact sheet every source with `qc.py --sheet`, with more tiles for long files.
2. Pull 2 to 6 s candidates. Note for each: source, in and out, subject, movement direction, dominant colour, energy from 1 to 5.
3. Keep roughly twice what fits, then cut the weakest. One poor shot lowers the rest.

## Structure

- **First 5 s**: the best shot, not a long logo animation. A name card can sit over it or come straight after.
- **Middle**: groups by kind of work or mood, with a change of pace between groups. Put the second-best piece about two-thirds through.
- **End**: a strong shot, then name, role and one contact detail held for at least 3 s.

## Cutting to music

- With a supplied track, find its beats and sections. With HyperFrames: `npx hyperframes beats` and `npx hyperframes audio <track> --only sections,onsets --json`. Otherwise use `librosa` in a throwaway environment.
- With no track yet, pick the tempo (100 to 128 BPM suits most reels) and plan sections in bars of four beats: an 8-bar opening, 16-bar groups, a 4-bar close.
- Either way, work out each beat's frame from its index: `round((offset + n * 60 / bpm) * fps)`. Adding a rounded beat length repeatedly drifts out of sync.
- Cut on strong beats and change group on section boundaries. Don't cut on every beat: two or four beats a shot, with bursts of one.
- Land action on the beat. The peak of the movement matters more than the edit point.
- Trim a supplied track at a phrase ending, or use its real ending.

## Joining shots

- Match movement direction, shape, colour or where the eye is looking.
- Use hard cuts by default. Save transitions for section changes.
- Mixed sizes and shapes: choose one treatment for the odd ones (crop, a designed frame, split screen) and use it throughout. No blurred copies of the clip as filler.
- Mixed frame rates: conform to one. Slow motion needs footage shot at a higher rate.

## Titles

Label each project with client or title and the role, small, in one consistent position, for at least 1.5 s. Use one type style. Check spelling of names with the user.

Build it on an engine timeline rather than in FFmpeg, since reels are updated every year. Keep `selects.json` and the cut list with the project for next time.
