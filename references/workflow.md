# Timeline and rendering workflow

`examples/jiangxue.json` is a starting point. Timings are in seconds; export is quantized to frames. The end of one shot is the start of the next. Captions use absolute seconds, with a strictly positive duration, no overlap, and must fit the complete film. For cues that straddle shots, place the cue on the shot where it starts.

| Field | Meaning |
|---|---|
| title | Project title |
| width, height, fps | Even dimensions; e.g. 1920×1080 at 24 fps |
| shots[].id | Unique shell-safe shot label, letters, numbers, underscore and hyphen |
| shots[].duration | Seconds; shot duration before quantization |
| shots[].preset | Built-in snow-river, snow-forest, hut-storm or a custom name |
| shots[].camera / target | Start and end 3D coordinates, two vectors each |
| shots[].lens | Focal length in mm, optional |
| shots[].captions | Array of absolute [start, end, text] cues |

New visual presets: pass `--builder /path/to/scenes.py`. Define a function `build_shot(scene, shot, start, end, helpers)`. It receives a blank Blender scene and frame range. Create, light and animate geometry; use the helper module for mesh, material and lights or write your own `bpy` functions. Return True when your builder created the scene; return False for known built-ins you want to keep. The runner supplies the scene camera from the JSON. See `examples/custom_scene.py` for the minimum callback.

Use no paid service to run the starter. Treat downloaded art/audio as optional and check licenses. Keep source local when working on unpublished content. Copy the storyboard and scene builder into the delivered project. If a custom builder imports other modules or needs external textures/models, include those alongside the project; otherwise the .blend remains editable but the Python build is not reproducible.

`run.py` gives one Blender scene per shot in the editable .blend and one global frame sequence. Blender writes PNGs first; FFmpeg only handles muxing, captions and encoding. Add a rig with actual animation, hold a landing frame in CG, or animate a wind-related element rather than simulating all motion through camera zoom. If a shot depends on a cloth or geometry-nodes simulation, bake it to disk or assure it evaluates deterministically before a batch.

Use `--preview` to preserve timing while using at most 640 horizontal pixels and lower samples. Use `--smoke` for a short check: each shot is capped at four frames, audio is omitted, and timing and captions are remapped. Do not present either as a full-resolution export.
