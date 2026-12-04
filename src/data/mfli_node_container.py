# -*- coding: utf-8 -*-
"""
Created on Fri Oct  2 15:43:19 2026

@author: Administrator
"""

from __future__ import annotations
from typing import TYPE_CHECKING

import json

if TYPE_CHECKING:
    from zhinst.core import ziDAQServer

    from .mfli_abstract_node import MFLIAbstractNode

from .mfli_leaf_node import MFLILeafNode
from .mfli_demod_polar_amplitude_node import MFLIDemodPolarAmplitudeNode
from .mfli_demod_polar_phase_node import MFLIDemodPolarPhaseNode


class MFLINodeContainer:
    """
    A container which holds all nodes (subclasses of MFLIAbstractNode) that are available for a
    data server. It is filled with the leaf nodes of the data server and the custom nodes, which
    are built from them, e.g. the polar amplitude and phase of the demodulators.

    Attributes
    ----------
    _container : list[MFLIAbstractNode]
        The list which holds all nodes, sorted by their path_sort_key.
    """

    def __init__(self):
        self._container: list[MFLIAbstractNode] = []

    def add(self, mfli_node: MFLIAbstractNode, do_sorting: bool = False) -> None:
        """
        Adds a node to the container, if it is not already inside.

        Parameters
        ----------
        mfli_node : MFLIAbstractNode
            The node which should be added.
        do_sorting : bool, optional
            If the container should be sorted after adding the node. The default is False.

        Returns
        -------
        None
        """

        if mfli_node not in self._container:
            self._container.append(mfli_node)
        if do_sorting:
            self.sort_by_path()

    def fill(self, daq: ziDAQServer) -> None:
        """
        Empties the container and fills it again with all nodes of the data server. First all leaf
        nodes are added, then the custom nodes, which are built from the leaf nodes. To add a new
        custom node class, call its populate_container method here.

        Parameters
        ----------
        daq : ziDAQServer
            The DAQ server which is connected to the data server, from which the nodes are listed.

        Returns
        -------
        None
        """

        self._container: list[MFLIAbstractNode] = []
        daq_list_nodes_json: str = daq.listNodesJSON("/*")
        if daq_list_nodes_json[-4:] == ",\n}\n":
            daq_list_nodes_json = daq_list_nodes_json[:-4] + daq_list_nodes_json[-3:]

        MFLILeafNode.populate_container(self, daq_list_nodes_json)
        MFLIDemodPolarAmplitudeNode.populate_container(self)
        MFLIDemodPolarPhaseNode.populate_container(self)

        self.sort_by_path()

    def sort_by_path(self) -> None:
        """
        Sorts the container by the path sort key of the elements.

        Returns
        -------
        None
        """

        self._container.sort(key=lambda node: node.path_sort_key)

    def get_subscribable_paths(self) -> list[str]:
        """
        Gets all subscribable paths inside of the container.

        Returns
        -------
        list[str]
            All subscribable paths inside of the container.
        """

        result: list[str] = []
        for node in self._container:
            result += node.paths_subscribable
        return list(dict.fromkeys(result))

    def get_paths(self) -> list[str]:
        """
        Gets all paths inside of the container.

        Returns
        -------
        list[str]
            All paths inside of the container.
        """

        result: list[str] = []
        for node in self._container:
            result += node.paths
        return list(dict.fromkeys(result))

    def __iter__(self) -> iter:
        """
        Overrides the internal __iter__ method to enable the iteration through
        the container.

        Returns
        -------
        iter
            The iterator over the container.
        """

        return iter(self._container)

    def __len__(self) -> int:
        """
        Overrides the __len__ method to compute the number of elements in the
        container.

        Returns
        -------
        int
            The number of elements in the container.
        """

        return len(self._container)
