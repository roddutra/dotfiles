# Remotion

Renders React components to video, one frame at a time.

If `capabilities.py` shows `docs_installed: true`, read the `read_first` file and the `REFERENCE.md` files it routes to: they're more detailed and current than this page. Otherwise use this page plus <https://www.remotion.dev/docs>, where adding `.md` to a page's address gives plain Markdown, and offer to fetch the full docs (`setup.md`) for anything beyond a simple piece.

## Licence

Free for individuals, non-profits and for-profit organisations of up to 3 people. Larger companies need a paid licence: <https://www.remotion.dev/docs/license>. Raise it once, before choosing Remotion for a business whose size you don't know. Don't answer for them. If they'd need a licence and don't want one, use HyperFrames.

## Commands

| Step | Command |
| --- | --- |
| New project | `npx create-video@latest --yes --blank --no-tailwind <dir>` |
| Add a package at the matching version | `npx remotion add @remotion/media` |
| Show the user | `npx remotion studio` (`--no-open` prints the address) |
| List compositions | `npx remotion compositions` |
| See one frame | `npx remotion still <id> out/f.png --frame=45` |
| See several | `npx remotion render <id> out/frames --frames=0,45,90 --image-format=png` |
| Render | `npx remotion render <id> out/video.mp4` |
| Render a version | add `--props=./props.json` |
| With transparency | `--image-format=png --pixel-format=yuva444p10le --codec=prores --prores-profile=4444`, to `.mov` |

Always name the composition: without an id, the command waits for input.

## Rules

- Everything that moves comes from `useCurrentFrame()` and `interpolate()` or a spring. CSS transitions, CSS animations and Tailwind animation classes don't render correctly.
- Clamp both ends of `interpolate()` with `extrapolateLeft` and `extrapolateRight`, or values run past the range.
- Write times as `seconds * fps`, with `fps` from `useVideoConfig()`.
- Files go in `public/` and load through `staticFile()`. Use `<Video>` and `<Audio>` from `@remotion/media`, not the HTML elements, so rendering waits for each frame.
- No unseeded randomness. Use `random(seed)` from `remotion`.
- Load fonts with `@remotion/google-fonts` or `@remotion/fonts`, so frames wait for them.
- Use `TransitionSeries` when clips follow one another, and independent sequences when each has its own start.
- For templates, give the composition a Zod schema and default props, and set length from the data with `calculateMetadata`.
- Keep timing and style values written inline on the element, which keeps them editable in Studio.
- Templates: before handing over, render three or four versions, including the longest name and the emptiest record. "Approval" means those samples. Ask before any batch render, and agree where it runs and where customer data goes.

A default Remotion build tends to look like a web page in motion. Settle the look with `motion.md` before writing components.
