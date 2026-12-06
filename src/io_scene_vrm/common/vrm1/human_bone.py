# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
# SPDX-FileCopyrightText: 2018 iCyP

import re
from collections.abc import Mapping
from dataclasses import dataclass
from enum import Enum
from functools import cached_property
from typing import ClassVar, Final, Optional

from ..vrm0.human_bone import HumanBoneName as Vrm0HumanBoneName
from ..vrm0.human_bone import HumanBoneSpecification as Vrm0HumanBoneSpecification
from ..vrm0.human_bone import HumanBoneSpecifications as Vrm0HumanBoneSpecifications


# https://github.com/vrm-c/vrm-specification/blob/6a996eb151770149ea4534b1edb70d913bb4014e/specification/VRMC_vrm-1.0-beta/humanoid.md#list-of-humanoid-bones
class HumanBoneName(Enum):
    # Torso
    HIPS = "hips"
    SPINE = "spine"
    CHEST = "chest"
    UPPER_CHEST = "upperChest"
    NECK = "neck"

    # Head
    HEAD = "head"
    LEFT_EYE = "leftEye"
    RIGHT_EYE = "rightEye"
    JAW = "jaw"

    # Leg
    LEFT_UPPER_LEG = "leftUpperLeg"
    LEFT_LOWER_LEG = "leftLowerLeg"
    LEFT_FOOT = "leftFoot"
    LEFT_TOES = "leftToes"
    RIGHT_UPPER_LEG = "rightUpperLeg"
    RIGHT_LOWER_LEG = "rightLowerLeg"
    RIGHT_FOOT = "rightFoot"
    RIGHT_TOES = "rightToes"

    # Arm
    LEFT_SHOULDER = "leftShoulder"
    LEFT_UPPER_ARM = "leftUpperArm"
    LEFT_LOWER_ARM = "leftLowerArm"
    LEFT_HAND = "leftHand"
    RIGHT_SHOULDER = "rightShoulder"
    RIGHT_UPPER_ARM = "rightUpperArm"
    RIGHT_LOWER_ARM = "rightLowerArm"
    RIGHT_HAND = "rightHand"

    # Finger
    LEFT_THUMB_METACARPAL = "leftThumbMetacarpal"
    LEFT_THUMB_PROXIMAL = "leftThumbProximal"
    LEFT_THUMB_DISTAL = "leftThumbDistal"
    LEFT_INDEX_PROXIMAL = "leftIndexProximal"
    LEFT_INDEX_INTERMEDIATE = "leftIndexIntermediate"
    LEFT_INDEX_DISTAL = "leftIndexDistal"
    LEFT_MIDDLE_PROXIMAL = "leftMiddleProximal"
    LEFT_MIDDLE_INTERMEDIATE = "leftMiddleIntermediate"
    LEFT_MIDDLE_DISTAL = "leftMiddleDistal"
    LEFT_RING_PROXIMAL = "leftRingProximal"
    LEFT_RING_INTERMEDIATE = "leftRingIntermediate"
    LEFT_RING_DISTAL = "leftRingDistal"
    LEFT_LITTLE_PROXIMAL = "leftLittleProximal"
    LEFT_LITTLE_INTERMEDIATE = "leftLittleIntermediate"
    LEFT_LITTLE_DISTAL = "leftLittleDistal"
    RIGHT_THUMB_METACARPAL = "rightThumbMetacarpal"
    RIGHT_THUMB_PROXIMAL = "rightThumbProximal"
    RIGHT_THUMB_DISTAL = "rightThumbDistal"
    RIGHT_INDEX_PROXIMAL = "rightIndexProximal"
    RIGHT_INDEX_INTERMEDIATE = "rightIndexIntermediate"
    RIGHT_INDEX_DISTAL = "rightIndexDistal"
    RIGHT_MIDDLE_PROXIMAL = "rightMiddleProximal"
    RIGHT_MIDDLE_INTERMEDIATE = "rightMiddleIntermediate"
    RIGHT_MIDDLE_DISTAL = "rightMiddleDistal"
    RIGHT_RING_PROXIMAL = "rightRingProximal"
    RIGHT_RING_INTERMEDIATE = "rightRingIntermediate"
    RIGHT_RING_DISTAL = "rightRingDistal"
    RIGHT_LITTLE_PROXIMAL = "rightLittleProximal"
    RIGHT_LITTLE_INTERMEDIATE = "rightLittleIntermediate"
    RIGHT_LITTLE_DISTAL = "rightLittleDistal"

    @staticmethod
    def from_str(human_bone_name_str: str) -> Optional["HumanBoneName"]:
        try:
            return HumanBoneName(human_bone_name_str)
        except ValueError:
            return None


