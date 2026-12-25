# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
import tempfile
from pathlib import Path
from unittest import TestCase, main

import bpy
from bpy.types import ShaderNodeBsdfPrincipled, ShaderNodeTexImage

from io_scene_vrm.external import io_scene_gltf2_support


class TestIoSceneGltf2Support(TestCase):
    def test_gather_textured_principled_bsdf(self) -> None:
        data = bpy.context.blend_data
        image = data.images.new("Base Color", width=2, height=2)
        self.addCleanup(data.images.remove, image)
        material = data.materials.new("Textured Principled BSDF")
        self.addCleanup(data.materials.remove, material)
        if bpy.app.version < (5, 0):
            material.use_nodes = True
        tree = material.node_tree
        if tree is None:
            self.fail("Missing material node tree")
        bsdf = next(
            node for node in tree.nodes if isinstance(node, ShaderNodeBsdfPrincipled)
        )
        texture = tree.nodes.new("ShaderNodeTexImage")
        if not isinstance(texture, ShaderNodeTexImage):
            self.fail("Failed to create an image texture node")
        texture.image = image
        tree.links.new(bsdf.inputs["Base Color"], texture.outputs["Color"])

        gathered = io_scene_gltf2_support.gather_gltf2_io_material(
            material, io_scene_gltf2_support.create_export_settings()
        )
        if gathered is None or gathered.pbr_metallic_roughness is None:
            self.fail("Missing glTF PBR material")
        self.assertIsNotNone(gathered.pbr_metallic_roughness.base_color_texture)

    def test_image_to_image_bytes(self) -> None:
        context = bpy.context

        tga_path = Path(__file__).parent.parent / "resources" / "blend" / "tga_test.tga"
        image = context.blend_data.images.load(str(tga_path), check_existing=True)
        image_bytes, _ = io_scene_gltf2_support.image_to_image_bytes(
            image, io_scene_gltf2_support.create_export_settings()
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir) / "image.png"
            temp_path.write_bytes(image_bytes)
            converted_image = context.blend_data.images.load(
                str(temp_path), check_existing=False
            )
            converted_image.update()

        self.assertEqual(image.size[:], converted_image.size[:])


if __name__ == "__main__":
    main()
