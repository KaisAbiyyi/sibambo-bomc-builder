# Openings (doors, windows, voids)

An opening cuts a wall. Required: `elementId`, `kind:"opening"`, `hostElementId` (a wall in the same module), `along`, `width`, `height`, `sillHeight`, `openingType` (`door`, `window`, `void`). Optional: `swing`, `materialId`.

- `along`: distance in metres **along the host wall's path from its first point** to the opening's near edge. It spans `along` … `along + width` and must lie inside one straight segment of the host path: crossing a corner is rejected (reason OPENING_ACROSS_VERTEX), running past the end too (OPENING_OUTSIDE_HOST). On a closed loop, measure from the first path point around the loop.
- `sillHeight`: height of the opening's bottom above the wall foot (0 for doors). `sillHeight + height` must stay below the wall height (INVALID_GEOMETRY, reason OPENING_NO_HEAD).
- `door`: `swing` is `{"hinge":"start"|"end","side":"left"|"right"}` (default start/left). A door narrower than 0.70 m or lower than 1.90 m is committed with a DOOR_CLEARANCE warning. In 3D the leaf is always shown closed in its frame; the floor plan shows the leaf and swing arc from swing.
- `window`: use a sill, typically 0.9 m, height 1.2 m.
- `void`: a plain cut without a frame, for passages.
- Add the host wall first (same call or earlier). Removing a wall that hosts openings needs `cascade:true`.
- If you move or shorten a wall, check that its openings still fit; update `along` as needed.

Example: a door and a window on the south wall of a closed room (south wall is the first segment, from `[0,0]` to `[5,0]`).

```json example:openings.door-window
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "openings/demo"},
  {"op": "add", "moduleId": "openings/demo", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [5, 0], [5, 4], [0, 4]], "closed": true, "side": "right", "thickness": 0.15, "height": 2.7, "baseElevation": 0}},
  {"op": "add", "moduleId": "openings/demo", "element": {"elementId": "door", "kind": "opening", "hostElementId": "shell", "along": 0.8, "width": 0.9, "height": 2.1, "sillHeight": 0, "openingType": "door", "swing": {"hinge": "start", "side": "left"}}},
  {"op": "add", "moduleId": "openings/demo", "element": {"elementId": "window", "kind": "opening", "hostElementId": "shell", "along": 2.6, "width": 1.2, "height": 1.2, "sillHeight": 0.9, "openingType": "window"}}
]}}
```

```json example:openings.verify
{"tool": "get_floor_plan", "args": {"moduleId": "openings/demo", "cutHeight": 1.0}}
```
