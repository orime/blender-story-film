---
name: blender-story-film
description: Turn a poem, narrative, storyboard, or visual brief into a rendered 3D short film with Blender Python. Use for procedural modeling, cinematic shot design, animated cameras, weather or physical action, editable .blend delivery, and an MP4 with optional narration and subtitles. Not for image slideshows or generic text-to-video prompting.
---

# Blender Story Film

Create a film in Blender, not a slide deck. The deliverables are an editable .blend, source/storyboard, and a decoded and checked MP4. This skill ships a procedural, low-poly starter; it does not promise photorealism or automatically invent good shots.

1. **Read the brief and the medium.** For existing narration or a song, verify its exact duration and spoken/sung cue points first. Keep text verbatim when requested; do not assume lyrics metadata proves something was actually sung. Decide aspect ratio, frame rate, visual references, and target duration.
2. **Storyboard meaningful beats.** Capture in each shot what changes, what the camera reveals, and how action continues over the cut. For poems, map every requested verse to an image or movement; several lines can share one scene unless the user requested a cut for each. Reserve close-ups for decisions or details (a leaking roof, a hand on an oar), not just for variety. Keep screen direction and light consistent across adjacent shots.
3. **Build and test.** Copy the sample storyboard to the target project and adapt it. Extend the procedural scene builder via a local Python callback for subject-specific geometry, rigs, and animation. Do not shoehorn non-river scenes into the supplied presets. Render a low-resolution test before committing to all frames. Use EEVEE for iteration; use Cycles for final shots when ray-traced lighting materially improves them and render time permits.
4. **Finish from the same timeline.** Export .blend plus numbered PNG frames from Blender. Assemble via FFmpeg with H.264 High, yuv420p, AAC, and faststart. Use separate SRT, selectable subtitles, or burned subtitles as appropriate. If there is no approved audio, use a verified silent render rather than pretending it has music. Generate narration or music only if requested and keep credentials and people’s media out of exported sources.
5. **Verify before calling it done.** Decode the entire MP4. Watch the first/last frames and the strongest cuts. Check motion continuity, story coverage, typography, timing, clipping, aspect ratio and actual encoded resolution. State what you verified. Do not publish or upload unless requested.

Read [the workflow reference](references/workflow.md) for commands, timing schema, presets, and the custom-builder interface. [README](README.md) is the public install and smoke test.
