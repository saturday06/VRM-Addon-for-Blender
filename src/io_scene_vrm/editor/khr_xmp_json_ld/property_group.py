# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
from typing import TYPE_CHECKING, Optional

from bpy.props import (
    CollectionProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
)
from bpy.types import (
    Image,
    PropertyGroup,
)

from ..property_group import StringPropertyGroup

if TYPE_CHECKING:
    from ..property_group import CollectionPropertyProtocol


class KhrXmpJsonLdKhrCharacterPacketPropertyGroup(PropertyGroup):
    dc_title: StringProperty(  # ty: ignore[invalid-type-form]
        name="Title"
    )
    dc_creator: CollectionProperty(  # ty: ignore[invalid-type-form]
        type=StringPropertyGroup
    )
    dc_license: CollectionProperty(  # ty: ignore[invalid-type-form]
        type=StringPropertyGroup
    )
    dc_created: StringProperty(  # ty: ignore[invalid-type-form]
        name="Created Date"
    )
    dc_rights: StringProperty(  # ty: ignore[invalid-type-form]
        name="Rights"
    )
    dc_publisher: StringProperty(  # ty: ignore[invalid-type-form]
        name="Publisher"
    )
    dc_description: StringProperty(  # ty: ignore[invalid-type-form]
        name="Description"
    )
    dc_subject: CollectionProperty(  # ty: ignore[invalid-type-form]
        type=StringPropertyGroup
    )
    dc_source: StringProperty(  # ty: ignore[invalid-type-form]
        name="Source"
    )
    khr_version: StringProperty(  # ty: ignore[invalid-type-form]
        name="Version"
    )
    khr_thumbnail_image: PointerProperty(  # ty: ignore[invalid-type-form]
        type=Image
    )

    # for UI
    active_dc_creator_index: IntProperty(min=0)  # ty: ignore[invalid-type-form]
    active_dc_license_index: IntProperty(min=0)  # ty: ignore[invalid-type-form]
    active_dc_subject_index: IntProperty(min=0)  # ty: ignore[invalid-type-form]

    if TYPE_CHECKING:
        # This code is auto generated.
        # To regenerate, run the `uv run tools/property_typing.py` command.
        dc_title: str

        @property
        def dc_creator(self) -> CollectionPropertyProtocol[StringPropertyGroup]: ...
        @property
        def dc_license(self) -> CollectionPropertyProtocol[StringPropertyGroup]: ...

        dc_created: str
        dc_rights: str
        dc_publisher: str
        dc_description: str

        @property
        def dc_subject(self) -> CollectionPropertyProtocol[StringPropertyGroup]: ...

        dc_source: str
        khr_version: str
        khr_thumbnail_image: Optional[Image]
        active_dc_creator_index: int
        active_dc_license_index: int
        active_dc_subject_index: int
