# Limestone block

An adjustable block of hand-split, layered limestone for Blender, from thin hearth slabs to building stone.

![Six blocks and slabs](images/preview.jpg)

- **Real layers:** thin beds stand out along the broken sides, and the top and underside are natural rock surfaces
- **Fits its neighbours:** move each front corner to close the joints in a wall
- **Fossils:** shells on the flat faces
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Limestone block.blend`, or append the **Limestone block** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Give it materials. [Limestone](https://github.com/StoryUniverseStudio/limestone) is made to go with it.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length, Depth, Height | The size. Height is the thickness of the bed of rock |
| Bottom left, Bottom right, Top left, Top right | Move one corner of the front, to fit the block to the ones beside it |
| Seed | A different block for each number |
| Out of square, Broken corners, Edge chips | How rough the shape is |
| Split faces, Layers, Bed roughness | How rough the surface is |
| Fossils | Shells on the top and underside. Hero only |
| Soot | Smoke black on the front |
| Hero spacing, Depth spacing | How close the points are at Hero. Raise them when there are hundreds of blocks |
| Limestone | The material |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "limestone-block-320:Hero"
```

| Piece | For |
|---|---|
| Limestone block 320, 460 and 210 | Walls and chimneys |
| Thin slab 380 | Levelling a course, and steps |
| Hearth slab 620 | Hearths and floors |
| Fossil slab 300 | A flat stone full of shells |

Names, sizes and origins match at every level, so you can swap one level for another.

| Level | Faces on Limestone block 320 |
||---|---|
| Hero | 242,400 |
| Standard | 1,710 |
| Background | 10 |

![Layers and fossils, close up](images/close-up.jpg)

![Blocks fitted together in a wall](images/wall.jpg)

[Stone fireplace](https://github.com/StoryUniverseStudio/stone-fireplace) is built from it, one stone at a time.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. No images or other people's work were used. The model and the limestone in these pictures are made with Blender's own noise and patterns.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.0:** first version
