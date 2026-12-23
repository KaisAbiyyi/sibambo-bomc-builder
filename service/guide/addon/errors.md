# Errors and recovery

Failed calls return `{ok:false, error:{code, message, retryable, nextAction, detail?}}`. **Every code except EDITOR_RENDER_FAILED leaves the document, revision and both undo stacks unchanged.** Read `message`, `detail.pointer` (JSON pointer into your arguments) and `nextAction`.

**You can fix and retry**
- INVALID_REQUEST: wrong or unknown argument. Fix it using `detail.pointer`.
- INVALID_COMMAND: a `model_ops` op failed; `detail.opIndex` says which. Nothing applied.
- INVALID_ELEMENT: an element or change is not valid (duplicate id, missing host, immutable field, wall with openings removed without `cascade`).
- INVALID_GEOMETRY: the shape cannot be built. `detail.reason` names the cause: SLAB_SELF_INTERSECTS (bad outline or hole), WALL_DUPLICATE_POINT, OPENING_NO_HEAD, OPENING_OUTSIDE_HOST, OPENING_ACROSS_VERTEX, SPACE_SEED_IN_WALL. `detail.elementId` and `detail.at` show where.
- NOT_FOUND: module, element, material or id does not exist, or the module is orphaned (`detail.state` is `orphaned`). Call `describe_scene`.
- BUDGET_EXCEEDED: too large (module 64 KiB, 64 changes, 32 ops, 256 KiB request, 4 MiB result). Split the work.
- STALE_REVISION (retryable): the document changed since `baseRevision`. `describe_scene`, then rebuild the change.
- BUSY (retryable): the owner is mid-action; wait and retry. LEASE_HELD (retryable): another client writes; wait `detail.retryAfterMs`.
- MANAGED_MODULE: `model_ops` cannot touch managed architecture; use `edit_model`.
- NOTHING_TO_UNDO: fewer entries than `steps`. UNDO_NOT_AGENT: the entry on top is the owner's work; never undo it, tell the owner.

**Stop and tell the owner**
- NO_EDITABLE_DOCUMENT: open or create a model in authoring mode.
- PAUSED_BY_OWNER: the owner paused agent writes; reads still work.
- EDITOR_OFFLINE: open the Editor and press Hubungkan agent. SERVICE_OFFLINE: run `node tooling/local-demo/launch.mjs` (read_guide still works).
- EDITOR_TIMEOUT: the Editor may still finish; call `describe_scene` before repeating a write.
- MODULE_DETACHED: the owner edited inside a managed module; ask them to Undo that edit.
- NOT_IMPLEMENTED: this Editor build lacks the tool; do not retry.
- BRIEF_UNAVAILABLE: no confirmed design brief yet. Ask the owner to finish the SILABS onboarding and press Mulai desain, then call read_brief again.
- BRIEF_INVALID: the brief files are damaged or not valid. Ask the owner to reopen the brief in the onboarding app and save it again.
- VIEW_UNAVAILABLE: `render_view` could not draw. Nothing was changed; use `get_floor_plan` and `describe_element` instead.
- EDITOR_RENDER_FAILED: the change **was committed**. Do not repeat it; `describe_scene` and report.

**Findings** (in receipts and `check_model`, not errors): ERROR must be fixed. SPACE_NOT_ENCLOSED / ROOM_SOLID_LEAK: close the walls around the space. SPACE_SEED_IN_WALL (also a write rejection): move the seed. WALL_GAP: join wall ends. WALL_BASE_MISMATCH: set `baseElevation` to the slab top named in the finding. DOOR_CLEARANCE: widen to ≥ 0.70 × 1.90 m. MODULE_NOT_EVALUABLE: a stored module is broken; recreate it. MODULE_ORPHANED (INFO): the owner removed the module's container; writes to it get NOT_FOUND, so `remove_module` or `create_module` again.

Examples (each fails as shown; nothing changes):

```json example:errors.unknown-argument
{"tool": "describe_scene", "args": {"filter": "walls"}, "expectError": "INVALID_REQUEST"}
```

```json example:errors.unknown-module
{"tool": "check_model", "args": {"moduleId": "no/such"}, "expectError": "NOT_FOUND"}
```

```json example:errors.missing-host
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "errors/demo"},
  {"op": "add", "moduleId": "errors/demo", "element": {"elementId": "door", "kind": "opening", "hostElementId": "nowhere", "along": 1, "width": 0.9, "height": 2.1, "sillHeight": 0, "openingType": "door"}}
]}, "expectError": "INVALID_ELEMENT"}
```

```json example:errors.bad-outline
{"tool": "edit_model", "args": {"changes": [
  {"op": "create_module", "moduleId": "errors/demo"},
  {"op": "add", "moduleId": "errors/demo", "element": {"elementId": "bow", "kind": "slab", "outline": [[0, 0], [4, 4], [4, 0], [0, 4]], "thickness": 0.2, "topElevation": 0}}
]}, "expectError": "INVALID_GEOMETRY"}
```

```json example:errors.bad-face
{"tool": "model_ops", "args": {"ops": [{"command": {"kind": "PUSH_PULL_FACE", "faceId": "no-such-face", "distance": 1}}]}, "expectError": "INVALID_COMMAND"}
```

```json example:errors.nothing-to-undo
{"tool": "undo", "args": {"steps": 1}, "expectError": "NOTHING_TO_UNDO"}
```
