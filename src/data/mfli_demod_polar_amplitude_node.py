# -*- coding: utf-8 -*-
"""
Created on Fri Nov 27 15:44:13 2026

@author: Administrator
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from functools import cached_property

import numpy as np

from .mfli_abstract_node import MFLIAbstractNode

if TYPE_CHECKING:
    from .mfli_leaf_node import MFLILeafNode
    from .mfli_node_container import MFLINodeContainer


class MFLIDemodPolarAmplitudeNode(MFLIAbstractNode):
    """
    A custom node, which computes the polar amplitude R = sqrt(x^2 + y^2) of a demodulator from
    its x and y samples. It is created for every demodulator which provides x and y.

    Parameters
    ----------
    x : MFLILeafNode
        The leaf node of the x field of the demodulator sample.
    y : MFLILeafNode
        The leaf node of the y field of the demodulator sample.

    Attributes
    ----------
    nodes : tuple[MFLILeafNode, MFLILeafNode]
        The leaf nodes of the x and y field, in this order.
    """

    def __init__(self, x: MFLILeafNode, y: MFLILeafNode) -> None:
        super().__init__((x, y))

    @classmethod
    def populate_container(cls, container: MFLINodeContainer):
        """
        Adds a polar amplitude node for every demodulator in the container, which has both an x
        and a y leaf node. The container must already be filled with the leaf nodes.

        Parameters
        ----------
        container : MFLINodeContainer
            The node container which should be populated.

        Returns
        -------
        None
        """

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
        """
        The paths of the x and y leaf nodes.
        """

        result: list[str] = []
        for node in self.nodes:
            result += node.paths
        return result

    @cached_property
    def paths_subscribable(self) -> list[str]:
        """
        The subscribable paths of the x and y leaf nodes.
        """

        result: list[str] = []
        for node in self.nodes:
            result += node.paths_subscribable
        return result

    @cached_property
    def path_sort_key(self) -> str:
        """
        The unique key of the node, e.g. '/dev1234/demods/0/sample/polar_amplitude'.
        """

        return self.nodes[0].paths[0][:-1] + "polar_amplitude"

    @cached_property
    def node_type(self) -> str:
        """
        The type of the node, shown in the node selection dialog.
        """

        return "Custom polar amplitude node"

    @cached_property
    def node_type_casting(self) -> float:
        """
        The amplitude is cast to float.
        """

        return float

    @cached_property
    def properties(self) -> str:
        """
        The node is readable and can be streamed.
        """

        return "Read, Streaming"

    @cached_property
    def unit(self) -> str:
        """
        The unit depends on the unit of x and y.
        """

        return "Dependent"

    @cached_property
    def description(self) -> str:
        """
        A brief description of the node.
        """

        return "Holds the polar amplitude of the x and y contribution from this demodulator."

    @cached_property
    def readable(self) -> bool:
        """
        The node is always readable.
        """

        return True

    def extract_output(self, flat_dict: dict[str, np.ndarray | float]) -> np.ndarray | float | None:
        """
        Computes the polar amplitude sqrt(x^2 + y^2) of every sample in the poll.

        Parameters
        ----------
        flat_dict : dict[str, np.ndarray | float]
            The flattened dictionary from the poll request of the DAQ server.

        Returns
        -------
        np.ndarray | float | None
            The polar amplitude, or None if the poll did not contain new data for x or y.
        """

        try:
            x: np.ndarray | float = flat_dict[self.paths[0]]
            y: np.ndarray | float = flat_dict[self.paths[1]]
            return np.sqrt(x**2 + y**2)
        except KeyError:
            return None
