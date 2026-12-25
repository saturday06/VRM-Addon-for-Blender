# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
import contextlib
import datetime as dt
import hashlib
import inspect
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar, Optional

import bpy
from bpy.types import Context, Event, Image, Material, Operator
from io_scene_gltf2.io.com import gltf2_io
from mathutils import Vector

from ..common.logger import get_logger

_logger = get_logger(__name__)


class WM_OT_vrm_io_scene_gltf2_disabled_warning(Operator):
    bl_label = "glTF 2.0 add-on is disabled"
    bl_idname = "wm.vrm_gltf2_addon_disabled_warning"
    bl_options: ClassVar = {"REGISTER"}

    def execute(self, _context: Context) -> set[str]:
        return {"FINISHED"}

    def invoke(self, context: Context, _event: Event) -> set[str]:
        return context.window_manager.invoke_props_dialog(self, width=500)

    def draw(self, _context: Context) -> None:
        self.layout.label(
            text='Official add-on "glTF 2.0 format" is required. Please enable it.'
        )


def image_to_image_bytes(
    image: Image, export_settings: dict[str, object]
) -> tuple[bytes, str]:
    mime_type = "image/jpeg" if image.file_format == "JPEG" else "image/png"

    if bpy.app.version < (3, 6, 0):
        from io_scene_gltf2.blender.exp.gltf2_blender_image import (
            ExportImage as ExportImage_Before_3_6,
        )

        export_image_before_3_6 = ExportImage_Before_3_6.from_blender_image(image)

        if bpy.app.version < (3, 5, 0):
            encoded = export_image_before_3_6.encode(mime_type)
            if isinstance(encoded, bytes):
                # bpy.app.version < (3, 3, 0)
                return encoded, mime_type
            image_bytes, _specular_color_factor = encoded
            return image_bytes, mime_type

        image_bytes, _specular_color_factor = export_image_before_3_6.encode(
            mime_type, export_settings
        )
        return image_bytes, mime_type

    if bpy.app.version < (4, 3):
        from io_scene_gltf2.blender.exp.material.extensions.gltf2_blender_image import (
            ExportImage as ExportImage_Before_4_3,
        )

        export_image_before_4_3 = ExportImage_Before_4_3.from_blender_image(image)
        image_bytes, _specular_color_factor = export_image_before_4_3.encode(
            mime_type, export_settings
        )
        return image_bytes, mime_type

    from io_scene_gltf2.blender.exp.material.encode_image import ExportImage

    export_image = ExportImage.from_blender_image(image)
    image_bytes, _specular_color_factor = export_image.encode(
        mime_type, export_settings
    )
    return image_bytes, mime_type


def init_extras_export() -> None:
    try:
        if bpy.app.version < (4, 5):
            from io_scene_gltf2.blender.com.gltf2_blender_extras import BLACK_LIST
        else:
            from io_scene_gltf2.blender.com.extras import BLACK_LIST
    except ImportError:
        return
    key = "vrm_addon_extension"
    if key not in BLACK_LIST:
        BLACK_LIST.append(key)