# https://github.com/vrm-c/vrm-specification/blob/6fb6baaf9b9095a84fb82c8384db36e1afeb3558/specification/VRMC_vrm-1.0-beta/humanoid.md#humanoid-bone-parent-child-relationship
HumanBoneStructure = Mapping[HumanBoneName, "HumanBoneStructure"]
HUMAN_BONE_STRUCTURE: Final[Mapping[HumanBoneName, HumanBoneStructure]] = dict[
    HumanBoneName, HumanBoneStructure
](
    {
        HumanBoneName.HIPS: {
            HumanBoneName.SPINE: {
                HumanBoneName.CHEST: {
                    HumanBoneName.UPPER_CHEST: {
                        HumanBoneName.NECK: {
                            HumanBoneName.HEAD: {
                                HumanBoneName.LEFT_EYE: {},
                                HumanBoneName.RIGHT_EYE: {},
                                HumanBoneName.JAW: {},
                            }
                        },
                        HumanBoneName.LEFT_SHOULDER: {
                            HumanBoneName.LEFT_UPPER_ARM: {
                                HumanBoneName.LEFT_LOWER_ARM: {
                                    HumanBoneName.LEFT_HAND: {
                                        HumanBoneName.LEFT_THUMB_METACARPAL: {
                                            HumanBoneName.LEFT_THUMB_PROXIMAL: {
                                                HumanBoneName.LEFT_THUMB_DISTAL: {}
                                            }
                                        },
                                        HumanBoneName.LEFT_INDEX_PROXIMAL: {
                                            HumanBoneName.LEFT_INDEX_INTERMEDIATE: {
                                                HumanBoneName.LEFT_INDEX_DISTAL: {}
                                            }
                                        },
                                        HumanBoneName.LEFT_MIDDLE_PROXIMAL: {
                                            HumanBoneName.LEFT_MIDDLE_INTERMEDIATE: {
                                                HumanBoneName.LEFT_MIDDLE_DISTAL: {}
                                            }
                                        },
                                        HumanBoneName.LEFT_RING_PROXIMAL: {
                                            HumanBoneName.LEFT_RING_INTERMEDIATE: {
                                                HumanBoneName.LEFT_RING_DISTAL: {}
                                            }
                                        },
                                        HumanBoneName.LEFT_LITTLE_PROXIMAL: {
                                            HumanBoneName.LEFT_LITTLE_INTERMEDIATE: {
                                                HumanBoneName.LEFT_LITTLE_DISTAL: {}
                                            }
                                        },
                                    }
                                }
                            }
                        },
                        HumanBoneName.RIGHT_SHOULDER: {
                            HumanBoneName.RIGHT_UPPER_ARM: {
                                HumanBoneName.RIGHT_LOWER_ARM: {
                                    HumanBoneName.RIGHT_HAND: {
                                        HumanBoneName.RIGHT_THUMB_METACARPAL: {
                                            HumanBoneName.RIGHT_THUMB_PROXIMAL: {
                                                HumanBoneName.RIGHT_THUMB_DISTAL: {}
                                            }
                                        },
                                        HumanBoneName.RIGHT_INDEX_PROXIMAL: {
                                            HumanBoneName.RIGHT_INDEX_INTERMEDIATE: {
                                                HumanBoneName.RIGHT_INDEX_DISTAL: {}
                                            }
                                        },
                                        HumanBoneName.RIGHT_MIDDLE_PROXIMAL: {
                                            HumanBoneName.RIGHT_MIDDLE_INTERMEDIATE: {
                                                HumanBoneName.RIGHT_MIDDLE_DISTAL: {}
                                            }
                                        },
                                        HumanBoneName.RIGHT_RING_PROXIMAL: {
                                            HumanBoneName.RIGHT_RING_INTERMEDIATE: {
                                                HumanBoneName.RIGHT_RING_DISTAL: {}
                                            }
                                        },
                                        HumanBoneName.RIGHT_LITTLE_PROXIMAL: {
                                            HumanBoneName.RIGHT_LITTLE_INTERMEDIATE: {
                                                HumanBoneName.RIGHT_LITTLE_DISTAL: {}
                                            }
                                        },
                                    }
                                }
                            }
                        },
                    }
                }
            },
            HumanBoneName.LEFT_UPPER_LEG: {
                HumanBoneName.LEFT_LOWER_LEG: {
                    HumanBoneName.LEFT_FOOT: {HumanBoneName.LEFT_TOES: {}}
                }
            },
            HumanBoneName.RIGHT_UPPER_LEG: {
                HumanBoneName.RIGHT_LOWER_LEG: {
                    HumanBoneName.RIGHT_FOOT: {HumanBoneName.RIGHT_TOES: {}}
                }
            },
        }
    }
)


