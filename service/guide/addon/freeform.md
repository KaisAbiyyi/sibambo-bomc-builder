# Freeform modelling with model_ops

`model_ops {ops[1..32], baseRevision?}` is the SketchUp-style tool: rectangles and face loops, push-pull, groups and components, move/copy/array, scale, offset, curves, follow-me, paint, tags, guides. All ops of one call commit as **one** undo entry; if op k fails you get INVALID_COMMAND with `opIndex` and nothing changes. Use `edit_model` for walls, slabs, doors and rooms; `model_ops` refuses to touch managed architecture (MANAGED_MODULE).

**Coordinates.** `model_ops` uses the Editor's native frame, in metres: `[x, y, z]` with **y up**; the ground plane is y = 0. A flat rectangle on the ground has `normal: [0, 1, 0]`. Receipt `bounds` use the same frame. Reads (`describe_scene`, `query_region`, `measure`) report world z-up coordinates: world `(x, y, z)` = native `(x, −z, y)`. So a column at native z = 2 appears at world y = −2. Heights are the same number in both.

**Op shapes.** `{"command": {...}}` or `{"action": {...}}`, optional `"path": [instanceId...]` to work inside a group.

Commands: `CREATE_RECTANGLE` (`first` + `opposite` corners on y = 0, or `points` ×4 + `normal`), `CREATE_FACE_LOOP` (`points` ≥ 3, `normal`), `PUSH_PULL_FACE` (`faceId`, `distance`; positive follows the face normal), `EXTRUDE_RECTANGLE` (`entityId`, `distance`).

Actions (`type`): `raw` (wraps a command), `group` (`selection`, `containerKind` group|component, `name`), `erase`, `transform` (`selection`, `delta`, `copy`, `count`, `spacing`, `radial`), `scale`, `unique`, `explode`, `offset` (`faceId`, `distance`), `curve` (`curveKind` circle|polygon|arc, `center`, `first`, `normal`, `segments`, `sweepDegrees`), `follow-me` (`faceId`, `edges`), `paint`, `tag-create`, `tag-visibility`, `tag-assign`, `entity-info`, `asset-create`, `asset-insert`, `asset-delete`, `guide`, `clear-guides`. Selections are lists of `{"type":"face","id"}`, `{"type":"instance","id"}` or `{"type":"edge","start","end"}`.

**Ids.** Take ids from the receipt: `entityIds` lists faces and instances the call created or changed, in creation order. A push-pull keeps the original face and adds a cap and sides. `describe_scene` lists groups and components; `describe_element` lists faces. Never guess an id; `$name` below means "an id from the previous receipt".

Example: a box from a rectangle and push-pull. A rectangle made with `points` and `normal: [0, 1, 0]` faces up, so a positive distance rises.

```json example:box.rect
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "CREATE_RECTANGLE", "points": [[0, 0, 0], [2, 0, 0], [2, 0, 2], [0, 0, 2]], "normal": [0, 1, 0]}}]}, "save": {"face": "result.entityIds[0]"}}
```

```json example:box.pull
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "PUSH_PULL_FACE", "faceId": "$face", "distance": 1.5}}]}}
```

```json example:box.verify
{"tool": "query_region", "args": {"box": {"min": [-1, -1, -1], "max": [3, 1, 3]}, "include": ["instances"]}}
```

Example: a column (rectangle, push-pull, group into a component), then a radial array around a pivot. With `angleDegrees` 90 and `count` 3 you get the original plus copies at 90°, 180° and 270°. For a straight row use `radial: null` and `delta` per copy. Group the faces the push-pull receipt lists.

```json example:columns.base
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "CREATE_RECTANGLE", "points": [[0, 0, 0], [0.4, 0, 0], [0.4, 0, 0.4], [0, 0, 0.4]], "normal": [0, 1, 0]}}]}, "save": {"face": "result.entityIds[0]"}}
```

```json example:columns.pull
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "PUSH_PULL_FACE", "faceId": "$face", "distance": 3}}]}, "save": {"f0": "result.entityIds[0]", "f1": "result.entityIds[1]", "f2": "result.entityIds[2]", "f3": "result.entityIds[3]", "f4": "result.entityIds[4]", "f5": "result.entityIds[5]"}}
```

