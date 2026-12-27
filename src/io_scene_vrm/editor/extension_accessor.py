# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
from typing import TYPE_CHECKING, Final, TypeVar, Union

from bpy.types import Armature, Bone, EditBone, Material, NodeTree, Object, Scene

if TYPE_CHECKING:
    from .extension import (
        VrmAddonArmatureExtensionPropertyGroup,
        VrmAddonBoneExtensionPropertyGroup,
        VrmAddonMaterialExtensionPropertyGroup,
        VrmAddonNodeTreeExtensionPropertyGroup,
        VrmAddonObjectExtensionPropertyGroup,
        VrmAddonSceneExtensionPropertyGroup,
    )

VRM_ADDON_EXTENSION_PROPERTY_NAME: Final = "vrm_addon_extension"

__Extension = TypeVar("__Extension")


def _get_vrm_addon_extension_or_raise(
    obj: object, expected_type: type[__Extension]
) -> __Extension:
    extension = getattr(obj, VRM_ADDON_EXTENSION_PROPERTY_NAME, None)
    if isinstance(extension, expected_type):
        return extension

    message = f"{extension} is not a {expected_type} but {type(extension)}"
    raise TypeError(message)


def get_material_extension(
    material: Material,
) -> "VrmAddonMaterialExtensionPropertyGroup":
    from .extension import VrmAddonMaterialExtensionPropertyGroup

    return _get_vrm_addon_extension_or_raise(
        material, VrmAddonMaterialExtensionPropertyGroup
    )


def get_armature_extension(
    armature: Armature,
) -> "VrmAddonArmatureExtensionPropertyGroup":
    from .extension import VrmAddonArmatureExtensionPropertyGroup

    return _get_vrm_addon_extension_or_raise(
        armature, VrmAddonArmatureExtensionPropertyGroup
    )


def get_node_tree_extension(
    node_tree: NodeTree,
) -> "VrmAddonNodeTreeExtensionPropertyGroup":
    from .extension import VrmAddonNodeTreeExtensionPropertyGroup

    return _get_vrm_addon_extension_or_raise(
        node_tree, VrmAddonNodeTreeExtensionPropertyGroup
    )


def get_scene_extension(scene: Scene) -> "VrmAddonSceneExtensionPropertyGroup":
    from .extension import VrmAddonSceneExtensionPropertyGroup

    return _get_vrm_addon_extension_or_raise(scene, VrmAddonSceneExtensionPropertyGroup)


def get_bone_extension(
    bone: Union[Bone, EditBone],
) -> "VrmAddonBoneExtensionPropertyGroup":
    from .extension import VrmAddonBoneExtensionPropertyGroup

    return _get_vrm_addon_extension_or_raise(bone, VrmAddonBoneExtensionPropertyGroup)


def get_object_extension(obj: Object) -> "VrmAddonObjectExtensionPropertyGroup":
    from .extension import VrmAddonObjectExtensionPropertyGroup

    return _get_vrm_addon_extension_or_raise(obj, VrmAddonObjectExtensionPropertyGroup)
