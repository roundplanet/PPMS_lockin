# -*- coding: utf-8 -*-
"""
Created on Thu Nov 26 14:05:29 2026

@author: Administrator
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from functools import cached_property

import numpy as np

if TYPE_CHECKING:
    from .mfli_node_info import MFLINodeInfo
    from .mfli_node_container import MFLINodeContainer


class MFLIAbstractNode:

    def __init__(self, nodes: tuple[MFLINodeInfo | MFLIAbstractNode] | None = None) -> None:
        self.nodes: tuple[MFLINodeInfo | MFLIAbstractNode] = nodes or ()

    @classmethod
    def populate_container(cls, container: MFLINodeContainer):
        raise NotImplementedError

    @cached_property
    def paths(self) -> list[str]:
        raise NotImplementedError

    @cached_property
    def paths_subscribable(self) -> list[str]:
        raise NotImplementedError

    @cached_property
    def paths_streaming(self) -> list[str]:
        raise NotImplementedError

    @cached_property
    def path_sort_key(self) -> str:
        raise NotImplementedError

    @cached_property
    def node_type(self) -> str:
        raise NotImplementedError

    @cached_property
    def node_type_casting(self) -> int | float:
        raise NotImplementedError

    @cached_property
    def properties(self) -> str:
        raise NotImplementedError

    @cached_property
    def unit(self) -> str:
        raise NotImplementedError

    @cached_property
    def description(self) -> str:
        raise NotImplementedError

    @cached_property
    def readable(self) -> str:
        raise NotImplementedError

    def compute_mean(self, output: np.ndarray) -> float:
        return np.mean(output)

    def compute_std(self, output: np.ndarray) -> float:
        return np.std(output)

    def extract_output(self, flat_dict: dict) -> np.ndarray | float:
        raise NotImplementedError
