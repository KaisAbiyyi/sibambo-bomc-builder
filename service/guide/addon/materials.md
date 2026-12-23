# Materials and textures

A material is a colour, an opacity and an optional **texture**. The texture is a pattern at a real size in metres; the colour tints it. So `brick` with a red colour is red brick, and with white it is whitewashed brick. Joints and mortar keep their own grey.

| `key` | Use | One repeat (m) |
|---|---|---|
| `brick` | exposed brick, 4 × 8 bricks | 0.98 × 0.64 |
| `plaster` | painted or raw plaster | 2 × 2 |
| `concrete` | exposed concrete, screed | 2.4 × 2.4 |
| `stone` | natural stone cladding, river stone | 1.6 × 1.6 |
| `wood-plank` | decking, cladding, plank floor (boards run sideways) | 2.4 × 1.2 |
| `wood` | doors, beams, furniture (grain runs up) | 0.6 × 2.4 |
| `roof-tile` | clay or concrete tiles, 4 × 4 | 1 × 1.2 |
| `roof-metal` | ribbed metal sheet (ribs run up the slope) | 1 × 1 |
| `ceramic` | floor or wall tiles, 2 × 2 of 60 cm | 1.2 × 1.2 |
| `terrazzo` | terrazzo floor or top | 1 × 1 |
| `grass`, `gravel` | garden, drainage strip | 2 × 2, 1 × 1 |
| `paving` | paving blocks, 4 × 8 | 0.8 × 0.8 |

Form: `{"key": "brick", "size": [0.98, 0.64], "rotation": 0}`. `size` (0.05 to 20 m) and `rotation` (0 to below 360 degrees) are optional. Tiles of 30 cm are `ceramic` with `size: [0.6, 0.6]`. Turn boards upright with `rotation: 90`.

The pattern is placed for you: upright on walls, up the slope on roofs, and continuous across faces that lie in one plane. It stays with an object when you move it.

**Architecture** (`edit_model`): put `texture` in the module's material. `set_material` replaces the whole material, so send colour, opacity and texture together; leave `texture` out to remove it. The built-ins (`sib-…`) are plain. A material id used in several modules must be the same in all of them, texture included.

```json example:materials.walls
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "materials/demo", "materials": [
    {"materialId": "red-brick", "rgba": [186, 98, 70, 255], "opacity": 1, "texture": {"key": "brick"}},
    {"materialId": "tile-30", "rgba": [232, 226, 214, 255], "opacity": 1, "texture": {"key": "ceramic", "size": [0.6, 0.6]}}
  ]},
  {"op": "add", "moduleId": "materials/demo", "element": {"elementId": "floor", "kind": "slab", "role": "floor", "outline": [[0, 0], [4, 0], [4, 3], [0, 3]], "holes": [], "topElevation": 0, "thickness": 0.12, "materialId": "tile-30"}},
  {"op": "add", "moduleId": "materials/demo", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [4, 0], [4, 3], [0, 3]], "closed": true, "side": "right", "thickness": 0.15, "height": 2.7, "baseElevation": 0, "materialId": "red-brick"}},
  {"op": "add", "moduleId": "materials/demo", "element": {"elementId": "door", "kind": "opening", "hostElementId": "shell", "along": 1, "width": 0.9, "height": 2.1, "sillHeight": 0, "openingType": "door"}}
]}}
```

```json example:materials.change
{"tool": "edit_model", "args": {"changes": [
  {"op": "set_material", "moduleId": "materials/demo", "material": {"materialId": "red-brick", "rgba": [240, 238, 232, 255], "opacity": 1, "texture": {"key": "plaster"}}}
]}}
```

**Freeform** (`model_ops`): the `paint` action takes the same optional `texture`. `opacityU16` is 0 to 65535, `side` is `front`, `back` or `both`. Painting a group gives the material to every face inside that has none of its own.

```json example:deck.make
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "CREATE_RECTANGLE", "points": [[0, 0, 0], [3, 0, 0], [3, 0, 2], [0, 0, 2]], "normal": [0, 1, 0]}}]}, "save": {"face": "result.entityIds[0]"}}
```

```json example:deck.paint
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "paint", "selection": [{"type": "face", "id": "$face"}], "name": "Teak deck", "rgba": [176, 126, 80, 255], "opacityU16": 65535, "side": "both", "texture": {"key": "wood-plank"}}}]}}
```

**Good taste.** Choose three or four materials for a house: one main wall, one accent, one roof, one floor. Use muted colours; a pure `[255, 0, 0]` looks false. Use the same material for the same job everywhere. After painting, look with `render_view`: if a pattern looks too large or too small, change `size`. Reading tools name materials but not their colour or texture, so keep a list of what you set.