```json example:columns.group
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "group", "selection": [{"type": "face", "id": "$f0"}, {"type": "face", "id": "$f1"}, {"type": "face", "id": "$f2"}, {"type": "face", "id": "$f3"}, {"type": "face", "id": "$f4"}, {"type": "face", "id": "$f5"}], "containerKind": "component", "name": "Column"}}]}, "save": {"column": "result.entityIds[0]"}}
```

```json example:columns.array
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "transform", "selection": [{"type": "instance", "id": "$column"}], "delta": [0, 0, 0], "copy": true, "count": 3, "spacing": "multiply", "radial": {"axis": "y", "pivot": [5, 0, 5], "angleDegrees": 90}}}]}}
```

```json example:columns.verify
{"tool": "describe_scene", "args": {}}
```

Example: a moulding with follow-me. Make a small profile face standing in the plane x = 0 (`normal: [1, 0, 0]`) and a rectangle whose edges are the path; follow-me sweeps the profile along the listed edges (each edge `{start, end}` must exist in the model).

```json example:moulding.prep
{"tool": "model_ops", "args": {"ops": [
  {"command": {"kind": "CREATE_FACE_LOOP", "points": [[0, 0.2, -0.1], [0, 0.4, -0.1], [0, 0.4, 0.1], [0, 0.2, 0.1]], "normal": [1, 0, 0]}},
  {"command": {"kind": "CREATE_RECTANGLE", "points": [[0, 0, 0], [4, 0, 0], [4, 0, 3], [0, 0, 3]], "normal": [0, 1, 0]}}
]}, "save": {"profile": "result.entityIds[0]"}}
```

```json example:moulding.sweep
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "follow-me", "faceId": "$profile", "edges": [{"start": [0, 0, 0], "end": [4, 0, 0]}, {"start": [4, 0, 0], "end": [4, 0, 3]}]}}]}}
```

**Flip** is `scale` with a negative factor: `{type, selection, factors, pivot, copy}`, all required. `[-1, 1, 1]` mirrors across the plane x = pivot x; `[1, 1, -1]` mirrors world y. Factors and pivot use the model's native axes, even with `path`. `copy: true` keeps the original. Flip a whole group, component or shape: unselected geometry sharing vertices gets stretched. A zero factor returns INVALID_COMMAND with `opIndex`.

```json example:flip.face
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "CREATE_FACE_LOOP", "points": [[1, 0, 0], [4, 0, 0], [1, 0, 1]], "normal": [0, 1, 0]}}]}, "save": {"f": "result.entityIds[0]"}}
```

```json example:flip.group
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "group", "selection": [{"type": "face", "id": "$f"}], "containerKind": "group", "name": "Wedge"}}]}, "save": {"g": "result.entityIds[0]"}}
```

```json example:flip.mirror
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "scale", "selection": [{"type": "instance", "id": "$g"}], "factors": [-1, 1, 1], "pivot": [0, 0, 0], "copy": false}}]}}
```

```json example:flip.verify
{"tool": "describe_scene", "args": {}}
```

**Rotate** in place is `transform` with `radial`, as below (all fields required; keep `delta` zero, `count` 1, `"multiply"`). About axis `y`, positive `angleDegrees` is counter-clockwise seen from above: native +x turns to −z, that is world +X to +Y. A negative angle turns clockwise.

```json example:rotate.face
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "CREATE_FACE_LOOP", "points": [[1, 0, 0], [4, 0, 0], [1, 0, 1]], "normal": [0, 1, 0]}}]}, "save": {"f": "result.entityIds[0]"}}
```

```json example:rotate.group
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "group", "selection": [{"type": "face", "id": "$f"}], "containerKind": "group", "name": "Wedge"}}]}, "save": {"g": "result.entityIds[0]"}}
```

```json example:rotate.turn
{"tool": "model_ops", "args": {"ops": [{"action": {"type": "transform", "selection": [{"type": "instance", "id": "$g"}], "delta": [0, 0, 0], "copy": false, "count": 1, "spacing": "multiply", "radial": {"axis": "y", "pivot": [1, 0, 0], "angleDegrees": 90}}}]}}
```

```json example:rotate.verify
{"tool": "describe_scene", "args": {}}
```

Other useful actions: `offset` (inset a face by `distance`), `curve` (circle, polygon or arc as loose edges), `paint`, `scale`, `erase`, `tag-create` + `tag-assign` + `tag-visibility`, `entity-info` (rename or hide an instance), `guide` lines. Textures: see `materials`. Pictures: see `seeing`. There is no code execution.
