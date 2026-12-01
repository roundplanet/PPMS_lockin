# -*- coding: utf-8 -*-
"""
Created on Fri Nov 27 15:44:13 2026

@author: Administrator
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from functools import cached_property

import numpy as np

if TYPE_CHECKING:
    import numpy as np
    from .mfli_leaf_node import MFLILeafNode
    from .mfli_node_container import MFLINodeContainer


class MFLIDemodPolarAmplitudeNode:

    def __init__(self, x: MFLILeafNode, y: MFLILeafNode) -> None:
        self.nodes: tuple[MFLILeafNode] = (x, y)

    @classmethod
    def populate_container(cls, container: MFLINodeContainer):
        result = []
        for node in container:
            if node.path_sort_key.split("/")[2] == "demods":
                result.append("/".join(node.path_sort_key.split("/")[:4]))
        for prefix in set(result):
            x: MFLILeafNode | None = None
            y: MFLILeafNode | None = None
            for node in container:
                if node.path_sort_key == prefix + "/sample/x":
                    x: MFLILeafNode = node
                elif node.path_sort_key == prefix + "/sample/y":
                    y: MFLILeafNode = node
            if x is not None and y is not None:
                container.add(cls(x, y))

    @cached_property
    def paths(self) -> list[str]:
        result: list[str] = []
        for node in self.nodes:
            result += node.paths
        return result

    @cached_property
    def paths_subscribable(self) -> list[str]:
        result: list[str] = []
        for node in self.nodes:
            result += node.paths_subscribable
        return result

    @cached_property
    def paths_streaming(self) -> list[str]:
        result: list[str] = []
        for node in self.nodes:
            result += node.paths
        return result

    @cached_property
    def path_sort_key(self) -> str:
        return self.nodes[0].paths[0][:-1] + "polar_amplitude"

    @cached_property
    def node_type(self) -> str:
        return "Custom polar amplitude node"

    @cached_property
    def node_type_casting(self) -> float:
        return float

    @cached_property
    def properties(self) -> str:
        return "Read, Streaming"

    @cached_property
    def unit(self) -> str:
        return "Dependent"

    @cached_property
    def description(self) -> str:
        return "Holds the polar amplitude of the x and y contribution from this demodulator."

    @cached_property
    def readable(self) -> str:
        return True

    def compute_mean(self, output: np.ndarray) -> float:
        rad = np.radians(output)
        return float(np.degrees(np.arctan2(np.mean(np.sin(rad)), np.mean(np.cos(rad)))))

    def compute_std(self, output: np.ndarray) -> float:
        return float(np.std(np.unwrap(np.radians(output), period=2 * np.pi)) * 180 / np.pi)

    def extract_output(self, flat_dict: dict[str, np.ndarray | float]) -> np.ndarray | float | None:
        try:
            x: np.ndarray | float = flat_dict[self.paths[0]]
            y: np.ndarray | float = flat_dict[self.paths[1]]
            return np.sqrt(x**2 + y**2)
        except KeyError:
            return None