@dataclass(frozen=True)
class HumanBoneSpecification:
    name: HumanBoneName
    icon: str
    title: str
    label: str
    label_no_left_right: str
    requirement: bool
    parent_requirement: bool
    parent_name: Optional[HumanBoneName]
    children_names: tuple[HumanBoneName, ...]
    vrm0_name: Vrm0HumanBoneName

    @cached_property
    def parent(self) -> Optional["HumanBoneSpecification"]:
        if self.parent_name is None:
            return None
        return HumanBoneSpecifications.get(self.parent_name)

    @cached_property
    def children(self) -> tuple["HumanBoneSpecification", ...]:
        return tuple(map(HumanBoneSpecifications.get, self.children_names))

    @cached_property
    def required_children(self) -> tuple["HumanBoneSpecification", ...]:
        required_children = list["HumanBoneSpecification"]()
        for child in self.children:
            if child.requirement:
                required_children.append(child)
            else:
                required_children.extend(child.required_children)
        return tuple(required_children)

    @cached_property
    def descendants(self) -> tuple["HumanBoneSpecification", ...]:
        result: list[HumanBoneSpecification] = []
        searching_children = list(self.children)
        while searching_children:
            child = searching_children.pop()
            result.append(child)
            searching_children.extend(child.children)
        return tuple(result)

    @cached_property
    def recursive_requirement_len(self) -> int:
        return int(self.requirement) + sum(
            int(descendant.requirement) for descendant in self.descendants
        )

    @staticmethod
    def create(
        human_bone_name: HumanBoneName,
        vrm0_human_bone_specification: Vrm0HumanBoneSpecification,
        *,
        requirement: bool,
        parent_requirement: bool,
        icon: str,
    ) -> "HumanBoneSpecification":
        # https://stackoverflow.com/a/1176023
        words = re.sub(r"(?<!^)(?=[A-Z])", "#", human_bone_name.value).split("#")
        title = " ".join(word.capitalize() for word in words)
        label = title + ":"
        label_no_left_right = re.sub(r"Right ", "", re.sub(r"^Left ", "", label))

        return HumanBoneSpecification(
            name=human_bone_name,
            icon=icon,
            title=title,
            label=label,
            label_no_left_right=label_no_left_right,
            requirement=requirement,
            parent_requirement=parent_requirement,
            parent_name=HumanBoneSpecification._find_parent_human_bone_name(
                human_bone_name, None, HUMAN_BONE_STRUCTURE
            ),
            children_names=HumanBoneSpecification._find_children_human_bone_names(
                human_bone_name, HUMAN_BONE_STRUCTURE
            ),
            vrm0_name=vrm0_human_bone_specification.name,
        )

    @staticmethod
    def _find_parent_human_bone_name(
        child_human_bone_name: HumanBoneName,
        parent_human_bone_name: Optional[HumanBoneName],
        human_bone_structure: HumanBoneStructure,
    ) -> Optional[HumanBoneName]:
        for (
            next_human_bone_name,
            next_human_bone_structure,
        ) in human_bone_structure.items():
            if child_human_bone_name == next_human_bone_name:
                return parent_human_bone_name

            name = HumanBoneSpecification._find_parent_human_bone_name(
                child_human_bone_name, next_human_bone_name, next_human_bone_structure
            )
            if name:
                return name

        return None

    @staticmethod
    def _find_children_human_bone_names(
        human_bone_name: HumanBoneName,
        human_bone_structure: HumanBoneStructure,
    ) -> tuple[HumanBoneName, ...]:
        for (
            next_human_bone_name,
            next_human_bone_structure,
        ) in human_bone_structure.items():
            if human_bone_name == next_human_bone_name:
                return tuple(next_human_bone_structure.keys())

            children = HumanBoneSpecification._find_children_human_bone_names(
                human_bone_name, next_human_bone_structure
            )
            if children:
                return children

        return ()

    def is_ancestor_of(
        self, human_bone_specification: "HumanBoneSpecification"
    ) -> bool:
        parent = human_bone_specification.parent
        while parent:
            if parent == self:
                return True
            parent = parent.parent
        return False


