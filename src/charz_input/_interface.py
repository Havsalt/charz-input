from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from linflex import Vec2


class Input[Action: Enum](Protocol):
    """Protocol for implementing input handlers.

    Implementations of [`Input`] are used as input handlers,
    which can then be **swapped at runtime**.

    Example
    -------
    To change the input handler at runtime, start by defining an action enum,
    along the initial assignment to an impementation:

    ```python
    from enum import Enum, auto
    from charz_input import Input

    class Action(Enum):
        MOVE_LEFT = auto()
        MOVE_RIGHT = auto()
        SWITCH_INPUT = auto()

    handler: Input[Action] = <CustomImplementationType>(...)
    ```

    Assigning a concrete implementation would look like:

    ```python
    # [...]
    from charz_input import Keyboard
    handler: Input[Action] = Keyboard({ Action.MOVE_LEFT: "A", ... })
    ```

    Then later in the main-loop on input change:

    ```python
    # [...]
    while is_running:
        if handler.is_action_just_pressed(Action.SWITCH_INPUT):
            if isinstance(handler, Keyboard):
                handler = Controller(...)
            else:
                handler = Keyboard(...)
    ```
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
