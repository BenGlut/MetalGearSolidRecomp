#!/bin/bash
# hd_state.sh <build folder> <pack folder> <load: true|false> <dump: true|false>: the engine's texture pack mod switched on for a test run.
mkdir -p "$1/mods" "$2/replacements" "$2/dumps"
printf 'format_version = 2\n\n[[package]]\nid = "psx.enhancement.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "psx.enhancement.hd-textures"\nid = "hd-textures"\nenabled = true\n[feature.values]\nreplacements = "%s"\ndump = "%s"\n[feature.resources]\npack = "%s"\n' "$3" "$4" "$(cd "$2" && pwd)" > "$1/mods/state.toml"
