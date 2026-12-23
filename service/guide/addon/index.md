# Sibambo Editor add-on guide

You edit the owner's open Editor document. Start with `describe_scene`, then read the topics you need with `read_guide(topic)`.

| Topic | Use it for |
|---|---|
| quickstart | first session: connect, build a room, verify |
| brief | the owner's SILABS design brief: what read_brief returns and how to use it |
| design-process | how to turn a brief into a designed house: site, concept, elements, report |
| walls | wall paths, thickness, `side`, joins, materials |
| openings | doors, windows, voids on a wall |
| slabs | floors, ceilings, flat roofs, holes |
| spaces | rooms: names, seed points, areas |
| perception | reading: describe_scene/element, query_region, measure, check_model, get_floor_plan |
| seeing | look at the model: render_view pictures, sections, eye level |
| editing | update, remove, modules, undo, revisions |
| materials | colours and textures: brick, wood, tile, roof, stone, grass |
| freeform | `model_ops`: SketchUp-style push-pull, groups, arrays, follow-me |
| errors | every error code and what to do |
| recipes | complete runnable builds: rooms, house, freeform |

Tools: read_guide, read_brief, describe_scene, describe_element, query_region, measure, check_model, get_floor_plan, render_view, edit_model, model_ops, undo.

`json example:<name>` blocks hold `{"tool", "args"}`; send `args` as the tool arguments. `save` and `$name` are notation only: `save` stores a value from the previous reply (for example an id) and `$name` stands for it. Never send them.
