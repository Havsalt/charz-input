"""
Charz: Input
============

Versatile input interfaces, for keyboard and console.
"""

__all__ = [
    "AbstractInput",
    "Controller",
    "Input",
    "Keyboard",
]

from ._abstract import AbstractInput
from ._controller import Controller
from ._interface import Input
from ._keyboard import Keyboard
