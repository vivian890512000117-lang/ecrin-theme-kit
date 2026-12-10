# Instructions for AI theme creators

This repository is the authoring specification for Écrin .ecrin v1. Read FORMAT.md and manifest.schema.json before creating a theme. Use the existing format; do not invent fields, executable features, CSS, JavaScript, fonts, network requests, or a new schema.

## Workflow

1. Ask for the visual brief or use the supplied reference. Design a consistent palette, readable text, two distinct conversation roles, and optional decorations. Do not copy third-party assets without permission.
2. Create a theme directory with manifest.json and only referenced static PNG assets under assets/. The protocol keys pax (AI) and vivian (user) are fixed identifiers; do not rename them. The pack id is a unique lowercase ASCII identifier; name is the visible theme name.
3. Follow the documented slot dimensions, alpha template rules, nine-slice caps, allowed values, resource limits, role mapping, defaults, and capability list. Omit unused fields; never use null or unsupported keys. Text spacing is based on 17pt; check short and long messages and contrast. Fonts and functional behavior are outside the pack.
4. Supply asset id, path, kind and sha256 in the final manifest. The packer computes SHA-256 for PNG assets automatically, so source manifests may omit sha256 before packing.
5. From the kit root, run python3 pack_theme.py THEME_DIR NEW_NAME.ecrin, then python3 validate_package.py NEW_NAME.ecrin. If a command fails, fix the source and retry with a new output filename. No third-party dependencies are required.
6. Deliver the actual .ecrin file, editable source manifest and artwork, a brief preview or visual description, intended Light/Dark mode, and the real validation result. Do not claim successful validation if you cannot run tools; provide source files and commands instead. Do not claim actual iOS installation or rendering unless tested on device.

The offline validator is a partial authoring check, not a complete image decoder or the app's installer. Never request access to the private app repository, credentials, personal data, or server. A theme is local appearance data only. Use only original or authorized artwork.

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