def create_export_settings() -> dict[str, object]:
    # We call the image and material helpers directly, bypassing the glTF
    # export operator and scene gatherer. Mirror their GLB settings and
    # initialize fresh caches for each export. Versions below mark the first
    # appearance in the supported Blender releases (starting at 2.93.0).
    # io_scene_gltf2/__init__.py: ExportGLTF2_Base.execute()
    # io_scene_gltf2/blender/exp/gather.py: __gather_scene()
    # Leave meshopt_encoder (5.2.0) and ktx_encoder (5.3.0) to glTF.
    # Their presence signals that the native libraries are already loaded.
    loglevel = logging.INFO
    export_settings: dict[str, object] = {
        # Blender 2.93.0
        "timestamp": dt.datetime.now(dt.timezone.utc),
        # VRM builds the GLB in memory, with no external files.
        "gltf_filepath": "",
        "gltf_filedirectory": "",
        "gltf_texturedirectory": "",
        "gltf_binaryfilename": "",
        "gltf_binary": bytearray(),
        "gltf_embed_buffers": True,
        "gltf_format": "GLB",
        "gltf_image_format": "AUTO",
        "gltf_copyright": "",
        "gltf_texcoords": True,
        "gltf_normals": True,
        "gltf_tangents": False,
        "gltf_loose_edges": False,
        "gltf_loose_points": False,
        "gltf_draco_mesh_compression": False,
        "gltf_draco_mesh_compression_level": 6,
        "gltf_draco_position_quantization": 14,
        "gltf_draco_normal_quantization": 10,
        "gltf_draco_texcoord_quantization": 12,
        "gltf_draco_color_quantization": 10,
        "gltf_draco_generic_quantization": 12,
        "gltf_materials": "EXPORT",
        "gltf_colors": True,
        "gltf_cameras": False,
        "gltf_selected": False,
        "gltf_visible": False,
        "gltf_renderable": False,
        "gltf_active_collection": False,
        "gltf_layers": True,
        "gltf_extras": True,
        "gltf_yup": True,
        "gltf_apply": False,
        "gltf_current_frame": False,
        "gltf_animations": True,
        # gltf_frame_range was True in 2.93.0 and became False in 3.6.0.
        "gltf_frame_range": bpy.app.version < (3, 6),
        "gltf_move_keyframes": False,
        "gltf_force_sampling": True,
        "gltf_def_bones": False,
        "gltf_nla_strips": True,
        "gltf_skins": True,
        "gltf_all_vertex_influences": False,
        "gltf_frame_step": 1,
        "gltf_morph": True,
        "gltf_morph_normal": True,
        "gltf_morph_tangent": False,
        "gltf_lights": False,
        "gltf_displacement": False,
        "gltf_user_extensions": [],
        "pre_export_callbacks": [],
        "post_export_callbacks": [],
        # Blender 3.0.0
        "gltf_keep_original_textures": False,
        # Blender 3.1.0 (disabled by default from 3.2.0 until 3.6.0)
        "gltf_optimize_animation": not (3, 2) <= bpy.app.version < (3, 6),
        # Blender 3.2.0
        "gltf_active_scene": False,
        "vtree": None,  # No scene tree during standalone material export.
        # Blender 3.3.0
        "gltf_original_specular": False,
        "gltf_nla_strips_merged_animation_name": "Animation",
        "gltf_export_anim_single_armature": True,
        # Blender 3.4.0
        "gltf_attributes": False,
        "gltf_active_collection_with_nested": False,
        "gltf_export_reset_pose_bones": True,
        "gltf_lighting_mode": "SPEC",
        # Blender 3.5.0
        "gltf_export_id": "",
        "gltf_jpeg_quality": 75,
        # Blender 3.6.0
        "gltf_flatten_bones_hierarchy": False,
        "gltf_animation_mode": "ACTIONS",
        "gltf_anim_scene_split_object": False,
        "gltf_optimize_animation_keep_armature": True,
        "gltf_optimize_animation_keep_object": False,
        "gltf_export_reset_sk_data": True,
        "gltf_bake_animation": False,
        "gltf_negative_frames": "SLIDE",
        "gltf_anim_slide_to_zero": False,
        "gltf_rest_position_armature": True,
        "gltf_morph_anim": True,
        "ranges": {},
        "slide": {},
        # Blender 4.0.0
        "gltf_add_webp": False,
        "gltf_webp_fallback": True,  # Keep a PNG source for VRM.
        "gltf_image_quality": 75,
        "gltf_vertex_influences_nb": 4,
        "gltf_gpu_instances": False,
        "gltf_try_sparse_sk": True,
        "gltf_try_omit_sparse_sk": False,
        # Blender 4.1.0
        "exported_images": {},
        "exported_texture_nodes": [],
        "additional_texture_export": [],
        # The single index from 4.1.0 became a per-material map in 5.2.0.
        "additional_texture_export_current_idx": {} if bpy.app.version >= (5, 2) else 0,
        "current_udim_info": {},
        "gltf_gn_mesh": False,
        "gltf_unused_textures": False,
        "gltf_unused_images": False,
        "gltf_shared_accessors": False,
        "gltf_flatten_obj_hierarchy": False,
        "gltf_armature_object_remove": False,
        "gltf_hierarchy_full_collections": False,
        "gltf_use_gltfpack": False,
        "gltf_gltfpack_tc": True,
        "gltf_gltfpack_tq": 8,
        "gltf_gltfpack_si": 1.0,
        "gltf_gltfpack_sa": False,
        "gltf_gltfpack_slb": False,
        "gltf_gltfpack_vp": 14,
        "gltf_gltfpack_vt": 12,
        "gltf_gltfpack_vn": 8,
        "gltf_gltfpack_vc": 8,
        "gltf_gltfpack_vpi": "Integer",
        "gltf_gltfpack_noq": True,
        # Blender 4.2.0
        "loglevel": loglevel,
        "gltf_vertex_color": "MATERIAL",
        "gltf_all_vertex_colors": True,
        "gltf_active_vertex_color_when_no_material": True,
        "gltf_collection": "",
        "gltf_at_collection_center": False,
        "gltf_collection_center": Vector((0.0, 0.0, 0.0)),
        "gltf_leaf_bone": False,
        "gltf_trs_w_animation_pointer": False,
        "gltf_export_anim_pointer": False,
        "gltf_optimize_disable_viewport": False,
        "gltf_export_extra_animations": False,
        "warning_joint_weight_exceed_already_displayed": False,
        "gltf_animated_extensions": [],
        "gltf_need_to_keep_extension_declaration": [],
        "current_paths": {},
        "current_normal_scale": {},
        "current_occlusion_strength": {},
        "current_texture_transform": {},
        "KHR_animation_pointer": {"materials": {}, "lights": {}, "cameras": {}},
        # Blender 4.3.0 (also present in 4.2.23 LTS, absent in 4.2.0)
        "gltf_loglevel": -1,
        # Blender 4.4.0
        "gltf_sampling_interpolation_fallback": "LINEAR",
        "gltf_merge_animation": "ACTION",
        "gltf_gltfpack_kn": False,
        # Blender 4.5.0
        "gltf_vertex_color_name": "",
        "image_names": [],
        "material_identifiers": {},
        # Blender 5.0.0
        "nodes_used": {},
        # Blender 5.2.0
        "gltf_meshopt_compression": False,
        "gltf_meshopt_extension": "EXT_meshopt_compression",
        # Blender 5.3.0
        "mesh_identifiers": {},
        "camera_identifiers": {},
        "lamp_identifiers": {},
        "gltf_add_compressed_images": False,
        "gltf_compressed_images_fallback": True,  # Replaces gltf_webp_fallback.
        "gltf_compressed_images_type": "WEBP",
        "gltf_use_zstd": False,
        "gltf_ktx_zstd_level": 1,
        "gltf_pointclouds": True,
        "gltf_collection_center_mode": "WORLD_ORIGIN",
        "gltf_collection_center_object": None,
    }

    # Blender 5.3.0 separates regular animation paths from custom properties.
    if bpy.app.version >= (5, 3):
        export_settings["KHR_animation_pointer"] = {
            None: export_settings["KHR_animation_pointer"],
            "extras": {
                "objects": {},
                "bones": {},
                "materials": {},
                "lights": {},
                "cameras": {},
                "scenes": {},
                "animations": {},
                "meshes": {},
            },
        }

    # Blender 4.2.0 introduced Log and 4.3.0 moved it to debug.py.
    if bpy.app.version < (4, 2):
        return export_settings

    if bpy.app.version < (4, 3):
        from io_scene_gltf2.io.com.gltf2_io_debug import Log as Log_Before_4_3

        export_settings["log"] = Log_Before_4_3(loglevel)
    else:
        from io_scene_gltf2.io.com.debug import Log

        export_settings["log"] = Log(loglevel)

    return export_settings


