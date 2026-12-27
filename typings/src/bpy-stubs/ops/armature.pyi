# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
def select_all(
    execution_context: str = "EXEC_DEFAULT",
    /,
    *,
    action: str = "TOGGLE",
) -> set[str]: ...
def duplicate(
    execution_context: str = "EXEC_DEFAULT",
    /,
    *,
    do_flip_names: bool = False,
) -> set[str]: ...
