# Editing

`edit_model {changes[1..64], baseRevision?}`. Changes run in order and commit as **one** undo entry; if any change fails, nothing is applied. Ops:

| op | fields |
|---|---|
| create_module | `moduleId`, optional `name`, `transform` (16 numbers, row-major, bottom row `0 0 0 1`), `materials` |
| set_module | `moduleId`, `name` and/or `transform` |
| remove_module | `moduleId` (removes its elements) |
| add | `moduleId`, `element` |
| update | `moduleId`, `elementId`, `set:{...}` merges fields; a value of `null` deletes an optional field; `kind` and `elementId` cannot change |
| remove | `moduleId`, `elementId`, optional `cascade` |
| set_material / remove_material | `moduleId`, `material` `{materialId, rgba:[r,g,b,a 0–255], opacity 0–1, texture?}` / `materialId` |

Module ids are 2+ lowercase segments joined by `/`, for example `house/ground`. Use one module per storey or building part. Module `transform` places the whole module (for example lifting a storey by 3 m).

- **Materials** are per module. Create them with `set_material` (ids not starting `sib-`), then give elements `materialId`. Built-ins: `sib-default`, `sib-frame`, `sib-glass`, `sib-door`. Textures: see `materials`.
- **Update** one field instead of re-adding: `{"op":"update","moduleId":"m/a","elementId":"w1","set":{"height":3}}`. Arrays are replaced whole.
- **Remove** a wall that hosts openings: `cascade:true`, or remove the openings first.
- **baseRevision**: pass the revision from `describe_scene` or the last receipt to be sure nothing changed in between. A mismatch is STALE_REVISION: nothing is applied; read the scene and rebuild the change.
- **Receipt**: `revision`, `entityIds`, per module `added/updated/removed`, `bounds`, and `findings` (`new`, `resolved`, `totals`). Check `findings.totals.ERROR` is 0.
- **undo {steps 1–10}** reverts your own most recent entries only. If the top entry is the owner's, you get UNDO_NOT_AGENT: stop and tell the owner. Owner edits inside a managed module detach it (MODULE_DETACHED): do not fight the owner; ask them to Undo or to keep the edit.
- Prefer small, verified steps: build, `check_model`, then continue. Do not rebuild everything for a small change.

```json example:editing.build
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "editing/demo", "name": "Editing demo", "materials": [{"materialId": "brick", "rgba": [180, 90, 70, 255], "opacity": 1}]},
  {"op": "add", "moduleId": "editing/demo", "element": {"elementId": "shell", "kind": "wall", "path": [[0, 0], [5, 0], [5, 4], [0, 4]], "closed": true, "side": "right", "thickness": 0.2, "height": 2.7, "baseElevation": 0, "materialId": "brick"}},
  {"op": "add", "moduleId": "editing/demo", "element": {"elementId": "door", "kind": "opening", "hostElementId": "shell", "along": 1, "width": 0.9, "height": 2.1, "sillHeight": 0, "openingType": "door"}}
]}, "save": {"rev": "result.revision"}}
```

```json example:editing.update
{"tool": "edit_model", "args": {"baseRevision": "$rev", "changes": [
  {"op": "update", "moduleId": "editing/demo", "elementId": "shell", "set": {"height": 3.0}},
  {"op": "set_module", "moduleId": "editing/demo", "name": "Editing demo, 3 m walls"}
]}}
```

```json example:editing.remove
{"tool": "edit_model", "args": {"changes": [
  {"op": "remove", "moduleId": "editing/demo", "elementId": "shell", "cascade": true}
]}}
```

```json example:editing.undo
{"tool": "undo", "args": {"steps": 1}}
```
