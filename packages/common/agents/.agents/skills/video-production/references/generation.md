# Generated Images, Shots and Avatars

Choose the source in this order:

1. Real material the user has: footage, product screens, photos.
2. Something drawn in the engine: type, shapes, charts, interface mock-ups.
3. Stock, when a general real-world shot will do.
4. Generation, for what doesn't exist or can't be filmed.

Never generate a real product's interface, a logo, a chart or a testimonial. Draw text in the engine, because generated text can't be edited and often has errors.

## Choosing a tool

From `capabilities.py`: the `preferred` entry, then a tool in your own harness, then a configured hosted provider. A generator that runs a model on this machine is used only when the user asks for it in this job. With several providers, pick by what the shot needs: start and end frames, references, length, sound, aspect ratio, resolution.

With none available, say so, name one or two providers that would cover it, and continue with the parts that don't depend on it. Plan the scene to work with stills or drawn graphics meanwhile.

**Look up the current model before each job.** Names, limits and prices change monthly and your memory of them is out of date. Provider docs indexes are in `setup.md`. Live lists:

| Provider | Current models |
| --- | --- |
| fal | `GET https://api.fal.ai/v1/models?category=text-to-video` (no key needed). Categories include `text-to-image`, `image-to-image`, `image-to-video`, `video-to-video`, `audio-to-video`, `text-to-speech`, `text-to-audio`, `speech-to-text`. Prices: `/v1/models/pricing` |
| Replicate | <https://replicate.com/collections> |
| Runway | <https://docs.dev.runwayml.com/guides/models.md>, prices in `/guides/pricing.md` |
| Gemini | `GET https://generativelanguage.googleapis.com/v1beta/models` |
| ElevenLabs | `GET https://api.elevenlabs.io/v1/models` |
| OpenAI, xAI | `GET /v1/models` on their API |
| HeyGen | <https://developers.heygen.com/llms.txt> |

Aggregators (fal, Replicate) carry many vendors' models on one key, so check them before telling the user a model is out of reach.

## Images

- Make them larger than the frame if the camera will move across them.
- Ask for layers or transparency when parts need to move separately.
- For a set, fix the look with one approved image and use it as a reference for the rest.

## Video shots

- Start from an approved still and animate it. This controls composition and costs less than repeated text-to-video attempts.
- One subject, one action and one camera move per shot. Describe movement, not mood.
- Keep shots to 3 to 6 s and join them in the edit. Continue a shot from the last frame of the one before.
- Plan to use the middle, since starts and ends are often the weakest.
- Extract frames and look for changing faces, hands, text, object counts and physics before using a take.
- Conform to the project's size and frame rate (`delivery.md`). Generated clips are often 24 fps or an unusual size.

## Avatars and lip-sync

- Ask who presents and with which voice. Never pick a face on the user's behalf, and confirm consent for any real person.
- An avatar shot is made from its speech, so this is the one place voice comes before picture. Build and get approval for everything else first with a placeholder where the presenter goes, then agree the script and make the voice and the shot.
- Test the first sentence before generating the whole script.
- Frame the presenter with room for graphics. Cut away to other pictures, since a long unbroken avatar shot looks artificial.
- Tell the user when a platform requires AI content to be labelled.

## Calls

- Most video endpoints are queued: submit, save the job id to the project, then poll. After an interruption, check the job before submitting again, or it may be paid for twice.
- Download results straight away, because links expire. Save to the project's assets folder.
- Log each generation in `generations.json`: provider, model, prompt, inputs, seed, cost and file.
