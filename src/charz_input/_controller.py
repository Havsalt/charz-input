from __future__ import annotations

from collections.abc import Mapping
from enum import Enum, auto
from typing import assert_never, get_args

import pygame

from ._abstract import AbstractInput

type Positive[N: (int, float, complex)] = N
"""Example: `x: Positive[int] = 42`."""

type Percent = int
"""Example: `x: Percent = 10`, meaning _10%_. When computing: `result = x / 100`."""


class Controller[Action: Enum](AbstractInput[Action]):
    """[`Controller`] implementation for [`Input`] handler.

    Example
    -------
    [1] Define an enum with all possible actions:

    ```python
    from enum import Enum, auto

    class Action(Enum):
        MOVE_LEFT = auto()
        MOVE_RIGHT = auto()
    ```

    [2] Assign a handler:

    ```python
    from charz_input import Controller

    handler = Controller({
        Action.MOVE_LEFT: "A",
        Action.MOVE_RIGHT: "D",
    })
    ```

    [3] In the main-loop, check if an action is pressed:

    ```python
    while True:
        velocity = 0
        if handler.is_action_pressed(Action.MOVE_LEFT):
            velocity -= 1
        if handler.is_action_pressed(Action.MOVE_RIGHT):
            velocity += 1
        print(f"Moving with {velocity = }")
    ```
    """

    type DeviceID = int
    type Button = int
    type Axis = int
    type ActionBinds[A: Enum] = Mapping[A, Controller.Button | Controller.Trigger]

    #: Can be defined in subclass definition.
    default_action_binds: ActionBinds[Action]

    class Trigger:
        class Limit(Enum):
            POSITIVE = auto()
            NEGATIVE = auto()

        def __init__(
            self,
            axis: Controller.Axis,
            limit: Controller.Trigger.Limit | None = None,
            deadzone: Positive[Percent] = 10,
        ) -> None:
            if deadzone <= 0:
                raise ValueError(f"Argument 'deadzone' <= 0, got {deadzone}")

            if not pygame.display.get_init():
                pygame.display.init()
            if not pygame.joystick.get_init():
                pygame.joystick.init()

            self.axis = axis
            self.limit = limit
            self.deadzone = deadzone

    def __init__(
        self,
        action_binds: Controller.ActionBinds[Action] | None = None,
        device_id: Controller.DeviceID | None = None,
        *,
        disable_runtime_checks: bool = False,
    ) -> None:
        if device_id is not None:
            self._joystick = pygame.joystick.Joystick(device_id)
        else:  # Attempt to connect to the next available controller
            # NOTE: This branch *might* be redundant,
            #       and param `device_id` should be required
            for attempt_id in range(pygame.joystick.get_count()):
                try:
                    joystick = pygame.joystick.Joystick(attempt_id)
                except pygame.error:
                    continue
                self._joystick = joystick
                break
            else:  # nobreak
                raise ValueError("Could not automatically find an available controller")
        self._action_states = dict[Action, bool]()
        self._last_action_states = dict[Action, bool]()
        self.disable_runtime_checks = disable_runtime_checks

        default_binds: Controller.ActionBinds[Action] = getattr(
            self,
            "default_action_binds",
            {},
        )
        final_binds = dict(default_binds)  # Prevent mutable reference
        override_binds = action_binds or {}
        final_binds.update(override_binds)
        self._action_binds: Controller.ActionBinds[Action] = final_binds

    def _is_actions_mapped(self) -> bool:
        # Ensure all actions are mapped.
        # If instantiated with `handler = Keyboard[MyAction]()`,
        # then `MyAction` will be available at runtime
        if (orig_class := getattr(self, "__orig_class__", None)) is not None:
            action_enum = get_args(orig_class)[0]
            if all(map(self._action_binds.__contains__, action_enum)):
                return True
        return False

    def capture_states(self) -> None:
        """Capture all action state.

        If instantiated with `handler = Controller[MyAction]()`,
        then `MyAction` will be available at runtime.
        Therefore, by calling this method,
        all actions are ensured they map correctly from an action variant to its state.

        `NOTE` Requires `pygame.event.pump` to be called **before** `capture_states`.
        """
        if not self.disable_runtime_checks:
            assert self._is_actions_mapped(), "Missing actions"
        self._last_action_states = self._action_states
        self._action_states = {
            action: self.is_action_pressed(action) for action in self._action_binds
        }

    def is_action_pressed(self, action: Action) -> bool:
        # Extract trigger, that *may* exist
        if (trigger := self._action_binds.get(action, None)) is None:
            return False

        if not isinstance(trigger, Controller.Trigger):
            return self._joystick.get_button(trigger)

        strength = self._joystick.get_axis(trigger.axis)
        match trigger.limit:
            case Controller.Trigger.Limit.POSITIVE:
                return strength > trigger.deadzone / 100
            case Controller.Trigger.Limit.NEGATIVE:
                return strength < -trigger.deadzone / 100
            case None:
                return abs(strength) > trigger.deadzone / 100
            case _:
                assert_never(trigger.limit)

    def is_action_just_pressed(self, action: Action) -> bool:
        return (  # fmt: off
            not self._last_action_states.get(action, True)
            and self.is_action_pressed(action)
        )
        # fmt: on
