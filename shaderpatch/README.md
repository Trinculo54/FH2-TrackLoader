# shaderpatch: the patched-shader fallback

The tools that make the source game's own compiled shaders run in FH2: `shader_patch.py`, `shader_scenes.py` and the
shader passes of `repack_media.py`, from suderek's TrackLoader. **For now they are in [../world/](../world/)**, with
the rest of his tools, and move here at stage 2.

What it does today: reads the source game's shader scenes, moves constant-buffer rows to where FH2 keeps them,
replaces inputs FH2 does not bind (baked shadow, legacy ambient occlusion, macro tint) with constants, fixes the
instancing stride, and writes valid shader bytecode with a correct checksum.

Its place in the merged project is the fallback. Materials are mapped onto FH2's own shaders first
([../pipeline/materials/](../pipeline/materials/)); a material with no FH2 match keeps its source shader, patched
here. Such a material draws by day but takes no real-time shadows or headlights, so each one is listed in the build
report as a candidate for a proper mapping.

No compiled shaders are kept in this repository. The patcher works on your own copy of the source game.
