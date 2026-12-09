# Walls

```
{"op":"add","moduleId":"house/ground","element":{"elementId":"w1","kind":"wall","path":[[0,0],[4,0]],"thickness":0.15,"height":2.7,"baseElevation":0}}
```
Required: `elementId` (lowercase letters, digits, `-`), `kind:"wall"`, `path` (≥ 2 plan points `[x, y]`), `thickness` 0.01–2, `height`, `baseElevation` (z of the wall foot). Optional: `closed`, `side`, `materialId`.

- **Closed loop**: `closed:true` joins the last point back to the first. Do not repeat the first point.
- **Joins** are automatic: shared endpoints, T-junctions (an endpoint on another wall) and crossings. Never leave a gap between walls and never stack separate boxes.
- **`side`** says which side of the path the thickness grows: `center` (default), `left`, `right` of the walking direction. For a **counter-clockwise** loop `right` puts the thickness outside, so the path is the clear inner face of the room; `left` puts it inside.
- Two collinear walls must use the same `side`, otherwise they only touch along an edge (WALL_STAGGERED_CONTINUATION).
- Different thickness at a junction is fine. Very acute angles leave tiny edges (TINY_EDGE, WALL_GAP warnings); avoid them. A wall needs two distinct points (INVALID_GEOMETRY, reason WALL_DUPLICATE_POINT).
- `baseElevation` must equal the top of the slab the wall stands on (WALL_BASE_MISMATCH, ELEMENT_FLOATING otherwise).
- `materialId`: `sib-default` or a material created in the module (see editing).
- Limits: path ≤ 256 points, coordinates within ±10000 m, module ≤ 64 KiB of parameters (BUDGET_EXCEEDED: split into modules).

Free ends are reported as INFO (WALL_FREE_END). A gap between wall ends around a room is reported as WALL_GAP; close it by moving an endpoint onto the other wall.

Example: a closed room with an interior partition. The partition's endpoints lie on the shell, so it joins as a T-junction.

```json example:walls.partition
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "walls/demo"},
  {"op": "add", "moduleId": "walls/demo", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [6, 0], [6, 4], [0, 4]], "closed": true, "side": "right", "thickness": 0.2, "height": 2.7, "baseElevation": 0}},
  {"op": "add", "moduleId": "walls/demo", "element": {"elementId": "partition", "kind": "wall", "path": [[3, 0], [3, 4]], "thickness": 0.1, "height": 2.7, "baseElevation": 0}}
]}}
```

```json example:walls.verify
{"tool": "describe_element", "args": {"ids": ["walls/demo:shell", "walls/demo:partition"]}}
```
