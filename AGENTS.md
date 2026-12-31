# Limestone block: notes for AI agents

An adjustable block of hand-split, layered limestone for Blender, from thin hearth slabs to building stone. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Limestone block.blend` | The adjustable model. The node group is called `Limestone block` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Limestone block.blend", link=False) as (src, dst):
    dst.node_groups = ["Limestone block"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Limestone block", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Length": 0.4, "Height": 0.09, "Out of square": 0.05, "Top right": (-0.012, 0.0, 0.0), "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Origin:** the middle of the block. Length runs along X, and Height along Z.
- **The front faces -Y.** The four corner settings move it along X and Z, and the rest of the block follows.
- **One closed surface.**
- **Attributes:** `bed`, `shell`, `wear`, `cavity` and `soot`, on points, 0 to 1.
- **Materials:** one slot, `Limestone`. The files hold plain placeholders on purpose.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `limestone-block/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
