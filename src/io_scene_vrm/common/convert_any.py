# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
"""A module provides a function to convert a variable of type Any to a concrete type.

Inevitably, variables of type Any may occur, and such variables cannot be handled
in type checkers in strict mode. Any is allowed only in the module here.
"""

import sys
from collections.abc import Iterator, Mapping
from typing import (
    Any,  # Any is allowed only in the module here.
    Optional,
)


def to_object(
    any_object: Any,  # noqa: ANN401  # Any is allowed only in the module here.
) -> object:
    # Interpret Unknown as object
    # https://github.com/microsoft/pyright/issues/3650
    if not isinstance(any_object, object):
        if sys.version_info >= (3, 11):
            from typing import assert_never

            assert_never(any_object)
        raise TypeError
    return any_object


def iter_to_object_iterator(
    any_iterable: Any,  # noqa: ANN401  # Any is allowed only in the module here.
) -> Optional[Iterator[object]]:
    try:
        any_iterator = iter(any_iterable)
    except TypeError:
        return None
    return iterator_to_object_iterator(any_iterator)


def iterator_to_object_iterator(
    any_iterator: Any,  # noqa: ANN401  # Any is allowed only in the module here.
) -> Optional[Iterator[object]]:
    any_iterator_without_partial_type_narrowing = any_iterator
    if not isinstance(any_iterator, Iterator):
        return None
    return map(to_object, any_iterator_without_partial_type_narrowing)


def mapping_to_object_mapping(
    any_mapping: Any,  # noqa: ANN401  # Any is allowed only in the module here.
) -> Optional[Mapping[object, object]]:
    any_mapping_without_partial_type_narrowing = any_mapping
    if not isinstance(any_mapping, Mapping):
        return None
    return {
        to_object(k): to_object(v)
        for k, v in any_mapping_without_partial_type_narrowing.items()
    }
