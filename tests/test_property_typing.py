# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
import ast
import tempfile
from pathlib import Path
from unittest import TestCase, main

from tools.property_typing import (
    _update_property_typing,
    generate_property_typing_code,
)

from io_scene_vrm.editor.spring_bone1.property_group import (
    SpringBone1ColliderShapePropertyGroup,
    SpringBone1ExtendedColliderShapePropertyGroup,
)


class TestPropertyTyping(TestCase):
    def test_updates_preserve_previously_generated_classes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory)
            _update_property_typing(
                SpringBone1ColliderShapePropertyGroup,
                "        sphere: int\n",
                output_path,
                more=False,
            )
            _update_property_typing(
                SpringBone1ExtendedColliderShapePropertyGroup,
                "        capsule: int\n",
                output_path,
                more=False,
            )
            code = (
                output_path / "io_scene_vrm/editor/spring_bone1/property_group.py"
            ).read_text(encoding="UTF-8")

        self.assertIn("        sphere: int\n", code)
        self.assertIn("        capsule: int\n", code)

    def test_readonly_properties_in_same_module(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory)
            self.assertEqual(generate_property_typing_code(output_path, more=False), 0)
            module = ast.parse(
                (
                    output_path / "io_scene_vrm/editor/spring_bone1/property_group.py"
                ).read_text(encoding="UTF-8")
            )

        for class_name, property_names in (
            ("SpringBone1ColliderShapePropertyGroup", ("sphere", "capsule")),
            (
                "SpringBone1ExtendedColliderShapePropertyGroup",
                ("sphere", "capsule", "plane"),
            ),
            (
                "SpringBone1SpringBonePropertyGroup",
                ("colliders", "collider_groups", "springs"),
            ),
        ):
            with self.subTest(class_name=class_name):
                class_node = next(
                    node
                    for node in module.body
                    if isinstance(node, ast.ClassDef) and node.name == class_name
                )
                readonly_properties = {
                    node.name
                    for node in ast.walk(class_node)
                    if isinstance(node, ast.FunctionDef)
                    and any(
                        isinstance(decorator, ast.Name) and decorator.id == "property"
                        for decorator in node.decorator_list
                    )
                }
                self.assertTrue(set(property_names).issubset(readonly_properties))


if __name__ == "__main__":
    main()
