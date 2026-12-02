# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
import math
import sys
from collections.abc import Mapping, Sequence
from sys import float_info
from typing import TYPE_CHECKING, ClassVar, Optional

import bpy
from bpy.app.translations import pgettext
from bpy.props import (
    BoolProperty,
    CollectionProperty,
    EnumProperty,
    FloatProperty,
    FloatVectorProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
)
from bpy.types import (
    Action,
    Armature,
    Context,
    Image,
    Material,
    Mesh,
    Object,
    PropertyGroup,
)
from mathutils import Matrix, Quaternion, Vector

from ...common import convert, shader
from ...common.animation import defer_shape_key_update
from ...common.char import DISABLE_TRANSLATION
from ...common.logger import get_logger
from ...common.rotation import set_rotation_without_mode_change
from ...common.vrm1.expression_preset import (
    ExpressionPreset,
    ExpressionPresets,
)
from ...common.vrm1.human_bone import (
    HumanBoneName,
    HumanBoneSpecification,
    HumanBoneSpecifications,
)
from ..extension_accessor import get_armature_extension, get_material_extension
from ..mtoon1.property_group import Mtoon1MatcapTextureInfoPropertyGroup
from ..property_group import (
    HumanoidStructureBonePropertyGroup,
    MaterialPropertyGroup,
    MeshObjectPropertyGroup,
    StringPropertyGroup,
    clear_expression_material_binds,
    property_group_enum,
)

if TYPE_CHECKING:
    from ..property_group import CollectionPropertyProtocol


_logger = get_logger(__name__)


