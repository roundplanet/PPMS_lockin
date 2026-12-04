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
    """
    An abstract class from which all custom classes of nodes should inherit, to ensure the basic
    working principle in the handling container.

    Parameters
    ----------
    nodes : tuple[MFLINodeInfo | MFLIAbstractNode] | None
        The nodes on which the node itself rely on. For simple leaf nodes, this is just the info
        node, but for more complex nodes it can also be other subclasses of the abstract class.

    Attributes
    ----------
    nodes : tuple[MFLINodeInfo | MFLIAbstractNode] | None
        The nodes on which the node itself rely on. For simple leaf nodes, this is just the info
        node, but for more complex nodes it can also be other subclasses of the abstract class.
    paths : list[str]
        The paths of the nodes in this node.
    paths_subscribable : list[str]
        The subscribable paths of the nodes in this node.
    path_sort_key : str
        The key which is used to sort the container. It should be unique in the MFLI framework.
    node_type : str
        The type of the node.
    node_type_casting : callable
        The type to which the streaming result should be casted.
    properties : str
        The properties of the node, e.g. Read, Write, Setting or Streaming or a combination
        of these.
    unit : str
        The unit of the value of the node, if available.
    description : str
        A brief description of the node.
    readable : bool
        True if the node is readable, False if otherwise.
    """

    def __init__(self, nodes: tuple[MFLINodeInfo | MFLIAbstractNode] | None = None) -> None:
        self.nodes: tuple[MFLINodeInfo | MFLIAbstractNode] = nodes or ()

    @classmethod
    def populate_container(cls, container: MFLINodeContainer) -> None:
        """
        Populates the given container with a specific method.

        Parameters
        ----------
        container : MFLINodeContainer
            The node container which should be populated.

        Returns
        -------
        None

        Raises
        ------
        NotImplementedError
            If the subclass don't override this method, an error will be raised.
        """

        raise NotImplementedError

    @cached_property
    def paths(self) -> list[str]:
        """
        The paths of the nodes in this node.

        Raises
        ------
        NotImplementedError
            If the subclass don't override this property, an error will be raised.
        """

        raise NotImplementedError

    @cached_property
    def paths_subscribable(self) -> list[str]:
        """
        The subscribable paths of the nodes in this node..

        Raises
        ------
        NotImplementedError
            If the subclass don't override this property, an error will be raised.
        """

        raise NotImplementedError

    @cached_property
    def path_sort_key(self) -> str:
        """
        The key which is used to sort the container. It should be unique in the MFLI framework.

        Raises
        ------
        NotImplementedError
            If the subclass don't override this property, an error will be raised.
        """

        raise NotImplementedError

    @cached_property
    def node_type(self) -> str:
        """
        The type of the node.

        Raises
        ------
        NotImplementedError
            If the subclass don't override this property, an error will be raised.
        """

        raise NotImplementedError

    @cached_property
    def node_type_casting(self) -> callable:
        """
        The type to which the streaming result should be casted.

        Raises
        ------
        NotImplementedError
            If the subclass don't override this property, an error will be raised.
        """

        raise NotImplementedError

    @cached_property
    def properties(self) -> str:
        """
        The properties of the node, e.g. Read, Write, Setting or Streaming or a combination
        of these.

        Raises
        ------
        NotImplementedError
            If the subclass don't override this property, an error will be raised.
        """

        raise NotImplementedError

    @cached_property
    def unit(self) -> str:
        """
        The unit of the value of the node, if available.

        Raises
        ------
        NotImplementedError
            If the subclass don't override this property, an error will be raised.
        """

        raise NotImplementedError

    @cached_property
    def description(self) -> str:
        """
        A brief description of the node.

        Raises
        ------
        NotImplementedError
            If the subclass don't override this property, an error will be raised.
        """

        raise NotImplementedError

    @cached_property
    def readable(self) -> str:
        """
        True if the node is readable, False if otherwise.

        Raises
        ------
        NotImplementedError
            If the subclass don't override this property, an error will be raised.
        """

        raise NotImplementedError

    def compute_mean(self, output: np.ndarray) -> float:
        """
        Defines the method on how to compute the mean of the streamed values. The standard would be
        numpy's mean function.

        Parameters
        ----------
        output : np.ndarray
            The extracted output of the flattened dictionary from the poll request of the DAQ server.

        Returns
        -------
        float
            The corresponding mean value of the output.
        """

        return np.mean(output)

    def compute_std(self, output: np.ndarray) -> float:
        """
        Defines the method on how to compute the standard deviation of the streamed values. The
        standard would be numpy's std function.

        Parameters
        ----------
        output : np.ndarray
            The extracted output of the flattened dictionary from the poll request of the DAQ server.

        Returns
        -------
        float
            The corresponding std value of the output.
        """

        return np.std(output)

    def extract_output(self, flat_dict: dict) -> np.ndarray | float:
        """
        Extracts the relevant output from the given flattened dictionary from the poll request of the
        DAQ server. For simple leaf nodes, this just returns the corresponding values, for more
        complex nodes, multiple calculations can be performed before returning the output.

        Parameters
        ----------
        flat_dict : dict
            The flattened dictionary from the poll request of the DAQ server.

        Returns
        -------
        np.ndarray | float
            The extracted output.

        Raises
        ------
        NotImplementedError
            If the subclass don't override this method, an error will be raised.
        """

        raise NotImplementedError
