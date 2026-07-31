from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from linflex import Vec2


class Input[Action: Enum](Protocol):
    """Protocol for implementing input handlers.

    Implementations of [`Input`] are used as input handlers,
    which then can be **swapped at runtime**.

    Example:
        You have a game that takes input from the keyboard,
        until a controller is detected.
    """

    def capture_states(self) -> None: ...
    def is_action_pressed(self, action: Action) -> bool: ...
    def is_action_just_pressed(self, action: Action) -> bool: ...
    def get_vector(
        self,
        negative_x: Action,
        positive_x: Action,
        negative_y: Action,
        positive_y: Action,
    ) -> Vec2: ...
