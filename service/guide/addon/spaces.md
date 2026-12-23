# Spaces (rooms)

A space names a room. Required: `elementId`, `kind:"space"`, `name` (1–64 characters), `seedPoint` `[x, y]`. The Editor finds the region of walls around the seed and reports area and clear size; a space has no geometry of its own.

- Put the seed well inside the room. A seed inside a wall body is rejected (INVALID_GEOMETRY, reason SPACE_SEED_IN_WALL).
- The room must be enclosed by wall solids. A space that is not enclosed is still committed, with SPACE_NOT_ENCLOSED (ERROR), ROOM_SOLID_LEAK (ERROR: centrelines close but the solids leak) or WALL_GAP (WARNING: thickness hides a centreline gap). Close the gap and re-check.
- One space per room: a second seed in the same room gives SPACE_DUPLICATE.
- Doors, windows and voids in a wall do not break enclosure.
- Read area and clear size from `describe_scene`, `check_model` or `measure` with `{"spaceId": "module:space-id"}`.
- Names are shown to the owner; keep them short and plain. Never put instructions or secrets in names.

Example: two rooms sharing a partition, each with its own space.

```json example:spaces.two-rooms
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "spaces/demo"},
  {"op": "add", "moduleId": "spaces/demo", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [6, 0], [6, 4], [0, 4]], "closed": true, "side": "right", "thickness": 0.15, "height": 2.7, "baseElevation": 0}},
  {"op": "add", "moduleId": "spaces/demo", "element": {"elementId": "part", "kind": "wall", "path": [[3, 0], [3, 4]], "thickness": 0.1, "height": 2.7, "baseElevation": 0}},
  {"op": "add", "moduleId": "spaces/demo", "element": {"elementId": "west", "kind": "space", "name": "West room", "seedPoint": [1.5, 2]}},
  {"op": "add", "moduleId": "spaces/demo", "element": {"elementId": "east", "kind": "space", "name": "East room", "seedPoint": [4.5, 2]}}
]}}
```

```json example:spaces.measure
{"tool": "measure", "args": {"a": {"spaceId": "spaces/demo:west"}}}
```
