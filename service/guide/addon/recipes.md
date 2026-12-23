# Recipes

Complete builds (metres, module-local, z up). After each, run `check_model` and `get_floor_plan`.

## 1. One room (4 × 3 m, door, window, floor, space)
The path is the clear inner face (counter-clockwise, `side:"right"`). The door is on the south wall, 1 m from the start point.

```json example:recipe-room
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "room/ground", "name": "Room"},
  {"op": "add", "moduleId": "room/ground", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [4, 0], [4, 3], [0, 3]], "closed": true, "side": "right", "thickness": 0.15, "height": 2.7, "baseElevation": 0}},
  {"op": "add", "moduleId": "room/ground", "element": {"elementId": "door", "kind": "opening", "hostElementId": "shell", "along": 1, "width": 0.9, "height": 2.1, "sillHeight": 0, "openingType": "door"}},
  {"op": "add", "moduleId": "room/ground", "element": {"elementId": "window", "kind": "opening", "hostElementId": "shell", "along": 5.0, "width": 1.0, "height": 1.2, "sillHeight": 0.9, "openingType": "window"}},
  {"op": "add", "moduleId": "room/ground", "element": {"elementId": "floor", "kind": "slab", "outline": [[0, 0], [4, 0], [4, 3], [0, 3]], "thickness": 0.2, "topElevation": 0}},
  {"op": "add", "moduleId": "room/ground", "element": {"elementId": "room", "kind": "space", "name": "Room", "seedPoint": [2, 1.5]}}
]}}
```
The shell runs 4 m south, then 3 m east, so the window at `along` 5.0 sits on the east wall (its segment spans `along` 4–7).

## 2. Two rooms, shared partition, door between them
A partition whose ends touch the shell, a door in it, a space per room.

```json example:recipe-two-rooms
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "duo/ground", "name": "Two rooms"},
  {"op": "add", "moduleId": "duo/ground", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [7, 0], [7, 4], [0, 4]], "closed": true, "side": "right", "thickness": 0.2, "height": 2.7, "baseElevation": 0}},
  {"op": "add", "moduleId": "duo/ground", "element": {"elementId": "partition", "kind": "wall", "path": [[3.5, 0], [3.5, 4]], "thickness": 0.1, "height": 2.7, "baseElevation": 0}},
  {"op": "add", "moduleId": "duo/ground", "element": {"elementId": "door-a", "kind": "opening", "hostElementId": "partition", "along": 1.5, "width": 0.9, "height": 2.1, "sillHeight": 0, "openingType": "door"}},
  {"op": "add", "moduleId": "duo/ground", "element": {"elementId": "front", "kind": "opening", "hostElementId": "shell", "along": 0.8, "width": 0.9, "height": 2.1, "sillHeight": 0, "openingType": "door"}},
  {"op": "add", "moduleId": "duo/ground", "element": {"elementId": "floor", "kind": "slab", "outline": [[0, 0], [7, 0], [7, 4], [0, 4]], "thickness": 0.2, "topElevation": 0}},
  {"op": "add", "moduleId": "duo/ground", "element": {"elementId": "west", "kind": "space", "name": "West room", "seedPoint": [1.75, 2]}},
  {"op": "add", "moduleId": "duo/ground", "element": {"elementId": "east", "kind": "space", "name": "East room", "seedPoint": [5.25, 2]}}
]}}
```

## 3. L-shaped house with two bedrooms
Clear outline (0,0) → (8,0) → (8,4) → (5,4) → (5,8) → (0,8): south bar 8 × 4 m (living), north arm 5 × 4 m. Shell segments start at `along` 0 (south), 8, 12, 15, 19 (north), 24 (west). Partition A (y = 4) carries both bedroom doors; partition B (x = 2.5) splits the bedrooms.