@dataclass
class ImportSceneGltfArguments:
    filepath: str
    import_pack_images: bool
    bone_heuristic: str
    guess_original_bind_pose: bool
    disable_bone_shape: bool
    import_scene_as_collection: bool


def import_scene_gltf(arguments: ImportSceneGltfArguments) -> set[str]:
    if bpy.app.version < (4, 2):
        return bpy.ops.import_scene.gltf(
            filepath=arguments.filepath,
            import_pack_images=arguments.import_pack_images,
            bone_heuristic=arguments.bone_heuristic,
            guess_original_bind_pose=arguments.guess_original_bind_pose,
        )

    if bpy.app.version < (4, 5):
        return bpy.ops.import_scene.gltf(
            filepath=arguments.filepath,
            import_pack_images=arguments.import_pack_images,
            bone_heuristic=arguments.bone_heuristic,
            guess_original_bind_pose=arguments.guess_original_bind_pose,
            disable_bone_shape=arguments.disable_bone_shape,
        )

    return bpy.ops.import_scene.gltf(
        filepath=arguments.filepath,
        import_pack_images=arguments.import_pack_images,
        bone_heuristic=arguments.bone_heuristic,
        guess_original_bind_pose=arguments.guess_original_bind_pose,
        disable_bone_shape=arguments.disable_bone_shape,
        import_scene_as_collection=arguments.import_scene_as_collection,
    )


