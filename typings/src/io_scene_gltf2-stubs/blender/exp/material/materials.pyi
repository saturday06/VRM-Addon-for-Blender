# SPDX-License-Identifier: Apache-2.0
# https://projects.blender.org/blender/blender/src/tag/v4.3.0/scripts/addons_core/io_scene_gltf2/blender/exp/material/materials.py
# https://projects.blender.org/blender/blender/src/tag/v5.2.3/scripts/addons_core/io_scene_gltf2/blender/exp/material/materials.py
# https://projects.blender.org/blender/blender/src/tag/v5.3.0/scripts/addons_core/io_scene_gltf2/blender/exp/material/materials.py

from bpy.types import Material
from io_scene_gltf2.io.com import gltf2_io

# Blender 5.3.0 corrected the spelling used in 5.2 LTS.
class BlenderMaterialIndentifier: ...
class BlenderMaterialIdentifier: ...

def gather_material(
    blender_material: Material, export_settings: dict[str, object]
) -> (
    tuple[gltf2_io.Material | None, dict[str, object]]
    | tuple[
        BlenderMaterialIndentifier | BlenderMaterialIdentifier,
        gltf2_io.Material | None,
        dict[str, object],
    ]
): ...
