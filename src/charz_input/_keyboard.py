from __future__ import annotations

from collections.abc import Mapping
from enum import Enum
from typing import get_args

import keyboard

from ._abstract import AbstractInput


class Keyboard[Action: Enum](AbstractInput[Action]):
    """[`Keyboard`] implementation for [`Input`] handler."""

    type Key = str | int
    type ScanCode = int
    type KeyCombination = str | list[ScanCode]
    type ActionBinds = Mapping[Action, Keyboard.Key | Keyboard.KeyCombination]

    #: Can be defined in subclass definition
    default_action_binds: ActionBinds  # ClassVar

    def __init__(
        self,
        action_binds: ActionBinds | None = None,
        modifier_key: Keyboard.Key = "Shift",
    ) -> None:
        self._action_states = dict[Action, bool]()
        self._last_action_states = dict[Action, bool]()
        self._modifier_key = modifier_key

        default_binds: Keyboard.ActionBinds = getattr(self, "default_action_binds", {})
        final_binds = dict(default_binds)  # Prevent mutable reference
        override_binds = action_binds or {}
        final_binds.update(override_binds)
        self._action_binds: Keyboard.ActionBinds = final_binds

    def capture_states(self) -> None:
        # Ensure all actions are mapped.
        # If instantiated with `handler = Keyboard[MyAction]()`,
        # then `MyAction` will be available at runtime
        if (orig_class := getattr(self, "__orig_class__", None)) is not None:
            action_enum = get_args(orig_class)[0]
            assert all(map(self._action_binds.__contains__, action_enum)), (
                "Missing actions"
            )
        self._last_action_states = self._action_states
        self._action_states = {
            action: self.is_action_pressed(action) for action in self._action_binds
        }

    def is_action_pressed(self, action: Action) -> bool:
        # Extract trigger, that *may* exist
        if (trigger := self._action_binds.get(action, None)) is None:
            return False

        # Literal key, named key, or key combination using "+"
        if isinstance(trigger, str):
            keys = trigger.format(modifier=self._modifier_key)
            return keyboard.is_pressed(keys)

        # Single scancode or list of scancodes
        return keyboard.is_pressed(trigger)

    def is_action_just_pressed(self, action: Action) -> bool:
        return (  # fmt: off
            not self._last_action_states.get(action, True)
            and self.is_action_pressed(action)
        )
        # fmt: on
