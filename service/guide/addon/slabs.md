# Slabs (floors, ceilings, flat roofs)

Required: `elementId`, `kind:"slab"`, `outline` (≥ 3 plan points, simple polygon, no repeated first point), `thickness` 0.01–5, `topElevation`. Optional: `holes` (rings strictly inside the outline, not touching each other), `role` (`floor` default, `ceiling`, `roof-flat`), `materialId`.

- The slab fills `topElevation − thickness` … `topElevation`. A floor with top 0 and thickness 0.2 lies below the ground line, so walls with `baseElevation: 0` stand on it.
- Upper floor: create a second module (`house/first`) with `transform` lifting it, or use one module and `topElevation` 3.0. Keep walls' `baseElevation` equal to the slab top they stand on (WALL_BASE_MISMATCH).
- Ceiling or roof: `role:"ceiling"`/`"roof-flat"` and `topElevation` at the wall top.
- Holes make stair or shaft voids. A hole outside the outline, touching it or another hole is rejected (INVALID_GEOMETRY, reason SLAB_SELF_INTERSECTS).
- Two slabs that overlap in plan and height give SLAB_OVERLAP; split them.
- Slabs do not need to touch walls, but match the outline to the room (inner face) for a clean plan.

Example: a floor with a stair void, and a flat roof.

```json example:slabs.floor-roof
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "slabs/demo"},
  {"op": "add", "moduleId": "slabs/demo", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [6, 0], [6, 5], [0, 5]], "closed": true, "side": "right", "thickness": 0.2, "height": 2.8, "baseElevation": 0}},
  {"op": "add", "moduleId": "slabs/demo", "element": {"elementId": "floor", "kind": "slab", "outline": [[0, 0], [6, 0], [6, 5], [0, 5]], "holes": [[[4.5, 0.5], [5.5, 0.5], [5.5, 3.0], [4.5, 3.0]]], "thickness": 0.2, "topElevation": 0, "role": "floor"}},
  {"op": "add", "moduleId": "slabs/demo", "element": {"elementId": "roof", "kind": "slab", "outline": [[-0.2, -0.2], [6.2, -0.2], [6.2, 5.2], [-0.2, 5.2]], "thickness": 0.15, "topElevation": 2.95, "role": "roof-flat"}}
]}}
```

```json example:slabs.verify
{"tool": "check_model", "args": {"moduleId": "slabs/demo"}}
```