class Vrm1HumanBoneNodePropertyGroup(HumanoidStructureBonePropertyGroup):
    def update_bone_name_candidates(
        self,
        armature_data: Armature,
        target: HumanBoneSpecification,
        bpy_bone_name_to_human_bone_specification: dict[str, HumanBoneSpecification],
        error_bpy_bone_names: Sequence[str],
    ) -> bool:
        new_candidates = HumanoidStructureBonePropertyGroup.find_bone_candidates(
            armature_data,
            target,
            bpy_bone_name_to_human_bone_specification,
            error_bpy_bone_names,
        )

        bone_name_candidates = self.bone_name_candidates
        if bone_name_candidates == new_candidates:
            return False

        bone_name_candidates.clear()
        bone_name_candidates.update(new_candidates)
        return True


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.humanoid.humanBones.humanBone.schema.json
class Vrm1HumanBonePropertyGroup(PropertyGroup):
    node: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBoneNodePropertyGroup
    )

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def node(self) -> Vrm1HumanBoneNodePropertyGroup:  # type: ignore[no-redef]
            ...


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.humanoid.humanBones.schema.json
class Vrm1HumanBonesPropertyGroup(PropertyGroup):
    hips: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    spine: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    chest: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    upper_chest: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    neck: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    head: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_eye: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_eye: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    jaw: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_upper_leg: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_lower_leg: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_foot: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_toes: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_upper_leg: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_lower_leg: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_foot: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_toes: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_shoulder: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_upper_arm: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_lower_arm: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_hand: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_shoulder: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_upper_arm: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_lower_arm: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_hand: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_thumb_metacarpal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_thumb_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_thumb_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_index_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_index_intermediate: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_index_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_middle_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_middle_intermediate: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_middle_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_ring_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_ring_intermediate: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_ring_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_little_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_little_intermediate: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    left_little_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_thumb_metacarpal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_thumb_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_thumb_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_index_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_index_intermediate: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_index_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_middle_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_middle_intermediate: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_middle_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_ring_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_ring_intermediate: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_ring_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_little_proximal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_little_intermediate: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )
    right_little_distal: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanBonePropertyGroup
    )

    # for UI
    pointer_to_last_bone_names_str: ClassVar[dict[int, str]] = {}
    initial_automatic_bone_assignment: BoolProperty(  # type: ignore[valid-type]
        default=True
    )

    def _update_filter_by_human_bone_hierarchy(self, _context: Context) -> None:
        if not isinstance(armature_data := self.id_data, Armature):
            return
        HumanoidStructureBonePropertyGroup.clear_bone_name_candidates_cache(
            human_bone.node
            for human_bone in self.human_bone_name_to_human_bone().values()
        )
        HumanoidStructureBonePropertyGroup.update_all_vrm1_bone_name_candidates(
            armature_data
        )

    filter_by_human_bone_hierarchy: BoolProperty(  # type: ignore[valid-type]
        name="Filter by VRM Human Bone Hierarchy",
        description="Restrict selectable bones by VRM humanoid hierarchy",
        default=True,
        update=_update_filter_by_human_bone_hierarchy,
    )

    allow_non_humanoid_rig: BoolProperty(  # type: ignore[valid-type]
        name="Allow Non-Humanoid Rig",
    )

    def human_bone_name_to_human_bone(
        self,
    ) -> dict[HumanBoneName, Vrm1HumanBonePropertyGroup]:
        return {
            HumanBoneName.HIPS: self.hips,
            HumanBoneName.SPINE: self.spine,
            HumanBoneName.CHEST: self.chest,
            HumanBoneName.UPPER_CHEST: self.upper_chest,
            HumanBoneName.NECK: self.neck,
            HumanBoneName.HEAD: self.head,
            HumanBoneName.LEFT_EYE: self.left_eye,
            HumanBoneName.RIGHT_EYE: self.right_eye,
            HumanBoneName.JAW: self.jaw,
            HumanBoneName.LEFT_UPPER_LEG: self.left_upper_leg,
            HumanBoneName.LEFT_LOWER_LEG: self.left_lower_leg,
            HumanBoneName.LEFT_FOOT: self.left_foot,
            HumanBoneName.LEFT_TOES: self.left_toes,
            HumanBoneName.RIGHT_UPPER_LEG: self.right_upper_leg,
            HumanBoneName.RIGHT_LOWER_LEG: self.right_lower_leg,
            HumanBoneName.RIGHT_FOOT: self.right_foot,
            HumanBoneName.RIGHT_TOES: self.right_toes,
            HumanBoneName.LEFT_SHOULDER: self.left_shoulder,
            HumanBoneName.LEFT_UPPER_ARM: self.left_upper_arm,
            HumanBoneName.LEFT_LOWER_ARM: self.left_lower_arm,
            HumanBoneName.LEFT_HAND: self.left_hand,
            HumanBoneName.RIGHT_SHOULDER: self.right_shoulder,
            HumanBoneName.RIGHT_UPPER_ARM: self.right_upper_arm,
            HumanBoneName.RIGHT_LOWER_ARM: self.right_lower_arm,
            HumanBoneName.RIGHT_HAND: self.right_hand,
            HumanBoneName.LEFT_THUMB_METACARPAL: self.left_thumb_metacarpal,
            HumanBoneName.LEFT_THUMB_PROXIMAL: self.left_thumb_proximal,
            HumanBoneName.LEFT_THUMB_DISTAL: self.left_thumb_distal,
            HumanBoneName.LEFT_INDEX_PROXIMAL: self.left_index_proximal,
            HumanBoneName.LEFT_INDEX_INTERMEDIATE: self.left_index_intermediate,
            HumanBoneName.LEFT_INDEX_DISTAL: self.left_index_distal,
            HumanBoneName.LEFT_MIDDLE_PROXIMAL: self.left_middle_proximal,
            HumanBoneName.LEFT_MIDDLE_INTERMEDIATE: self.left_middle_intermediate,
            HumanBoneName.LEFT_MIDDLE_DISTAL: self.left_middle_distal,
            HumanBoneName.LEFT_RING_PROXIMAL: self.left_ring_proximal,
            HumanBoneName.LEFT_RING_INTERMEDIATE: self.left_ring_intermediate,
            HumanBoneName.LEFT_RING_DISTAL: self.left_ring_distal,
            HumanBoneName.LEFT_LITTLE_PROXIMAL: self.left_little_proximal,
            HumanBoneName.LEFT_LITTLE_INTERMEDIATE: self.left_little_intermediate,
            HumanBoneName.LEFT_LITTLE_DISTAL: self.left_little_distal,
            HumanBoneName.RIGHT_THUMB_METACARPAL: self.right_thumb_metacarpal,
            HumanBoneName.RIGHT_THUMB_PROXIMAL: self.right_thumb_proximal,
            HumanBoneName.RIGHT_THUMB_DISTAL: self.right_thumb_distal,
            HumanBoneName.RIGHT_INDEX_PROXIMAL: self.right_index_proximal,
            HumanBoneName.RIGHT_INDEX_INTERMEDIATE: self.right_index_intermediate,
            HumanBoneName.RIGHT_INDEX_DISTAL: self.right_index_distal,
            HumanBoneName.RIGHT_MIDDLE_PROXIMAL: self.right_middle_proximal,
            HumanBoneName.RIGHT_MIDDLE_INTERMEDIATE: self.right_middle_intermediate,
            HumanBoneName.RIGHT_MIDDLE_DISTAL: self.right_middle_distal,
            HumanBoneName.RIGHT_RING_PROXIMAL: self.right_ring_proximal,
            HumanBoneName.RIGHT_RING_INTERMEDIATE: self.right_ring_intermediate,
            HumanBoneName.RIGHT_RING_DISTAL: self.right_ring_distal,
            HumanBoneName.RIGHT_LITTLE_PROXIMAL: self.right_little_proximal,
            HumanBoneName.RIGHT_LITTLE_INTERMEDIATE: self.right_little_intermediate,
            HumanBoneName.RIGHT_LITTLE_DISTAL: self.right_little_distal,
        }

    def error_messages(self) -> Sequence[str]:
        if self.allow_non_humanoid_rig:
            return []
        messages = [
            message for _, message in self.human_bone_duplication_error_messages()
        ]

        human_bone_name_to_human_bone = self.human_bone_name_to_human_bone()
        for human_bone_name, human_bone in human_bone_name_to_human_bone.items():
            specification = HumanBoneSpecifications.get(human_bone_name)
            bone_name = human_bone.node.bone_name
            if not bone_name:
                if specification.requirement:
                    messages.append(
                        pgettext(
                            'Please assign Required VRM Human Bone "{human_bone_name}".'
                        ).format(human_bone_name=specification.title)
                    )
                continue
            if (
                self.filter_by_human_bone_hierarchy
                and bone_name not in human_bone.node.bone_name_candidates
            ):
                messages.append(
                    pgettext(
                        'Couldn\'t assign "{bone_name}" bone'
                        + ' to VRM Human Bone "{human_bone_name}". '
                    ).format(bone_name=bone_name, human_bone_name=specification.title)
                )
                continue
            if not specification.parent_requirement:
                continue
            if not specification.parent_name:
                _logger.error("No parent for '%s' in spec", human_bone_name)
                continue
            parent = human_bone_name_to_human_bone.get(specification.parent_name)
            if not parent:
                _logger.error("No parent for '%s' in dict", human_bone_name)
                continue
            parent_specification = specification.parent
            if not parent_specification:
                _logger.error("No parent specification for '%s'", human_bone_name)
                continue
            if not parent.node.bone_name:
                messages.append(
                    pgettext(
                        'Please assign "{parent_name}"'
                        + ' because "{name}" requires it as its child bone.'
                    ).format(
                        name=specification.title,
                        parent_name=parent_specification.title,
                    )
                )

        return messages

    def bones_are_correctly_assigned(self) -> bool:
        return len(self.error_messages()) == 0

    def human_bone_duplication_error_messages(self) -> list[tuple[str, str]]:
        messages: list[tuple[str, str]] = []
        bone_name_to_human_bone_titles: dict[str, list[str]] = {}
        for name, human_bone in self.human_bone_name_to_human_bone().items():
            bone_name = human_bone.node.bone_name
            if not bone_name:
                continue

            human_bone_titles = bone_name_to_human_bone_titles.get(bone_name)
            if human_bone_titles is None:
                human_bone_titles = []
                bone_name_to_human_bone_titles[bone_name] = human_bone_titles
            human_bone_titles.append(HumanBoneSpecifications.get(name).title)

        for bone_name, human_bone_titles in bone_name_to_human_bone_titles.items():
            if len(human_bone_titles) < 2:
                continue
            messages.append(
                (
                    bone_name,
                    pgettext(
                        'Bone "{bone_name}" is assigned to multiple VRM Human Bones:'
                        + " {human_bone_names}."
                    ).format(
                        bone_name=bone_name,
                        human_bone_names=", ".join(human_bone_titles),
                    ),
                )
            )
        return messages

    @staticmethod
    def fixup_human_bones(obj: Object) -> None:
        armature_data = obj.data
        if obj.type != "ARMATURE" or not isinstance(armature_data, Armature):
            return

        human_bones = get_armature_extension(armature_data).vrm1.humanoid.human_bones

        # If the same Blender bone is set in multiple bone maps, delete one of them
        fixup = True
        while fixup:
            fixup = False
            found_node_bone_names: list[str] = []
            for human_bone in human_bones.human_bone_name_to_human_bone().values():
                if not human_bone.node.bone_name:
                    continue
                if human_bone.node.bone_name not in found_node_bone_names:
                    found_node_bone_names.append(human_bone.node.bone_name)
                    continue
                human_bone.node.bone_name = ""
                fixup = True
                break

    @staticmethod
    def update_all_bone_name_candidates(
        context: Context,
        armature_data_name: str,
        *,
        force: bool = False,
    ) -> None:
        armature_data = context.blend_data.armatures.get(armature_data_name)
        if not isinstance(armature_data, Armature):
            return

        ext = get_armature_extension(armature_data)
        if not ext.is_vrm1():
            return

        bone_names_str = "\n".join(
            sorted(
                bone.name + "\n" + (parent.name if (parent := bone.parent) else "")
                for bone in armature_data.bones.values()
            )
        )
        human_bones = ext.vrm1.humanoid.human_bones
        pointer_key = human_bones.as_pointer()
        pointer_to_last_bone_names_str = human_bones.pointer_to_last_bone_names_str
        last_bone_names_str = pointer_to_last_bone_names_str.get(pointer_key)
        if not force and last_bone_names_str == bone_names_str:
            return
        pointer_to_last_bone_names_str[pointer_key] = bone_names_str

        HumanoidStructureBonePropertyGroup.update_all_vrm1_bone_name_candidates(
            armature_data
        )

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def hips(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def spine(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def chest(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def upper_chest(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def neck(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def head(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def left_eye(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def right_eye(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def jaw(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def left_upper_leg(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_lower_leg(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_foot(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def left_toes(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def right_upper_leg(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_lower_leg(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_foot(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def right_toes(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def left_shoulder(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def left_upper_arm(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_lower_arm(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_hand(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def right_shoulder(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_upper_arm(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_lower_arm(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_hand(self) -> Vrm1HumanBonePropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def left_thumb_metacarpal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_thumb_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_thumb_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_index_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_index_intermediate(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_index_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_middle_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_middle_intermediate(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_middle_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_ring_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_ring_intermediate(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_ring_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_little_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_little_intermediate(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def left_little_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_thumb_metacarpal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_thumb_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_thumb_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_index_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_index_intermediate(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_index_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_middle_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_middle_intermediate(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_middle_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_ring_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_ring_intermediate(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_ring_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_little_proximal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_little_intermediate(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...
        @property
        def right_little_distal(  # type: ignore[no-redef]
            self,
        ) -> Vrm1HumanBonePropertyGroup: ...

        initial_automatic_bone_assignment: bool  # type: ignore[no-redef]
        filter_by_human_bone_hierarchy: bool  # type: ignore[no-redef]
        allow_non_humanoid_rig: bool  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.humanoid.schema.json
class Vrm1HumanoidPropertyGroup(PropertyGroup):
    human_bones: PointerProperty(type=Vrm1HumanBonesPropertyGroup)  # type: ignore[valid-type]

    # for T-Pose
    def _update_pose_library(self, _context: Context) -> None:
        self.pose_marker_name = ""

    (
        pose_enum,
        (
            POSE_AUTO_POSE,
            POSE_REST_POSITION_POSE,
            POSE_CURRENT_POSE,
            POSE_CUSTOM_POSE,
        ),
    ) = property_group_enum(
        (
            "autoPose",
            "Auto",
            "Auto Pose",
            "ARMATURE_DATA",
            3,
        ),
        (
            "restPositionPose",
            "Rest Position",
            "Rest Position Pose",
            "ARMATURE_DATA",
            0,
        ),
        (
            "currentPose",
            "Current Pose",
            "Current Pose",
            "ARMATURE_DATA",
            1,
        ),
        (
            "customPose",
            "Custom Pose",
            "Custom Pose",
            "ARMATURE_DATA",
            2,
        ),
    )

    pose: EnumProperty(  # type: ignore[valid-type]
        items=pose_enum.items(),
        name="T-Pose",
        description="T-Pose",
        default=POSE_AUTO_POSE.identifier,
    )

    pose_library: PointerProperty(  # type: ignore[valid-type]
        type=Action,
        update=_update_pose_library,
    )
    pose_marker_name: StringProperty()  # type: ignore[valid-type]

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def human_bones(self) -> Vrm1HumanBonesPropertyGroup:  # type: ignore[no-redef]
            ...

        pose: str  # type: ignore[no-redef]
        pose_library: Optional[Action]  # type: ignore[no-redef]
        pose_marker_name: str  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.lookAt.rangeMap.schema.json
class Vrm1LookAtRangeMapPropertyGroup(PropertyGroup):
    input_max_value: FloatProperty(  # type: ignore[valid-type]
        name="Input Max Value",
        min=0.0001,  # https://github.com/pixiv/three-vrm/issues/1197#issuecomment-1498492002
        default=90.0,
        max=180.0,
    )
    output_scale: FloatProperty(  # type: ignore[valid-type]
        name="Output Scale",
        default=10.0,
    )

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        input_max_value: float  # type: ignore[no-redef]
        output_scale: float  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.lookAt.schema.json
class Vrm1LookAtPropertyGroup(PropertyGroup):
    offset_from_head_bone: FloatVectorProperty(  # type: ignore[valid-type]
        name="Offset From Head Bone",
        size=3,
        subtype="TRANSLATION",
        unit="LENGTH",
        default=(0, 0, 0),
    )

    (
        type_enum,
        (
            TYPE_BONE,
            TYPE_EXPRESSION,
        ),
    ) = property_group_enum(
        ("bone", "Bone", "Bone", "BONE_DATA", 0),
        (
            "expression",
            "Expression" + DISABLE_TRANSLATION,
            "Expression",
            "SHAPEKEY_DATA",
            1,
        ),
    )

    type: EnumProperty(  # type: ignore[valid-type]
        name="Type",
        items=type_enum.items(),
    )

    range_map_horizontal_inner: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1LookAtRangeMapPropertyGroup,
    )
    range_map_horizontal_outer: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1LookAtRangeMapPropertyGroup,
    )
    range_map_vertical_down: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1LookAtRangeMapPropertyGroup,
    )
    range_map_vertical_up: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1LookAtRangeMapPropertyGroup,
    )

    enable_preview: BoolProperty(  # type: ignore[valid-type]
        name="Enable Preview",
    )
    preview_target_bpy_object: PointerProperty(  # type: ignore[valid-type]
        type=Object,
        name="Preview Target",
    )
    previous_preview_matrix: FloatVectorProperty(  # type: ignore[valid-type]
        size=16,
    )

    @staticmethod
    def update_all_previews(context: Context) -> None:
        for armature_object in context.visible_objects:
            if armature_object.type != "ARMATURE":
                continue
            armature_data = armature_object.data
            if not isinstance(armature_data, Armature):
                continue
            vrm1 = get_armature_extension(armature_data).vrm1
            look_at = vrm1.look_at
            look_at.update_preview(context, armature_object, vrm1, check_only=False)

    def update_preview(
        self,
        _context: Context,
        armature_object: Object,
        vrm1: "Vrm1PropertyGroup",
        *,
        check_only: bool,
    ) -> (
        # Returns True if a resource-intensive operation is executed according to
        # SceneWatcher's criteria.
        bool
    ):
        if not self.enable_preview:
            return False

        preview_target_bpy_object = self.preview_target_bpy_object
        if not preview_target_bpy_object:
            return False

        head_bone_name = vrm1.humanoid.human_bones.head.node.bone_name
        if not head_bone_name:
            return False

        head_pose_bone = armature_object.pose.bones.get(head_bone_name)
        if not head_pose_bone:
            return False

        head_parent_pose_bone = head_pose_bone.parent
        if not head_parent_pose_bone:
            return False

        to_translation = preview_target_bpy_object.matrix_world.to_translation()
        preview_matrix = [
            float(e)
            for row in (
                Matrix.Translation(-to_translation)
                @ armature_object.matrix_world
                @ head_pose_bone.matrix
            )
            for e in row
        ]
        if len(preview_matrix) == len(self.previous_preview_matrix) and all(
            abs(a - b) < float_info.epsilon
            for a, b in zip(preview_matrix, self.previous_preview_matrix)
        ):
            return False

        if check_only:
            return True

        self.previous_preview_matrix = preview_matrix

        # TODO: Honor t-pose action
        rest_head_bone_matrix = (
            armature_object.matrix_world
            @ head_pose_bone.bone.convert_local_to_pose(
                Matrix(),
                head_pose_bone.bone.matrix_local,
            )
        )
        rest_head_bone_inverted_rotation = (
            rest_head_bone_matrix.to_quaternion().inverted()
        )

        head_bone_without_rotation_matrix = (
            armature_object.matrix_world
            @ head_pose_bone.bone.convert_local_to_pose(
                Matrix(),
                head_pose_bone.bone.matrix_local,
                parent_matrix=head_parent_pose_bone.matrix,
                parent_matrix_local=head_parent_pose_bone.bone.matrix_local,
            )
        )

        local_target_translation = (
            head_bone_without_rotation_matrix
        ).inverted_safe() @ to_translation - Vector(self.offset_from_head_bone)
        forward_vector = rest_head_bone_inverted_rotation @ Vector((0, -1, 0))
        right_vector = rest_head_bone_inverted_rotation @ Vector((-1, 0, 0))
        up_vector = rest_head_bone_inverted_rotation @ Vector((0, 0, 1))

        # logger.warning(f"local_target_translation={dump(local_target_translation)}")
        # logger.warning(f"forward={dump(forward_vector)}")
        # logger.warning(f"right={dump(right_vector)}")
        # logger.warning(f"up={dump(up_vector)}")

        forward_length = local_target_translation.dot(forward_vector)
        right_length = local_target_translation.dot(right_vector)
        up_length = local_target_translation.dot(up_vector)

        # https://github.com/vrm-c/vrm-specification/blob/0861a66eb2f2b76835322d775678047d616536b3/specification/VRMC_vrm-1.0/lookAt.md?plain=1#L180
        if abs(forward_length) < float_info.epsilon:
            return True

        yaw_degrees = math.degrees(math.atan2(right_length, forward_length))
        pitch_degrees = math.degrees(
            math.atan2(
                up_length,
                math.sqrt(math.pow(right_length, 2) + math.pow(forward_length, 2)),
            )
        )
        if vrm1.look_at.type == vrm1.look_at.TYPE_BONE.identifier:
            self._apply_eye_bone_preview(
                vrm1,
                yaw_degrees,
                pitch_degrees,
                armature_object,
                HumanBoneName.RIGHT_EYE,
            )
            self._apply_eye_bone_preview(
                vrm1,
                yaw_degrees,
                pitch_degrees,
                armature_object,
                HumanBoneName.LEFT_EYE,
            )
        elif vrm1.look_at.type == vrm1.look_at.TYPE_EXPRESSION.identifier:
            self._apply_expression_preview(vrm1, yaw_degrees, pitch_degrees)

        return True

    # https://github.com/vrm-c/vrm-specification/blob/0861a66eb2f2b76835322d775678047d616536b3/specification/VRMC_vrm-1.0/lookAt.md?plain=1#L230
    def _apply_eye_bone_preview(
        self,
        vrm1: "Vrm1PropertyGroup",
        yaw_degrees: float,
        pitch_degrees: float,
        armature_object: Object,
        human_bone_name: HumanBoneName,
    ) -> None:
        if human_bone_name == HumanBoneName.RIGHT_EYE:
            range_map_horizontal_right = vrm1.look_at.range_map_horizontal_outer
            range_map_horizontal_left = vrm1.look_at.range_map_horizontal_inner
            pose_bone = armature_object.pose.bones.get(
                vrm1.humanoid.human_bones.right_eye.node.bone_name
            )
        elif human_bone_name == HumanBoneName.LEFT_EYE:
            range_map_horizontal_right = vrm1.look_at.range_map_horizontal_inner
            range_map_horizontal_left = vrm1.look_at.range_map_horizontal_outer
            pose_bone = armature_object.pose.bones.get(
                vrm1.humanoid.human_bones.left_eye.node.bone_name
            )
        else:
            return

        range_map_vertical_up = vrm1.look_at.range_map_vertical_up
        range_map_vertical_down = vrm1.look_at.range_map_vertical_down

        if not pose_bone:
            return

        parent_pose_bone = pose_bone.parent
        if not parent_pose_bone:
            return

        if yaw_degrees < 0:
            yaw_degrees = (
                -min(abs(yaw_degrees), range_map_horizontal_left.input_max_value)
                / range_map_horizontal_left.input_max_value
                * range_map_horizontal_left.output_scale
            )
        else:
            yaw_degrees = (
                min(abs(yaw_degrees), range_map_horizontal_right.input_max_value)
                / range_map_horizontal_right.input_max_value
                * range_map_horizontal_right.output_scale
            )

        if pitch_degrees < 0:
            # down
            pitch_degrees = (
                -min(abs(pitch_degrees), range_map_vertical_down.input_max_value)
                / range_map_vertical_down.input_max_value
                * range_map_vertical_down.output_scale
            )
        else:
            # up
            pitch_degrees = (
                min(abs(pitch_degrees), range_map_vertical_up.input_max_value)
                / range_map_vertical_up.input_max_value
                * range_map_vertical_up.output_scale
            )

        # TODO: Honor t-pose action
        rest_bone_matrix = (
            armature_object.matrix_world
            @ pose_bone.bone.convert_local_to_pose(
                Matrix(),
                pose_bone.bone.matrix_local,
            )
        )
        reset_bone_inverted_rotation = rest_bone_matrix.to_quaternion().inverted()

        forward_vector = reset_bone_inverted_rotation @ Vector((0, -1, 0))
        right_vector = reset_bone_inverted_rotation @ Vector((-1, 0, 0))
        up_vector = reset_bone_inverted_rotation @ Vector((0, 0, 1))

        # logger.warning(f"{yaw_degrees=} {pitch_degrees=}")
        # logger.warning(f"forward={dump(forward_vector)}")
        # logger.warning(f"right={dump(right_vector)}")
        # logger.warning(f"up={dump(up_vector)}")

        rotation = Quaternion(
            forward_vector.cross(right_vector), math.radians(yaw_degrees)
        ) @ Quaternion(forward_vector.cross(up_vector), math.radians(pitch_degrees))
        # logger.warning(f"rotation={dump(rotation)}")

        set_rotation_without_mode_change(pose_bone, rotation)

    # https://github.com/vrm-c/vrm-specification/blob/0861a66eb2f2b76835322d775678047d616536b3/specification/VRMC_vrm-1.0/lookAt.md?plain=1#L258
    def _apply_expression_preview(
        self,
        vrm1: "Vrm1PropertyGroup",
        yaw_degrees: float,
        pitch_degrees: float,
    ) -> None:
        range_map_horizontal_outer = vrm1.look_at.range_map_horizontal_outer
        range_map_vertical_up = vrm1.look_at.range_map_vertical_up
        range_map_vertical_down = vrm1.look_at.range_map_vertical_down
        look_left = vrm1.expressions.preset.look_left
        look_right = vrm1.expressions.preset.look_right
        look_up = vrm1.expressions.preset.look_up
        look_down = vrm1.expressions.preset.look_down
        # horizontal
        if yaw_degrees < 0:
            # left
            yaw_weight = (
                min(abs(yaw_degrees), range_map_horizontal_outer.input_max_value)
                / range_map_horizontal_outer.input_max_value
                * range_map_horizontal_outer.output_scale
            )
            look_left.preview = yaw_weight
            look_right.preview = 0
        else:
            # right
            yaw_weight = (
                min(yaw_degrees, range_map_horizontal_outer.input_max_value)
                / range_map_horizontal_outer.input_max_value
                * range_map_horizontal_outer.output_scale
            )
            look_left.preview = 0
            look_right.preview = yaw_weight

        # vertical
        if pitch_degrees < 0:
            # down
            pitch_weight = (
                min(abs(pitch_degrees), range_map_vertical_down.input_max_value)
                / range_map_vertical_down.input_max_value
                * range_map_vertical_down.output_scale
            )
            look_down.preview = pitch_weight
            look_up.preview = 0
        else:
            # up
            pitch_weight = (
                min(pitch_degrees, range_map_vertical_up.input_max_value)
                / range_map_vertical_up.input_max_value
                * range_map_vertical_up.output_scale
            )
            look_down.preview = 0
            look_up.preview = pitch_weight

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        offset_from_head_bone: Sequence[float]  # type: ignore[no-redef]
        type: str  # type: ignore[no-redef]

        @property
        def range_map_horizontal_inner(  # type: ignore[no-redef]
            self,
        ) -> Vrm1LookAtRangeMapPropertyGroup: ...
        @property
        def range_map_horizontal_outer(  # type: ignore[no-redef]
            self,
        ) -> Vrm1LookAtRangeMapPropertyGroup: ...
        @property
        def range_map_vertical_down(  # type: ignore[no-redef]
            self,
        ) -> Vrm1LookAtRangeMapPropertyGroup: ...
        @property
        def range_map_vertical_up(  # type: ignore[no-redef]
            self,
        ) -> Vrm1LookAtRangeMapPropertyGroup: ...

        enable_preview: bool  # type: ignore[no-redef]
        preview_target_bpy_object: Optional[Object]  # type: ignore[no-redef]
        previous_preview_matrix: Sequence[float]  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.firstPerson.meshAnnotation.schema.json
class Vrm1MeshAnnotationPropertyGroup(PropertyGroup):
    node: PointerProperty(  # type: ignore[valid-type]
        type=MeshObjectPropertyGroup
    )
    type_enum, __types = property_group_enum(
        ("auto", "Auto", "", "NONE", 0),
        ("both", "Both", "", "NONE", 1),
        ("thirdPersonOnly", "Third-Person Only", "", "NONE", 2),
        ("firstPersonOnly", "First-Person Only", "", "NONE", 3),
    )
    type: EnumProperty(  # type: ignore[valid-type]
        items=type_enum.items(),
        name="First Person Type",
    )

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def node(self) -> MeshObjectPropertyGroup:  # type: ignore[no-redef]
            ...

        type: str  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.firstPerson.schema.json
class Vrm1FirstPersonPropertyGroup(PropertyGroup):
    mesh_annotations: CollectionProperty(  # type: ignore[valid-type]
        name="Mesh Annotations",
        type=Vrm1MeshAnnotationPropertyGroup,
    )

    # for UI
    active_mesh_annotation_index: IntProperty(min=0)  # type: ignore[valid-type]

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def mesh_annotations(  # type: ignore[no-redef]
            self,
        ) -> CollectionPropertyProtocol[Vrm1MeshAnnotationPropertyGroup]: ...

        active_mesh_annotation_index: int  # type: ignore[no-redef]


def reset_expression_material_binds(context: Context) -> None:
    clear_expression_material_binds(context)
    for armature_data in context.blend_data.armatures:
        Vrm1ExpressionPropertyGroup.apply_previews(context, armature_data)


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.expressions.expression.morphTargetBind.schema.json
class Vrm1MorphTargetBindPropertyGroup(PropertyGroup):
    def _update_preview(self, context: Context) -> None:
        if not isinstance(armature_data := self.id_data, Armature):
            return
        Vrm1ExpressionPropertyGroup.apply_previews(context, armature_data)

    node: PointerProperty(  # type: ignore[valid-type]
        type=MeshObjectPropertyGroup,
        update=_update_preview,
    )
    index: StringProperty(  # type: ignore[valid-type]
        update=_update_preview,
    )
    weight: FloatProperty(  # type: ignore[valid-type]
        min=0,
        default=1,
        max=1,
        update=_update_preview,
    )

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def node(self) -> MeshObjectPropertyGroup:  # type: ignore[no-redef]
            ...

        index: str  # type: ignore[no-redef]
        weight: float  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.expressions.expression.materialColorBind.schema.json
class Vrm1MaterialColorBindPropertyGroup(PropertyGroup):
    material: PointerProperty(  # type: ignore[valid-type]
        name="Material",
        type=Material,
        update=lambda _, context: reset_expression_material_binds(context),
    )

    (
        type_enum,
        (
            TYPE_COLOR,
            TYPE_EMISSION_COLOR,
            TYPE_SHADE_COLOR,
            TYPE_MATCAP_COLOR,
            TYPE_RIM_COLOR,
            TYPE_OUTLINE_COLOR,
        ),
    ) = property_group_enum(
        ("color", "Color", "", "NONE", 0),
        ("emissionColor", "Emission Color", "", "NONE", 1),
        ("shadeColor", "Shade Color", "", "NONE", 2),
        ("matcapColor", "Matcap Color", "", "NONE", 5),
        ("rimColor", "Rim Color", "", "NONE", 3),
        ("outlineColor", "Outline Color", "", "NONE", 4),
    )
    type: EnumProperty(  # type: ignore[valid-type]
        name="Type",
        items=type_enum.items(),
        update=lambda _, context: reset_expression_material_binds(context),
    )
    target_value: FloatVectorProperty(  # type: ignore[valid-type]
        name="Target Value",
        size=4,
        subtype="COLOR",
        min=0,
        soft_max=1,
    )

    def _get_target_value_as_rgb(self) -> tuple[float, float, float]:
        return (
            self.target_value[0],
            self.target_value[1],
            self.target_value[2],
        )

    def _set_target_value_as_rgb(self, value: Sequence[float]) -> None:
        if len(value) < 3:
            return
        self.target_value = (
            value[0],
            value[1],
            value[2],
            self.target_value[3],
        )

    target_value_as_rgb: FloatVectorProperty(  # type: ignore[valid-type]
        name="Target Value",
        size=3,
        subtype="COLOR",
        get=_get_target_value_as_rgb,
        set=_set_target_value_as_rgb,
    )

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        material: Optional[Material]  # type: ignore[no-redef]
        type: str  # type: ignore[no-redef]
        target_value: Sequence[float]  # type: ignore[no-redef]
        target_value_as_rgb: Sequence[float]  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.expressions.expression.textureTransformBind.schema.json
class Vrm1TextureTransformBindPropertyGroup(PropertyGroup):
    material: PointerProperty(  # type: ignore[valid-type]
        name="Material",
        type=Material,
        update=lambda _, context: reset_expression_material_binds(context),
    )
    scale: FloatVectorProperty(  # type: ignore[valid-type]
        size=2,
        default=(1, 1),
    )
    offset: FloatVectorProperty(  # type: ignore[valid-type]
        size=2,
        default=(0, 0),
    )
    show_experimental_preview_feature: BoolProperty(  # type: ignore[valid-type]
        name="[Experimental] Show Preview Feature"
    )

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        material: Optional[Material]  # type: ignore[no-redef]
        scale: Sequence[float]  # type: ignore[no-redef]
        offset: Sequence[float]  # type: ignore[no-redef]
        show_experimental_preview_feature: bool  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.expressions.expression.schema.json
class Vrm1ExpressionPropertyGroup(PropertyGroup):
    morph_target_binds: CollectionProperty(  # type: ignore[valid-type]
        type=Vrm1MorphTargetBindPropertyGroup
    )
    material_color_binds: CollectionProperty(  # type: ignore[valid-type]
        type=Vrm1MaterialColorBindPropertyGroup
    )
    texture_transform_binds: CollectionProperty(  # type: ignore[valid-type]
        type=Vrm1TextureTransformBindPropertyGroup
    )

    materials_to_update: CollectionProperty(  # type: ignore[valid-type]
        type=MaterialPropertyGroup, options={"HIDDEN"}
    )

    expression_override_type_enum, __expression_override_types = property_group_enum(
        ("none", "None", "", "NONE", 0),
        ("block", "Block", "", "NONE", 1),
        ("blend", "Blend", "", "NONE", 2),
    )

    pending_preview_update_armature_data_names: ClassVar[list[str]] = []

    def _update_preview(self, context: Context) -> None:
        if not self.name:
            _logger.debug("Unnamed expression: %s", type(self))
            return

        armature_data = self.id_data
        if not isinstance(armature_data, Armature):
            # This is getting triggered after importing VRMA files
            _logger.error("No armature for %s", self.name)
            return

        if defer_shape_key_update(context):
            if (
                armature_data.name
                not in self.pending_preview_update_armature_data_names
            ):
                self.pending_preview_update_armature_data_names.append(
                    armature_data.name
                )
            return

        self.apply_previews(context, armature_data)

    @classmethod
    def apply_pending_preview_update_to_armatures(cls, context: Context) -> None:
        for armature_data_name in cls.pending_preview_update_armature_data_names:
            armature_data = context.blend_data.armatures.get(armature_data_name)
            if not armature_data:
                continue
            cls.apply_previews(context, armature_data)
        cls.pending_preview_update_armature_data_names.clear()

    @classmethod
    def apply_previews(cls, context: Context, armature_data: Armature) -> None:
        expressions = get_armature_extension(armature_data).vrm1.expressions
        preset_and_expressions: list[
            tuple[Optional[ExpressionPreset], Vrm1ExpressionPropertyGroup]
        ] = [
            *expressions.preset.expression_preset_and_expressions(),
            *[(None, expression) for expression in expressions.custom],
        ]

        mouth_block_rate = 0.0
        blink_block_rate = 0.0
        look_at_block_rate = 0.0
        for _, expression in preset_and_expressions:
            preview = expression.preview
            if preview < float_info.epsilon:
                continue

            override_mouth = expression.override_mouth
            override_blink = expression.override_blink
            override_look_at = expression.override_look_at
            if override_mouth == "blend":
                mouth_block_rate += preview
            if override_blink == "blend":
                blink_block_rate += preview
            if override_look_at == "blend":
                look_at_block_rate += preview

            if override_mouth == "block":
                mouth_block_rate = 1.0
            if override_blink == "block":
                blink_block_rate = 1.0
            if override_look_at == "block":
                look_at_block_rate = 1.0

        mouth_blend_factor = max(0.0, min(1 - mouth_block_rate, 1.0))
        blink_blend_factor = max(0.0, min(1 - blink_block_rate, 1.0))
        look_at_blend_factor = max(0.0, min(1 - look_at_block_rate, 1.0))

        mesh_object_name_to_key_block_name_to_value: dict[str, dict[str, float]] = {}
        material_name_to_color_type_to_vector: dict[str, dict[str, Vector]] = {}
        material_name_to_uv_transform: dict[str, tuple[float, Vector, Vector]] = {}
        for preset, expression in preset_and_expressions:
            if expression.is_binary:
                # https://github.com/vrm-c/vrm-specification/blob/5b1071b9da1d60bb1bab0b70754615127fc43e9e/specification/VRMC_vrm-1.0/expressions.md?plain=1#L46
                preview = 1.0 if expression.preview > 0.5 else 0.0
            else:
                preview = expression.preview

            if preset:
                if preset.mouth:
                    preview *= mouth_blend_factor
                elif preset.blink:
                    preview *= blink_blend_factor
                elif preset.look_at:
                    preview *= look_at_blend_factor

            for texture_transform_bind in expression.texture_transform_binds:
                material = texture_transform_bind.material
                if not material:
                    continue
                mtoon1 = get_material_extension(material).mtoon1
                if not mtoon1.enabled:
                    continue
                uv_transform: Optional[tuple[float, Vector, Vector]] = (
                    material_name_to_uv_transform.get(material.name)
                )
                if not uv_transform:
                    uv_transform = (
                        0,
                        Vector((0, 0)),
                        Vector((0, 0)),
                    )
                material_name_to_uv_transform[material.name] = (
                    uv_transform[0] + preview,
                    uv_transform[1] + Vector(texture_transform_bind.scale) * preview,
                    uv_transform[2] + Vector(texture_transform_bind.offset) * preview,
                )

            for material_color_bind in expression.material_color_binds:
                material = material_color_bind.material
                if not material:
                    continue
                mtoon1 = get_material_extension(material).mtoon1
                if not mtoon1.enabled:
                    continue
                if (
                    material_color_bind.type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_COLOR.identifier
                ):
                    target_vector = Vector(material_color_bind.target_value)
                    default_vector = Vector(
                        mtoon1.pbr_metallic_roughness.base_color_factor
                    )
                elif (
                    material_color_bind.type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_EMISSION_COLOR.identifier
                ):
                    target_vector = Vector(material_color_bind.target_value_as_rgb)
                    default_vector = Vector(mtoon1.emissive_factor)
                elif (
                    material_color_bind.type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_SHADE_COLOR.identifier
                ):
                    target_vector = Vector(material_color_bind.target_value_as_rgb)
                    default_vector = Vector(
                        mtoon1.extensions.vrmc_materials_mtoon.shade_color_factor
                    )
                elif (
                    material_color_bind.type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_MATCAP_COLOR.identifier
                ):
                    target_vector = Vector(material_color_bind.target_value_as_rgb)
                    default_vector = Vector(
                        mtoon1.extensions.vrmc_materials_mtoon.matcap_factor
                    )
                elif (
                    material_color_bind.type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_RIM_COLOR.identifier
                ):
                    target_vector = Vector(material_color_bind.target_value_as_rgb)
                    default_vector = Vector(
                        mtoon1.extensions.vrmc_materials_mtoon.parametric_rim_color_factor
                    )
                elif (
                    material_color_bind.type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_OUTLINE_COLOR.identifier
                ):
                    target_vector = Vector(material_color_bind.target_value_as_rgb)
                    default_vector = Vector(
                        mtoon1.extensions.vrmc_materials_mtoon.outline_color_factor
                    )
                else:
                    continue

                color_type_to_vector = material_name_to_color_type_to_vector.get(
                    material.name
                )
                if not color_type_to_vector:
                    color_type_to_vector = {}
                    material_name_to_color_type_to_vector[material.name] = (
                        color_type_to_vector
                    )

                current_vector = color_type_to_vector.get(material_color_bind.type)
                if current_vector is None:
                    current_vector = (target_vector - default_vector) * preview
                else:
                    current_vector = (
                        current_vector + (target_vector - default_vector) * preview
                    )
                color_type_to_vector[material_color_bind.type] = current_vector

            for morph_target_bind in expression.morph_target_binds:
                value = morph_target_bind.weight * preview

                mesh_object = morph_target_bind.node.bpy_object
                if not mesh_object:
                    continue
                mesh_object_name = mesh_object.name
                if not mesh_object_name:
                    continue
                key_block_name = morph_target_bind.index
                key_block_name_to_value = (
                    mesh_object_name_to_key_block_name_to_value.get(mesh_object_name)
                )
                if not key_block_name_to_value:
                    mesh_object_name_to_key_block_name_to_value[mesh_object_name] = {
                        key_block_name: value
                    }
                    continue
                key_block_name_to_value[key_block_name] = (
                    key_block_name_to_value.get(key_block_name, 0) + value
                )

        for material_name, (
            total_preview,
            scale,
            offset,
        ) in material_name_to_uv_transform.items():
            material = context.blend_data.materials.get(material_name)
            if not material:
                continue
            mtoon1 = get_material_extension(material).mtoon1
            for texture_info in mtoon1.all_texture_info():
                if isinstance(texture_info, Mtoon1MatcapTextureInfoPropertyGroup):
                    continue
                khr_texture_transform = texture_info.extensions.khr_texture_transform
                khr_texture_transform.set_texture_uv(
                    shader.UV_GROUP_EXPRESSION_UV_OFFSET_BIND_LABEL,
                    offset - Vector(khr_texture_transform.offset) * total_preview,
                )
                khr_texture_transform.set_texture_uv(
                    shader.UV_GROUP_EXPRESSION_UV_SCALE_BIND_LABEL,
                    scale - Vector(khr_texture_transform.scale) * total_preview,
                )

        for (
            material_name,
            color_type_to_vector,
        ) in material_name_to_color_type_to_vector.items():
            material = context.blend_data.materials.get(material_name)
            if not material:
                continue
            mtoon1 = get_material_extension(material).mtoon1
            for material_color_bind_type, vector in color_type_to_vector.items():
                if (
                    material_color_bind_type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_COLOR.identifier
                ):
                    mtoon1.set_vector3(
                        shader.OUTPUT_GROUP_NAME,
                        shader.OUTPUT_GROUP_EXPRESSION_COLOR_BIND_LABEL,
                        vector.xyz,
                    )
                    mtoon1.set_value(
                        shader.OUTPUT_GROUP_NAME,
                        shader.OUTPUT_GROUP_EXPRESSION_COLOR_ALPHA_BIND_LABEL,
                        vector.w,
                    )
                elif (
                    material_color_bind_type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_EMISSION_COLOR.identifier
                ):
                    mtoon1.set_vector3(
                        shader.OUTPUT_GROUP_NAME,
                        shader.OUTPUT_GROUP_EXPRESSION_EMISSION_COLOR_BIND_LABEL,
                        vector.xyz,
                    )
                elif (
                    material_color_bind_type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_SHADE_COLOR.identifier
                ):
                    mtoon1.set_vector3(
                        shader.OUTPUT_GROUP_NAME,
                        shader.OUTPUT_GROUP_EXPRESSION_SHADE_COLOR_BIND_LABEL,
                        vector.xyz,
                    )
                elif (
                    material_color_bind_type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_MATCAP_COLOR.identifier
                ):
                    mtoon1.set_vector3(
                        shader.OUTPUT_GROUP_NAME,
                        shader.OUTPUT_GROUP_EXPRESSION_MATCAP_COLOR_BIND_LABEL,
                        vector.xyz,
                    )
                elif (
                    material_color_bind_type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_RIM_COLOR.identifier
                ):
                    mtoon1.set_vector3(
                        shader.OUTPUT_GROUP_NAME,
                        shader.OUTPUT_GROUP_EXPRESSION_RIM_COLOR_BIND_LABEL,
                        vector.xyz,
                    )
                elif (
                    material_color_bind_type
                    == Vrm1MaterialColorBindPropertyGroup.TYPE_OUTLINE_COLOR.identifier
                ):
                    mtoon1.set_vector3(
                        shader.OUTPUT_GROUP_NAME,
                        shader.OUTPUT_GROUP_EXPRESSION_OUTLINE_COLOR_BIND_LABEL,
                        vector.xyz,
                    )

        mesh_data_name_to_key_block_name_to_total_value: dict[
            str, dict[str, float]
        ] = {}
        for (
            mesh_object_name,
            key_block_name_to_value,
        ) in mesh_object_name_to_key_block_name_to_value.items():
            mesh_object = context.blend_data.objects.get(mesh_object_name)
            if not mesh_object:
                continue
            mesh_data = mesh_object.data
            if not isinstance(mesh_data, Mesh):
                continue
            key_block_name_to_total_value = (
                mesh_data_name_to_key_block_name_to_total_value.get(mesh_data.name)
            )
            if not key_block_name_to_total_value:
                mesh_data_name_to_key_block_name_to_total_value[mesh_data.name] = (
                    key_block_name_to_value
                )
                continue
            for key_block_name, value in key_block_name_to_value.items():
                key_block_name_to_total_value[key_block_name] = (
                    key_block_name_to_total_value.get(key_block_name, 0) + value
                )

        for (
            mesh_data_name,
            key_block_name_to_value,
        ) in mesh_data_name_to_key_block_name_to_total_value.items():
            mesh_data = context.blend_data.meshes.get(mesh_data_name)
            if not mesh_data:
                continue
            shape_keys = mesh_data.shape_keys
            if not shape_keys:
                continue
            key_blocks = shape_keys.key_blocks
            if not key_blocks:
                continue
            for key_block_name, value in key_block_name_to_value.items():
                key_block = key_blocks.get(key_block_name)
                if not key_block:
                    continue
                if abs(key_block.value - value) < float_info.epsilon:
                    continue
                key_block.value = value

    is_binary: BoolProperty(  # type: ignore[valid-type]
        name="Is Binary",
        update=_update_preview,
    )
    override_blink: EnumProperty(  # type: ignore[valid-type]
        name="Override Blink",
        items=expression_override_type_enum.items(),
        update=_update_preview,
    )
    override_look_at: EnumProperty(  # type: ignore[valid-type]
        name="Override Look At",
        items=expression_override_type_enum.items(),
        update=_update_preview,
    )
    override_mouth: EnumProperty(  # type: ignore[valid-type]
        name="Override Mouth",
        items=expression_override_type_enum.items(),
        update=_update_preview,
    )

    # for UI
    show_expanded: BoolProperty()  # type: ignore[valid-type]
    show_expanded_morph_target_binds: BoolProperty(  # type: ignore[valid-type]
        name="Morph Target Binds"
    )
    show_expanded_material_color_binds: BoolProperty(  # type: ignore[valid-type]
        name="Material Color Binds"
    )
    show_expanded_texture_transform_binds: BoolProperty(  # type: ignore[valid-type]
        name="Texture Transform Binds"
    )

    def _get_preview(self) -> float:
        value = self.get("preview")
        if isinstance(value, (float, int)):
            return float(value)
        return 0.0

    def _set_preview(self, value_obj: object) -> None:
        context = bpy.context

        value = convert.float_or_none(value_obj)
        if value is None:
            return

        current_value = convert.float_or_none(self.get("preview"))
        if (
            current_value is not None
            and abs(current_value - value) < float_info.epsilon
        ):
            return

        self["preview"] = value

        self._update_preview(context)

    preview: FloatProperty(  # type: ignore[valid-type]
        name="Expression",
        min=0,
        max=1,
        subtype="FACTOR",
        get=_get_preview,
        set=_set_preview,
    )

    @classmethod
    def update_materials(cls, context: Context) -> None:
        for armature in context.blend_data.armatures:
            ext = get_armature_extension(armature).vrm1
            expressions = ext.expressions
            for expression in expressions.all_name_to_expression_dict().values():
                materials_to_update = expression.materials_to_update
                if not materials_to_update:
                    continue
                for material_property_group in materials_to_update:
                    material = material_property_group.material
                    if not material:
                        continue
                    node_tree = material.node_tree
                    if not node_tree:
                        continue

                    # The update() method exists in the documentation, but
                    # the call fails
                    # https://docs.blender.org/api/4.2/bpy.types.NodeTree.html#bpy.types.NodeTree.update
                    # node_tree.update()
                materials_to_update.clear()

    active_morph_target_bind_index: IntProperty(min=0)  # type: ignore[valid-type]
    active_material_color_bind_index: IntProperty(min=0)  # type: ignore[valid-type]
    active_texture_transform_bind_index: IntProperty(min=0)  # type: ignore[valid-type]

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def morph_target_binds(  # type: ignore[no-redef]
            self,
        ) -> CollectionPropertyProtocol[Vrm1MorphTargetBindPropertyGroup]: ...
        @property
        def material_color_binds(  # type: ignore[no-redef]
            self,
        ) -> CollectionPropertyProtocol[Vrm1MaterialColorBindPropertyGroup]: ...
        @property
        def texture_transform_binds(  # type: ignore[no-redef]
            self,
        ) -> CollectionPropertyProtocol[Vrm1TextureTransformBindPropertyGroup]: ...
        @property
        def materials_to_update(  # type: ignore[no-redef]
            self,
        ) -> CollectionPropertyProtocol[MaterialPropertyGroup]: ...

        is_binary: bool  # type: ignore[no-redef]
        override_blink: str  # type: ignore[no-redef]
        override_look_at: str  # type: ignore[no-redef]
        override_mouth: str  # type: ignore[no-redef]
        show_expanded: bool  # type: ignore[no-redef]
        show_expanded_morph_target_binds: bool  # type: ignore[no-redef]
        show_expanded_material_color_binds: bool  # type: ignore[no-redef]
        show_expanded_texture_transform_binds: bool  # type: ignore[no-redef]
        preview: float  # type: ignore[no-redef]
        active_morph_target_bind_index: int  # type: ignore[no-redef]
        active_material_color_bind_index: int  # type: ignore[no-redef]
        active_texture_transform_bind_index: int  # type: ignore[no-redef]


class Vrm1CustomExpressionPropertyGroup(Vrm1ExpressionPropertyGroup):
    def _get_custom_name(self) -> str:
        return str(self.get("custom_name", ""))

    def _set_custom_name(self, value: str) -> None:
        if not value or self.get("custom_name") == value:
            return

        armature_data = self.id_data
        if not isinstance(armature_data, Armature):
            _logger.error("No armature for %s", self)
            return

        expressions = get_armature_extension(armature_data).vrm1.expressions
        all_expression_names = expressions.all_name_to_expression_dict().keys()
        custom_name = value
        for index in range(sys.maxsize):
            if index > 0:
                custom_name = f"{value}.{index:03}"
            if custom_name not in all_expression_names:
                break

        self["custom_name"] = custom_name
        self.name = custom_name

    custom_name: StringProperty(  # type: ignore[valid-type]
        name="Name",
        get=_get_custom_name,
        set=_set_custom_name,
    )

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        custom_name: str  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.expressions.schema.json
class Vrm1ExpressionsPresetPropertyGroup(PropertyGroup):
    happy: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    angry: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    sad: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    relaxed: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    surprised: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    neutral: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    aa: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    ih: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    ou: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    ee: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    oh: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    blink: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    blink_left: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    blink_right: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    look_up: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    look_down: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    look_left: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]
    look_right: PointerProperty(type=Vrm1ExpressionPropertyGroup)  # type: ignore[valid-type]

    def expression_preset_and_expressions(
        self,
    ) -> tuple[tuple[ExpressionPreset, Vrm1ExpressionPropertyGroup], ...]:
        return (
            (
                ExpressionPresets.HAPPY,
                self.happy,
            ),
            (
                ExpressionPresets.ANGRY,
                self.angry,
            ),
            (
                ExpressionPresets.SAD,
                self.sad,
            ),
            (
                ExpressionPresets.RELAXED,
                self.relaxed,
            ),
            (
                ExpressionPresets.SURPRISED,
                self.surprised,
            ),
            (
                ExpressionPresets.NEUTRAL,
                self.neutral,
            ),
            (
                ExpressionPresets.AA,
                self.aa,
            ),
            (
                ExpressionPresets.IH,
                self.ih,
            ),
            (
                ExpressionPresets.OU,
                self.ou,
            ),
            (
                ExpressionPresets.EE,
                self.ee,
            ),
            (
                ExpressionPresets.OH,
                self.oh,
            ),
            (
                ExpressionPresets.BLINK,
                self.blink,
            ),
            (
                ExpressionPresets.BLINK_LEFT,
                self.blink_left,
            ),
            (
                ExpressionPresets.BLINK_RIGHT,
                self.blink_right,
            ),
            (
                ExpressionPresets.LOOK_UP,
                self.look_up,
            ),
            (
                ExpressionPresets.LOOK_DOWN,
                self.look_down,
            ),
            (
                ExpressionPresets.LOOK_LEFT,
                self.look_left,
            ),
            (
                ExpressionPresets.LOOK_RIGHT,
                self.look_right,
            ),
        )

    def name_to_expression_dict(self) -> Mapping[str, Vrm1ExpressionPropertyGroup]:
        return {
            preset.name: property_group
            for preset, property_group in self.expression_preset_and_expressions()
        }

    def is_mouth_expression(self, expression_name: str) -> bool:
        return next(
            (
                preset.mouth
                for preset, _ in self.expression_preset_and_expressions()
                if preset.name == expression_name
            ),
            False,
        )

    def is_blink_expression(self, expression_name: str) -> bool:
        return next(
            (
                preset.blink
                for preset, _ in self.expression_preset_and_expressions()
                if preset.name == expression_name
            ),
            False,
        )

    def get_icon(self, expression_name: str) -> Optional[str]:
        return next(
            (
                preset.icon
                for preset, _ in self.expression_preset_and_expressions()
                if preset.name == expression_name
            ),
            None,
        )

    def is_look_at_expression(self, expression_name: str) -> bool:
        return next(
            (
                preset.look_at
                for preset, _ in self.expression_preset_and_expressions()
                if preset.name == expression_name
            ),
            False,
        )

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def happy(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def angry(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def sad(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def relaxed(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def surprised(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def neutral(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def aa(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def ih(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def ou(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def ee(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def oh(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def blink(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def blink_left(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def blink_right(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def look_up(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def look_down(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def look_left(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def look_right(self) -> Vrm1ExpressionPropertyGroup:  # type: ignore[no-redef]
            ...


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.expressions.schema.json
class Vrm1ExpressionsPropertyGroup(PropertyGroup):
    preset: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1ExpressionsPresetPropertyGroup,
    )

    custom: CollectionProperty(  # type: ignore[valid-type]
        type=Vrm1CustomExpressionPropertyGroup,
    )

    def all_name_to_expression_dict(self) -> Mapping[str, Vrm1ExpressionPropertyGroup]:
        result: dict[str, Vrm1ExpressionPropertyGroup] = dict(
            self.preset.name_to_expression_dict()
        )
        for custom_expression in self.custom:
            result[custom_expression.custom_name] = custom_expression
        return result

    # An empty element is held for the number of expressions for UIList
    # display of expressions
    expression_ui_list_elements: CollectionProperty(  # type: ignore[valid-type]
        type=StringPropertyGroup
    )
    active_expression_ui_list_element_index: IntProperty(min=0)  # type: ignore[valid-type]

    initial_automatic_expression_assignment: BoolProperty(  # type: ignore[valid-type]
        default=True
    )

    def restore_expression_morph_target_bind_object_assignments(
        self, context: Context
    ) -> None:
        for expression in self.all_name_to_expression_dict().values():
            for morph_target_bind in expression.morph_target_binds:
                morph_target_bind.node.restore_object_assignment(context)

    def fill_missing_expression_names(self) -> None:
        """Set a name for the expression preset.

        It's not necessary for management, but I want to set it because it's
        displayed in the animation keyframes.
        """
        preset_name_to_expression_dict = self.preset.name_to_expression_dict()
        for preset_name, preset_expression in preset_name_to_expression_dict.items():
            if preset_expression.name != preset_name:
                preset_expression.name = preset_name

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def preset(  # type: ignore[no-redef]
            self,
        ) -> Vrm1ExpressionsPresetPropertyGroup: ...
        @property
        def custom(  # type: ignore[no-redef]
            self,
        ) -> CollectionPropertyProtocol[Vrm1CustomExpressionPropertyGroup]: ...
        @property
        def expression_ui_list_elements(  # type: ignore[no-redef]
            self,
        ) -> CollectionPropertyProtocol[StringPropertyGroup]: ...

        active_expression_ui_list_element_index: int  # type: ignore[no-redef]
        initial_automatic_expression_assignment: bool  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.meta.schema.json
class Vrm1MetaPropertyGroup(PropertyGroup):
    avatar_permission_enum, __avatar_permissions = property_group_enum(
        ("onlyAuthor", "Only Author", "", "NONE", 0),
        (
            "onlySeparatelyLicensedPerson",
            "Only Separately Licensed Person",
            "",
            "NONE",
            1,
        ),
        ("everyone", "Everyone", "", "NONE", 2),
    )

    commercial_usage_enum, __commercial_usage = property_group_enum(
        ("personalNonProfit", "Personal Non-Profit", "", "NONE", 0),
        ("personalProfit", "Personal Profit", "", "NONE", 1),
        ("corporation", "Corporation", "", "NONE", 2),
    )

    credit_notation_enum, __credit_notation = property_group_enum(
        ("required", "Required", "", "NONE", 0),
        ("unnecessary", "Unnecessary", "", "NONE", 1),
    )

    modification_enum, __modification = property_group_enum(
        ("prohibited", "Prohibited", "", "NONE", 0),
        ("allowModification", "Allow Modification", "", "NONE", 1),
        (
            "allowModificationRedistribution",
            "Allow Modification Redistribution",
            "",
            "NONE",
            2,
        ),
    )

    vrm_name: StringProperty(  # type: ignore[valid-type]
        name="Name"
    )
    version: StringProperty(  # type: ignore[valid-type]
        name="Version"
    )
    authors: CollectionProperty(  # type: ignore[valid-type]
        type=StringPropertyGroup
    )
    copyright_information: StringProperty(  # type: ignore[valid-type]
        name="Copyright Information"
    )
    contact_information: StringProperty(  # type: ignore[valid-type]
        name="Contact Information"
    )
    references: CollectionProperty(  # type: ignore[valid-type]
        type=StringPropertyGroup
    )
    third_party_licenses: StringProperty(  # type: ignore[valid-type]
        name="Third Party Licenses"
    )
    thumbnail_image: PointerProperty(  # type: ignore[valid-type]
        name="Thumbnail Image",
        type=Image,
    )
    # license_url: StringProperty(  # type: ignore[valid-type]
    #     name="License URL"
    # )
    avatar_permission: EnumProperty(  # type: ignore[valid-type]
        name="Avatar Permission",
        items=avatar_permission_enum.items(),
    )
    allow_excessively_violent_usage: BoolProperty(  # type: ignore[valid-type]
        name="Allow Excessively Violent Usage"
    )
    allow_excessively_sexual_usage: BoolProperty(  # type: ignore[valid-type]
        name="Allow Excessively Sexual Usage"
    )
    commercial_usage: EnumProperty(  # type: ignore[valid-type]
        name="Commercial Usage",
        items=commercial_usage_enum.items(),
    )
    allow_political_or_religious_usage: BoolProperty(  # type: ignore[valid-type]
        name="Allow Political or Religious Usage"
    )
    allow_antisocial_or_hate_usage: BoolProperty(  # type: ignore[valid-type]
        name="Allow Antisocial or Hate Usage"
    )
    credit_notation: EnumProperty(  # type: ignore[valid-type]
        name="Credit Notation",
        items=credit_notation_enum.items(),
    )
    allow_redistribution: BoolProperty(  # type: ignore[valid-type]
        name="Allow Redistribution"
    )
    modification: EnumProperty(  # type: ignore[valid-type]
        name="Modification",
        items=modification_enum.items(),
    )
    other_license_url: StringProperty(  # type: ignore[valid-type]
        name="Other License URL"
    )

    # for UI
    active_author_index: IntProperty(min=0)  # type: ignore[valid-type]
    active_reference_index: IntProperty(min=0)  # type: ignore[valid-type]

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        vrm_name: str  # type: ignore[no-redef]
        version: str  # type: ignore[no-redef]

        @property
        def authors(  # type: ignore[no-redef]
            self,
        ) -> CollectionPropertyProtocol[StringPropertyGroup]: ...

        copyright_information: str  # type: ignore[no-redef]
        contact_information: str  # type: ignore[no-redef]

        @property
        def references(  # type: ignore[no-redef]
            self,
        ) -> CollectionPropertyProtocol[StringPropertyGroup]: ...

        third_party_licenses: str  # type: ignore[no-redef]
        thumbnail_image: Optional[Image]  # type: ignore[no-redef]
        avatar_permission: str  # type: ignore[no-redef]
        allow_excessively_violent_usage: bool  # type: ignore[no-redef]
        allow_excessively_sexual_usage: bool  # type: ignore[no-redef]
        commercial_usage: str  # type: ignore[no-redef]
        allow_political_or_religious_usage: bool  # type: ignore[no-redef]
        allow_antisocial_or_hate_usage: bool  # type: ignore[no-redef]
        credit_notation: str  # type: ignore[no-redef]
        allow_redistribution: bool  # type: ignore[no-redef]
        modification: str  # type: ignore[no-redef]
        other_license_url: str  # type: ignore[no-redef]
        active_author_index: int  # type: ignore[no-redef]
        active_reference_index: int  # type: ignore[no-redef]


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/schema/VRMC_vrm.schema.json
class Vrm1PropertyGroup(PropertyGroup):
    meta: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1MetaPropertyGroup
    )
    humanoid: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1HumanoidPropertyGroup
    )
    first_person: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1FirstPersonPropertyGroup
    )
    look_at: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1LookAtPropertyGroup
    )
    expressions: PointerProperty(  # type: ignore[valid-type]
        type=Vrm1ExpressionsPropertyGroup
    )
    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        @property
        def meta(self) -> Vrm1MetaPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def humanoid(self) -> Vrm1HumanoidPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def first_person(  # type: ignore[no-redef]
            self,
        ) -> Vrm1FirstPersonPropertyGroup: ...
        @property
        def look_at(self) -> Vrm1LookAtPropertyGroup:  # type: ignore[no-redef]
            ...
        @property
        def expressions(self) -> Vrm1ExpressionsPropertyGroup:  # type: ignore[no-redef]
            ...


def clear_global_variables() -> None:
    Vrm1HumanBonesPropertyGroup.pointer_to_last_bone_names_str.clear()
    Vrm1ExpressionPropertyGroup.pending_preview_update_armature_data_names.clear()
