# Quickstart

The owner starts the local service, opens an authoring document and presses **Hubungkan agent**. Work in that document; there is no separate draft and no save or export tool (the owner saves).

1. `describe_scene`: revision, mode, existing modules, the owner's selection.
2. `read_guide()` and the topics you need.
3. Build with `edit_model` (architecture) or `model_ops` (freeform). Metres everywhere.
4. Read the receipt: `findings.new` and `findings.totals`. Fix every ERROR.
5. Verify with `check_model`, `get_floor_plan`, `describe_element`.

Architecture lives in **modules** with ids like `house/ground`. Module coordinates: x, y on the plan, **z up**. A plan point is `[x, y]`; heights are separate numbers. One `edit_model` call applies all its changes or none, as one undo entry. Walls that share endpoints, T-junctions or crossings join automatically, so draw one continuous or closed wall rather than separate boxes.

```json example:quickstart.room
{"tool": "describe_scene", "args": {}}
```

```json example:quickstart.room-build
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "house/ground", "name": "Ground floor"},
  {"op": "add", "moduleId": "house/ground", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [4, 0], [4, 3], [0, 3]], "closed": true, "side": "right", "thickness": 0.15, "height": 2.7, "baseElevation": 0}},
  {"op": "add", "moduleId": "house/ground", "element": {"elementId": "floor", "kind": "slab", "outline": [[0, 0], [4, 0], [4, 3], [0, 3]], "thickness": 0.2, "topElevation": 0}},
  {"op": "add", "moduleId": "house/ground", "element": {"elementId": "living", "kind": "space", "name": "Living", "seedPoint": [2, 1.5]}}
]}}
```

```json example:quickstart.room-check
{"tool": "check_model", "args": {"minSeverity": "WARNING"}}
```

A closed counter-clockwise path with `side: "right"` makes the path the room's **inner** face: the room is exactly 4 × 3 m clear and the wall grows outward.
