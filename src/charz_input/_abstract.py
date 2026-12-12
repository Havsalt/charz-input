from abc import ABCMeta, abstractmethod
from enum import Enum

from linflex import Vec2


class AbstractInput[Action: Enum](metaclass=ABCMeta):
    """Abstract base class for [`Input`] implementations.

    Inheriting from [`AbstractInput`] was chosen over `Protocol`,
    to provide better inferred type relation in subclasses:

    ```python
    handler: Input = Controller[MyAction]()
    reveal_type(handler)  # Revealed type: `Input[MyAction]`
    ```

    `Protocol` would have yielded `Input[Unknown]`.

    An **advantage** to using an **abstract base class**,
    is partial default behaviour, like [`get_vector`].
    """

    @abstractmethod
    def capture_states(self) -> None:
        """Capture press state of all `Action` variants.

        Used for monitoring changes over time.

        !!! tip "Technical"

            Should be called at the start of the frame,
            **before** actions are checked for.
        """

    @abstractmethod
    def is_action_pressed(self, action: Action) -> bool: ...

    @abstractmethod
    def is_action_just_pressed(self, action: Action) -> bool: ...

    def get_vector(
        self,
        negative_x: Action,
        positive_x: Action,
        negative_y: Action,
        positive_y: Action,
    ) -> Vec2:
        return Vec2(
            self.is_action_pressed(positive_x) - self.is_action_pressed(negative_x),
            self.is_action_pressed(positive_y) - self.is_action_pressed(negative_y),
        )
