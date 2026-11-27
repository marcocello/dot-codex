# Native icons inside component boxes

Use icons to identify roles and component types, not as decoration. Prefer one consistent visual family: person, document, web, mail, cloud, server, database, workflow. Keep vendor branding optional and preserve supplied terminology.

## Builder

Add `"icon": "mail"` to a node. Increase the box width if the label no longer fits. The builder keeps the icon and its background as native child cells, with text in a reserved left gutter. Its `data-role="icon"` cells do not increase semantic node counts or alter connector endpoints. Omit the field for diagrams where icons do not help.

Do not shrink a long component name to make an icon fit. Allow the tag or description to wrap, simplify redundant wording with permission to edit content, or enlarge the component.

## Custom or reference-matched diagrams

When working directly in XML:

- Use `mxCell` vertices such as `umlActor`, `ellipse`, rounded rectangles, `cloud`, or `cylinder3`. Compose simple glyphs from native lines when needed.
- Set the component cell as each icon cell's `parent`. Coordinates are local to the component. Keep the glyph, its backing tile and its text clearance inside the box.
- For lines within glyphs, use native edge cells with explicit `sourcePoint` and `targetPoint`, no arrowhead, and `data-role="icon"`. These are decorative strokes, not architecture relationships. Zero-height `shape=line` vertices can disappear in export; verify them or use native edges.
- Reserve a gutter (the builder uses 68 px on the left). Align both the HTML label and the native cell label consistently. Keep separate style keys unique.
- Preserve the node ID and the source/target IDs of all architecture connectors. Never attach a system relationship to an icon or its backing tile.
- Do not flatten a reference into an image, use emoji as the icon family, or require a remote icon/font service to open the file.

## Verification

Render the actual `.drawio` and inspect every icon for clipping, contrast, label collision and bounds. Check that the icon cells are parented to the component, all architecture endpoints remain the same, and the diagram remains editable. Preview font fallbacks should keep intended families first and use explicit system alternatives.