@dataclass
class ExportSceneGltfArguments:
    filepath: str
    check_existing: bool
    export_format: str
    export_extras: bool
    export_def_bones: bool
    export_current_frame: bool
    use_selection: bool
    use_active_scene: bool
    export_animations: bool
    export_armature_object_remove: bool
    export_rest_position_armature: bool
    export_all_influences: bool
    export_vertex_color: str
    export_lights: bool
    export_try_sparse_sk: bool
    export_apply: bool


def _invoke_export_scene_gltf(arguments: ExportSceneGltfArguments) -> set[str]:
    if bpy.app.version < (3, 2):
        return bpy.ops.export_scene.gltf(
            filepath=arguments.filepath,
            check_existing=arguments.check_existing,
            export_format=arguments.export_format,
            export_extras=arguments.export_extras,
            export_def_bones=False,
            export_current_frame=arguments.export_current_frame,
            use_selection=arguments.use_selection,
            export_animations=arguments.export_animations,
            export_all_influences=arguments.export_all_influences,
            export_lights=arguments.export_lights,
            export_apply=arguments.export_apply,
        )

    if bpy.app.version < (3, 6):
        return bpy.ops.export_scene.gltf(
            filepath=arguments.filepath,
            check_existing=arguments.check_existing,
            export_format=arguments.export_format,
            export_extras=arguments.export_extras,
            export_def_bones=(bpy.app.version >= (3, 3)) and arguments.export_def_bones,
            export_current_frame=arguments.export_current_frame,
            use_selection=arguments.use_selection,
            use_active_scene=arguments.use_active_scene,
            export_animations=arguments.export_animations,
            export_all_influences=arguments.export_all_influences,
            export_lights=arguments.export_lights,
            export_apply=arguments.export_apply,
        )

    if bpy.app.version < (4,):
        return bpy.ops.export_scene.gltf(
            filepath=arguments.filepath,
            check_existing=arguments.check_existing,
            export_format=arguments.export_format,
            export_extras=arguments.export_extras,
            export_def_bones=arguments.export_def_bones,
            export_current_frame=arguments.export_current_frame,
            use_selection=arguments.use_selection,
            use_active_scene=arguments.use_active_scene,
            export_animations=arguments.export_animations,
            export_rest_position_armature=arguments.export_rest_position_armature,
            export_all_influences=arguments.export_all_influences,
            export_lights=arguments.export_lights,
            export_apply=arguments.export_apply,
        )

    if bpy.app.version < (4, 2):
        return bpy.ops.export_scene.gltf(
            filepath=arguments.filepath,
            check_existing=arguments.check_existing,
            export_format=arguments.export_format,
            export_extras=arguments.export_extras,
            export_def_bones=arguments.export_def_bones,
            export_current_frame=arguments.export_current_frame,
            use_selection=arguments.use_selection,
            use_active_scene=arguments.use_active_scene,
            export_animations=arguments.export_animations,
            export_rest_position_armature=arguments.export_rest_position_armature,
            export_try_sparse_sk=arguments.export_try_sparse_sk,
            export_all_influences=arguments.export_all_influences,
            export_lights=arguments.export_lights,
            export_apply=arguments.export_apply,
        )

    return bpy.ops.export_scene.gltf(
        filepath=arguments.filepath,
        check_existing=arguments.check_existing,
        export_format=arguments.export_format,
        export_extras=arguments.export_extras,
        export_def_bones=arguments.export_def_bones,
        export_current_frame=arguments.export_current_frame,
        use_selection=arguments.use_selection,
        use_active_scene=arguments.use_active_scene,
        export_animations=arguments.export_animations,
        export_armature_object_remove=arguments.export_armature_object_remove,
        export_rest_position_armature=arguments.export_rest_position_armature,
        export_vertex_color=arguments.export_vertex_color,
        export_try_sparse_sk=arguments.export_try_sparse_sk,
        export_all_influences=arguments.export_all_influences,
        export_lights=arguments.export_lights,
        export_apply=arguments.export_apply,
    )