def _create_and_append_human_bone_specification(
    human_bone_specifications: list[HumanBoneSpecification],
    human_bone_name: HumanBoneName,
    vrm0_human_bone_specification: Vrm0HumanBoneSpecification,
    *,
    requirement: bool,
    parent_requirement: bool,
    icon: str,
) -> HumanBoneSpecification:
    human_bone_specification = HumanBoneSpecification.create(
        human_bone_name,
        vrm0_human_bone_specification,
        requirement=requirement,
        parent_requirement=parent_requirement,
        icon=icon,
    )
    human_bone_specifications.append(human_bone_specification)
    return human_bone_specification


class HumanBoneSpecifications:
    all_human_bones: ClassVar[list[HumanBoneSpecification]] = []

    # https://github.com/vrm-c/vrm-specification/blob/6a996eb151770149ea4534b1edb70d913bb4014e/specification/VRMC_vrm-1.0-beta/humanoid.md#list-of-humanoid-bones
    # Torso
    HIPS = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.HIPS,
        Vrm0HumanBoneSpecifications.HIPS,
        requirement=True,
        parent_requirement=False,
        icon="USER",
    )
    SPINE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.SPINE,
        Vrm0HumanBoneSpecifications.SPINE,
        requirement=True,
        parent_requirement=False,
        icon="USER",
    )
    CHEST = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.CHEST,
        Vrm0HumanBoneSpecifications.CHEST,
        requirement=False,
        parent_requirement=False,
        icon="USER",
    )
    UPPER_CHEST = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.UPPER_CHEST,
        Vrm0HumanBoneSpecifications.UPPER_CHEST,
        requirement=False,
        parent_requirement=True,
        icon="USER",
    )
    NECK = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.NECK,
        Vrm0HumanBoneSpecifications.NECK,
        requirement=False,
        parent_requirement=False,
        icon="USER",
    )

    # Head
    HEAD = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.HEAD,
        Vrm0HumanBoneSpecifications.HEAD,
        requirement=True,
        parent_requirement=False,
        icon="USER",
    )
    LEFT_EYE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_EYE,
        Vrm0HumanBoneSpecifications.LEFT_EYE,
        requirement=False,
        parent_requirement=False,
        icon="HIDE_OFF",
    )
    RIGHT_EYE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_EYE,
        Vrm0HumanBoneSpecifications.RIGHT_EYE,
        requirement=False,
        parent_requirement=False,
        icon="HIDE_OFF",
    )
    JAW = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.JAW,
        Vrm0HumanBoneSpecifications.JAW,
        requirement=False,
        parent_requirement=False,
        icon="USER",
    )

    # Leg
    LEFT_UPPER_LEG = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_UPPER_LEG,
        Vrm0HumanBoneSpecifications.LEFT_UPPER_LEG,
        requirement=True,
        parent_requirement=False,
        icon="MOD_DYNAMICPAINT",
    )
    LEFT_LOWER_LEG = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_LOWER_LEG,
        Vrm0HumanBoneSpecifications.LEFT_LOWER_LEG,
        requirement=True,
        parent_requirement=False,
        icon="MOD_DYNAMICPAINT",
    )
    LEFT_FOOT = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_FOOT,
        Vrm0HumanBoneSpecifications.LEFT_FOOT,
        requirement=True,
        parent_requirement=False,
        icon="MOD_DYNAMICPAINT",
    )
    LEFT_TOES = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_TOES,
        Vrm0HumanBoneSpecifications.LEFT_TOES,
        requirement=False,
        parent_requirement=False,
        icon="MOD_DYNAMICPAINT",
    )
    RIGHT_UPPER_LEG = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_UPPER_LEG,
        Vrm0HumanBoneSpecifications.RIGHT_UPPER_LEG,
        requirement=True,
        parent_requirement=False,
        icon="MOD_DYNAMICPAINT",
    )
    RIGHT_LOWER_LEG = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_LOWER_LEG,
        Vrm0HumanBoneSpecifications.RIGHT_LOWER_LEG,
        requirement=True,
        parent_requirement=False,
        icon="MOD_DYNAMICPAINT",
    )
    RIGHT_FOOT = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_FOOT,
        Vrm0HumanBoneSpecifications.RIGHT_FOOT,
        requirement=True,
        parent_requirement=False,
        icon="MOD_DYNAMICPAINT",
    )
    RIGHT_TOES = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_TOES,
        Vrm0HumanBoneSpecifications.RIGHT_TOES,
        requirement=False,
        parent_requirement=False,
        icon="MOD_DYNAMICPAINT",
    )

    # Arm
    LEFT_SHOULDER = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_SHOULDER,
        Vrm0HumanBoneSpecifications.LEFT_SHOULDER,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    LEFT_UPPER_ARM = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_UPPER_ARM,
        Vrm0HumanBoneSpecifications.LEFT_UPPER_ARM,
        requirement=True,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    LEFT_LOWER_ARM = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_LOWER_ARM,
        Vrm0HumanBoneSpecifications.LEFT_LOWER_ARM,
        requirement=True,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    LEFT_HAND = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_HAND,
        Vrm0HumanBoneSpecifications.LEFT_HAND,
        requirement=True,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    RIGHT_SHOULDER = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_SHOULDER,
        Vrm0HumanBoneSpecifications.RIGHT_SHOULDER,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    RIGHT_UPPER_ARM = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_UPPER_ARM,
        Vrm0HumanBoneSpecifications.RIGHT_UPPER_ARM,
        requirement=True,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    RIGHT_LOWER_ARM = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_LOWER_ARM,
        Vrm0HumanBoneSpecifications.RIGHT_LOWER_ARM,
        requirement=True,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    RIGHT_HAND = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_HAND,
        Vrm0HumanBoneSpecifications.RIGHT_HAND,
        requirement=True,
        parent_requirement=False,
        icon="VIEW_PAN",
    )

    # Finger
    LEFT_THUMB_METACARPAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_THUMB_METACARPAL,
        Vrm0HumanBoneSpecifications.LEFT_THUMB_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    LEFT_THUMB_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_THUMB_PROXIMAL,
        Vrm0HumanBoneSpecifications.LEFT_THUMB_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    LEFT_THUMB_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_THUMB_DISTAL,
        Vrm0HumanBoneSpecifications.LEFT_THUMB_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    LEFT_INDEX_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_INDEX_PROXIMAL,
        Vrm0HumanBoneSpecifications.LEFT_INDEX_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    LEFT_INDEX_INTERMEDIATE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_INDEX_INTERMEDIATE,
        Vrm0HumanBoneSpecifications.LEFT_INDEX_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    LEFT_INDEX_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_INDEX_DISTAL,
        Vrm0HumanBoneSpecifications.LEFT_INDEX_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    LEFT_MIDDLE_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_MIDDLE_PROXIMAL,
        Vrm0HumanBoneSpecifications.LEFT_MIDDLE_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    LEFT_MIDDLE_INTERMEDIATE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_MIDDLE_INTERMEDIATE,
        Vrm0HumanBoneSpecifications.LEFT_MIDDLE_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    LEFT_MIDDLE_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_MIDDLE_DISTAL,
        Vrm0HumanBoneSpecifications.LEFT_MIDDLE_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    LEFT_RING_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_RING_PROXIMAL,
        Vrm0HumanBoneSpecifications.LEFT_RING_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    LEFT_RING_INTERMEDIATE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_RING_INTERMEDIATE,
        Vrm0HumanBoneSpecifications.LEFT_RING_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    LEFT_RING_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_RING_DISTAL,
        Vrm0HumanBoneSpecifications.LEFT_RING_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    LEFT_LITTLE_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_LITTLE_PROXIMAL,
        Vrm0HumanBoneSpecifications.LEFT_LITTLE_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    LEFT_LITTLE_INTERMEDIATE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_LITTLE_INTERMEDIATE,
        Vrm0HumanBoneSpecifications.LEFT_LITTLE_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    LEFT_LITTLE_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.LEFT_LITTLE_DISTAL,
        Vrm0HumanBoneSpecifications.LEFT_LITTLE_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_THUMB_METACARPAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_THUMB_METACARPAL,
        Vrm0HumanBoneSpecifications.RIGHT_THUMB_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    RIGHT_THUMB_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_THUMB_PROXIMAL,
        Vrm0HumanBoneSpecifications.RIGHT_THUMB_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_THUMB_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_THUMB_DISTAL,
        Vrm0HumanBoneSpecifications.RIGHT_THUMB_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_INDEX_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_INDEX_PROXIMAL,
        Vrm0HumanBoneSpecifications.RIGHT_INDEX_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    RIGHT_INDEX_INTERMEDIATE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_INDEX_INTERMEDIATE,
        Vrm0HumanBoneSpecifications.RIGHT_INDEX_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_INDEX_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_INDEX_DISTAL,
        Vrm0HumanBoneSpecifications.RIGHT_INDEX_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_MIDDLE_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_MIDDLE_PROXIMAL,
        Vrm0HumanBoneSpecifications.RIGHT_MIDDLE_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    RIGHT_MIDDLE_INTERMEDIATE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_MIDDLE_INTERMEDIATE,
        Vrm0HumanBoneSpecifications.RIGHT_MIDDLE_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_MIDDLE_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_MIDDLE_DISTAL,
        Vrm0HumanBoneSpecifications.RIGHT_MIDDLE_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_RING_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_RING_PROXIMAL,
        Vrm0HumanBoneSpecifications.RIGHT_RING_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    RIGHT_RING_INTERMEDIATE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_RING_INTERMEDIATE,
        Vrm0HumanBoneSpecifications.RIGHT_RING_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_RING_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_RING_DISTAL,
        Vrm0HumanBoneSpecifications.RIGHT_RING_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_LITTLE_PROXIMAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_LITTLE_PROXIMAL,
        Vrm0HumanBoneSpecifications.RIGHT_LITTLE_PROXIMAL,
        requirement=False,
        parent_requirement=False,
        icon="VIEW_PAN",
    )
    RIGHT_LITTLE_INTERMEDIATE = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_LITTLE_INTERMEDIATE,
        Vrm0HumanBoneSpecifications.RIGHT_LITTLE_INTERMEDIATE,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )
    RIGHT_LITTLE_DISTAL = _create_and_append_human_bone_specification(
        all_human_bones,
        HumanBoneName.RIGHT_LITTLE_DISTAL,
        Vrm0HumanBoneSpecifications.RIGHT_LITTLE_DISTAL,
        requirement=False,
        parent_requirement=True,
        icon="VIEW_PAN",
    )

    human_bone_name_to_human_bone: Mapping[HumanBoneName, HumanBoneSpecification] = {
        human_bone.name: human_bone for human_bone in all_human_bones
    }

    all_names: tuple[str, ...] = tuple(b.name.value for b in all_human_bones)

    @staticmethod
    def get(name: HumanBoneName) -> HumanBoneSpecification:
        return HumanBoneSpecifications.human_bone_name_to_human_bone[name]

    @staticmethod
    def from_name_str(name_str: str) -> Optional[HumanBoneSpecification]:
        human_bone_name = HumanBoneName.from_str(name_str)
        if human_bone_name is None:
            return None
        return HumanBoneSpecifications.get(human_bone_name)

    @staticmethod
    def from_vrm0_name_str(
        vrm0_name_str: str,
    ) -> Optional[HumanBoneSpecification]:
        vrm0_name = Vrm0HumanBoneName.from_str(vrm0_name_str)
        if vrm0_name is None:
            return None
        for human_bone in HumanBoneSpecifications.all_human_bones:
            if human_bone.vrm0_name == vrm0_name:
                return human_bone
        return None
