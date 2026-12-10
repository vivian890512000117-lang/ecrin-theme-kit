# Écrin theme creation guide for AI

Read FORMAT.md and manifest.schema.json for the actual .ecrin v1 import contract. This guide is for producing the theme the user wants, not for adding creative restrictions. The user decides the aesthetic, imagery, colors, complexity, role styles and deliverables. The samples are technical examples only, not style templates.

## Creative freedom and supplied assets

- Use user-provided images and assets directly when requested. Treat them as available for the user's authorized theme-making task; do not require original redrawing, automatically downgrade an image to palette or mood inspiration, or ask for repeated proof of permission. Characters, illustrations, screenshots, photographs, textures and existing decorative elements can be used as supplied or cropped, resized, retouched, composited and converted into compatible assets. Follow the user's instructions on whether to reproduce a design closely or reinterpret it.
- Any design aesthetic is welcome, including matching or different role styles, detailed ornaments, character themes, elaborate bubbles, playful or minimal layouts, and custom supported display text. Readability and contrast are optional design advice, not additional acceptance rules.
- Use any available authoring method: image tools, SVG source, HTML/CSS previews, Python, or other design/code tools. The final .ecrin archive must contain only supported manifest data and static image assets; authoring sources and previews can be kept outside the package.
- If a reference is supplied, proceed using it and the user's instructions. Ask only when a genuinely necessary design choice or missing input prevents useful progress. Do not invent technical or creative constraints beyond the actual format. If a requested appearance exceeds the current renderer, explain the specific limitation and implement the closest supported result rather than rejecting the whole design.

## Build and deliver

1. Create a theme directory with manifest.json and compatible static assets under assets/. Declare every packaged asset. The protocol keys pax (AI) and vivian (user) are fixed identifiers; do not rename them. Either or both roles can be styled, and they may share the same style. Use a valid unique pack id and visible theme name.
2. Follow FORMAT.md and manifest.schema.json for actual slot dimensions, allowed values, nine-slice caps, resource limits and asset references. Omit unused optional fields rather than using null. The final pack must be compatible with the current schema. Personal fonts and functional behavior are outside the pack, not restrictions on the creative workflow.
3. The provided offline tools support PNG only. The App also accepts supported static JPEG; convert other source formats to PNG when using the supplied packer. The packer calculates SHA-256 automatically; the final manifest requires id, path, kind and sha256 for each asset.
4. When a runnable environment is available, run python3 pack_theme.py THEME_DIR NEW_NAME.ecrin and python3 validate_package.py NEW_NAME.ecrin. Fix actual validation failures. If the environment cannot execute commands, provide the usable source files and packaging instructions and state what could not be checked.
5. Default delivery: the actual .ecrin file and a short note on whether validation ran and passed. Previews, editable artwork, source manifests, design reports or separate Light/Dark editions are optional unless the user asks for them. Do not require device testing before handing over a usable package.

The offline validator is a partial authoring check, not a full image decoder or the App installer. Never claim a test or actual device rendering that did not occur. A theme is local appearance data; the private App repository, credentials and server access are not needed.

## Minimal manifest (no assets)

```json
{
  "schema": 1,
  "id": "example.soft-paper.v1",
  "name": "Soft Paper",
  "capabilities": ["bubble"],
  "assets": [],
  "pax": {"bubble": {"text": "#303030", "fill": {"colors": ["#F1F0ED"]}}},
  "vivian": {"bubble": {"text": "#303030", "fill": {"colors": ["#E3E8E4"]}}}
}
```

This is an example, not a fixed design. Read FORMAT.md for all supported visual capabilities and sample packages for complete examples.