def export_scene_gltf(arguments: ExportSceneGltfArguments) -> set[str]:
    last_exception: Optional[Exception] = None
    try:
        return _invoke_export_scene_gltf(arguments)
    except RuntimeError as exception:
        last_exception = exception

    # export_armature_object_remove is unstable, and the conditions under which it
    # fails are very complex, so I cannot fully grasp all of them.
    # https://github.com/KhronosGroup/glTF-Blender-IO/issues/2436
    # https://github.com/saturday06/VRM-Addon-for-Blender/issues/1033
    if arguments.export_armature_object_remove:
        arguments.export_armature_object_remove = False
        _logger.warning("retrying with `export_armature_object_remove = False`")
        try:
            return _invoke_export_scene_gltf(arguments)
        except RuntimeError as exception:
            last_exception = exception

    # https://github.com/saturday06/VRM-Addon-for-Blender/commit/26f566d43b15c7a403c0f007b0290f9aef569114
    if arguments.export_animations:
        arguments.export_animations = False
        _logger.warning("retrying with `export_animations = False`")
        try:
            return _invoke_export_scene_gltf(arguments)
        except RuntimeError as exception:
            last_exception = exception

    raise last_exception


def gather_gltf2_io_material(
    material: Material, export_settings: dict[str, object]
) -> Optional[gltf2_io.Material]:
    if bpy.app.version < (3, 2):
        from io_scene_gltf2.blender.exp.gltf2_blender_gather_materials import (
            gather_material as gather_material_before_3_2,
        )

        return gather_material_before_3_2(material, export_settings)

    if bpy.app.version < (3, 6):
        from io_scene_gltf2.blender.exp.gltf2_blender_gather_materials import (
            gather_material as gather_material_before_3_6,
        )

        return gather_material_before_3_6(material, 0, export_settings)

    if bpy.app.version < (4, 0):
        from io_scene_gltf2.blender.exp.material.gltf2_blender_gather_materials import (
            gather_material as gather_material_before_4_0,
        )

        return gather_material_before_4_0(material, 0, export_settings)

    if bpy.app.version < (4, 3):
        from io_scene_gltf2.blender.exp.material.gltf2_blender_gather_materials import (
            gather_material as gather_material_before_4_3,
        )

        gltf2_io_material, _ = gather_material_before_4_3(material, export_settings)
        return gltf2_io_material

    if bpy.app.version < (5, 2, 3):
        from io_scene_gltf2.blender.exp.material.materials import (
            gather_material as gather_material_before_5_2_3,
        )

        gltf2_io_material, *_ = gather_material_before_5_2_3(material, export_settings)
        if gltf2_io_material is None:
            return None
        if not isinstance(gltf2_io_material, gltf2_io.Material):
            message = f"Unexpected glTF material type: {type(gltf2_io_material)}"
            raise TypeError(message)
        return gltf2_io_material

    from io_scene_gltf2.blender.exp.material.materials import gather_material

    _, gltf2_io_material, *_ = gather_material(material, export_settings)
    if gltf2_io_material is None:
        return None
    if not isinstance(gltf2_io_material, gltf2_io.Material):
        message = f"Unexpected glTF material type: {type(gltf2_io_material)}"
        raise TypeError(message)
    return gltf2_io_material


def read_addon_diagnostics() -> list[str]:
    gltf2_addon = bpy.context.preferences.addons.get("io_scene_gltf2")
    if gltf2_addon is None:
        return ["glTF 2.0: Not Found"]
    gltf2_preferences = getattr(gltf2_addon, "preferences", None)
    if gltf2_preferences is None:
        return ["glTF 2.0: No Preferences Found"]

    c = gltf2_preferences.__class__
    try:
        path = inspect.getsourcefile(c)
    except (OSError, TypeError):
        try:
            path = inspect.getfile(c)
        except (OSError, TypeError):
            path = None
    if not isinstance(path, str):
        return [f"glTF 2.0: Not Inspectable (path={path})"]

    diagnostics = [f'glTF 2.0: "{path}"']
    source_bytes = None
    with contextlib.suppress(OSError):
        source_bytes = Path(path).read_bytes()
    if source_bytes is not None:
        diagnostics.append(
            f"          (SHA256: {hashlib.sha256(source_bytes).hexdigest()})"
        )
    else:
        diagnostics.append("          (Not Readable)")
    return diagnostics
