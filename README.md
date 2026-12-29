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
2. **For a ready-made one,** append it from the Hero, Standard or Background file.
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

## Ready-made pieces

| Piece | For |
|---|---|
| Limestone block 320, 460 and 210 | Walls and chimneys |
| Thin slab 380 | Levelling a course, and steps |
| Hearth slab 620 | Hearths and floors |
| Fossil slab 300 | A flat stone full of shells |

Names, sizes and origins match in every file, so you can swap one level for another.

| Level | File | Faces on Limestone block 320 |
|---|---|---|
| Hero | `Limestone block - Hero.blend` | 242,400 |
| Standard | `Limestone block - Standard.blend` | 1,710 |
| Background | `Limestone block - Background.blend` | 10 |

![Layers and fossils, close up](images/close-up.jpg)

![Blocks fitted together in a wall](images/wall.jpg)

[Stone fireplace](https://github.com/StoryUniverseStudio/stone-fireplace) is built from it, one stone at a time.

## Getting the big files

`Limestone block - Hero.blend` (67 MB) is attached to the [release](https://github.com/StoryUniverseStudio/limestone-block/releases), and doesn't come with a clone. Either:

- **Use the tool:** put [Asset format](https://github.com/StoryUniverseStudio/asset-format) beside this folder and run `python3 asset-format/asset_tool.py fetch limestone-block`. It downloads the file and checks it.
- **Or by hand:** download from the release, change the dots in the name back to spaces (`Limestone block - Hero.blend`), and put it in this folder.

## Rebuilding it

The scripts that make these files are in `source`. From this folder, run:

```
blender -b --factory-startup --python-exit-code 1 -P source/build.py
```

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

- **1.0.0:** first version