```json example:recipe-l-house.build
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "lhouse/ground", "name": "L house"},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [8, 0], [8, 4], [5, 4], [5, 8], [0, 8]], "closed": true, "side": "right", "thickness": 0.2, "height": 2.8, "baseElevation": 0}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "part-a", "kind": "wall", "path": [[0, 4], [5, 4]], "thickness": 0.1, "height": 2.8, "baseElevation": 0}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "part-b", "kind": "wall", "path": [[2.5, 4], [2.5, 8]], "thickness": 0.1, "height": 2.8, "baseElevation": 0}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "door-front", "kind": "opening", "hostElementId": "shell", "along": 3.5, "width": 1.0, "height": 2.1, "sillHeight": 0, "openingType": "door"}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "win-living-1", "kind": "opening", "hostElementId": "shell", "along": 1.0, "width": 1.5, "height": 1.2, "sillHeight": 0.9, "openingType": "window"}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "door-bed-1", "kind": "opening", "hostElementId": "part-a", "along": 0.8, "width": 0.9, "height": 2.1, "sillHeight": 0, "openingType": "door"}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "door-bed-2", "kind": "opening", "hostElementId": "part-a", "along": 3.3, "width": 0.9, "height": 2.1, "sillHeight": 0, "openingType": "door"}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "win-bed-1", "kind": "opening", "hostElementId": "shell", "along": 22.0, "width": 1.2, "height": 1.2, "sillHeight": 0.9, "openingType": "window"}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "floor", "kind": "slab", "outline": [[0, 0], [8, 0], [8, 4], [5, 4], [5, 8], [0, 8]], "thickness": 0.2, "topElevation": 0}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "living", "kind": "space", "name": "Living", "seedPoint": [4, 2]}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "bed-1", "kind": "space", "name": "Bedroom 1", "seedPoint": [1.25, 6]}},
  {"op": "add", "moduleId": "lhouse/ground", "element": {"elementId": "bed-2", "kind": "space", "name": "Bedroom 2", "seedPoint": [3.75, 6]}}
]}}
```

```json example:recipe-l-house.check
{"tool": "check_model", "args": {"moduleId": "lhouse/ground", "minSeverity": "WARNING"}}
```

## 4. Freeform: a pergola (4 posts)
Native frame (y up): one post, grouped, copied with `transform`.

```json example:recipe-pergola.rect
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "CREATE_RECTANGLE", "points": [[0, 0, 0], [0.15, 0, 0], [0.15, 0, 0.15], [0, 0, 0.15]], "normal": [0, 1, 0]}}]}, "save": {"face": "result.entityIds[0]"}}
```

```json example:recipe-pergola.pull
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "PUSH_PULL_FACE", "faceId": "$face", "distance": 2.6}}]}, "save": {"f0": "result.entityIds[0]", "f1": "result.entityIds[1]", "f2": "result.entityIds[2]", "f3": "result.entityIds[3]", "f4": "result.entityIds[4]", "f5": "result.entityIds[5]"}}
```

```json example:recipe-pergola.group
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "group", "selection": [{"type": "face", "id": "$f0"}, {"type": "face", "id": "$f1"}, {"type": "face", "id": "$f2"}, {"type": "face", "id": "$f3"}, {"type": "face", "id": "$f4"}, {"type": "face", "id": "$f5"}], "containerKind": "component", "name": "Post"}}]}, "save": {"post": "result.entityIds[0]"}}
```

```json example:recipe-pergola.copy-x
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "transform", "selection": [{"type": "instance", "id": "$post"}], "delta": [3, 0, 0], "copy": true, "count": 1, "spacing": "multiply", "radial": null}}]}, "save": {"post2": "result.entityIds[0]"}}
```

Repeat with `delta` `[0, 0, 2.5]` on both posts for four.

## 5. Freeform: a planter (offset + push-pull)
Rectangle, inset with `offset`, inner face pushed down.

```json example:recipe-planter.rect
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "CREATE_RECTANGLE", "points": [[0, 0, 0], [3, 0, 0], [3, 0, 1], [0, 0, 1]], "normal": [0, 1, 0]}}]}, "save": {"top": "result.entityIds[0]"}}
```

```json example:recipe-planter.inset
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "offset", "faceId": "$top", "distance": 0.1}}]}, "save": {"inner": "result.entityIds[0]"}}
```

```json example:recipe-planter.recess
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "PUSH_PULL_FACE", "faceId": "$inner", "distance": -0.25}}]}}
```
