# -*- coding: utf-8 -*-
"""
Created on Fri Oct  2 14:27:07 2026

@author: Administrator
"""

from __future__ import annotations
from typing import TYPE_CHECKING

from functools import cached_property
import json
from pathlib import Path

import numpy as np

if TYPE_CHECKING:
    from .mfli_node_container import MFLINodeContainer

from .mfli_node_info import MFLINodeInfo
from .mfli_abstract_node import MFLIAbstractNode


class MFLILeafNode(MFLIAbstractNode):
    """
    A node which corresponds to exactly one value of the MFLI. This is either a simple node of
    the data server (Integer, Double or String) or a single field of a composite node, e.g. the
    field 'x' of a ZIDemodSample node.

    Parameters
    ----------
    mfli_node_info : MFLINodeInfo
        The information node of the data server, on which this leaf node is based.
    composite_field : str
        The name of the field inside the composite node, e.g. 'x' or 'time/dataloss'. It is
        empty for non-composite nodes. The default is "".

    Attributes
    ----------
    nodes : tuple[MFLINodeInfo]
        A tuple which only contains the information node of the data server.
    composite_field : str
        The name of the field inside the composite node. It is empty for non-composite nodes.
    """

    def __init__(self, mfli_node_info: MFLINodeInfo, composite_field: str = "") -> None:
        super().__init__((mfli_node_info,))
        self.composite_field: str = composite_field

    @classmethod
    def populate_container(cls, container: MFLINodeContainer, daq_list_nodes_json: str) -> None:
        """
        Adds a leaf node for every node of the data server to the given container. Composite nodes
        are split up into one leaf node per field. The fields of each composite type are read from
        type_fields.json; unknown composite types are skipped with a message.

        Parameters
        ----------
        container : MFLINodeContainer
            The node container which should be populated.
        daq_list_nodes_json : str
            The JSON string returned by ziDAQServer.listNodesJSON, which describes all nodes.

        Returns
        -------
        None
        """

        composite_classes: dict[str, list[str]] = json.loads(
            Path(__file__).with_name("type_fields.json").read_text(encoding="utf-8")
        )

        for info_dict in json.loads(daq_list_nodes_json).values():
            mfli_node_info: MFLINodeInfo = MFLINodeInfo.from_dict(info_dict)
            if mfli_node_info.composite:
                try:
                    for composite_field in composite_classes[mfli_node_info.node_type]:
                        container.add(cls(mfli_node_info, composite_field))
                except KeyError:
                    print(f"Don't know the data-type: {mfli_node_info.node_type}")
            else:
                container.add(cls(mfli_node_info))

    @cached_property
    def paths(self) -> list[str]:
        """
        The full path of the leaf node. For fields of composite nodes, the name of the field is
        appended to the path of the composite node, e.g. '/dev1234/demods/0/sample/x'.

        Returns
        -------
        list[str]
            A list containing the path of the leaf node.
        """

        result: list[str] = []
        for node in self.nodes:
            if self.composite:
                result.append(node.path + "/" + self.composite_field)
            else:
                result.append(node.path)
        return result

    @cached_property
    def paths_subscribable(self) -> list[str]:
        """
        The path to which the DAQ server has to subscribe to receive the data of this node. For
        fields of composite nodes, this is the path of the composite node itself.

        Returns
        -------
        list[str]
            A list containing the subscribable path.
        """

        result: list[str] = []
        for node in self.nodes:
            result.append(node.path)
        return result

    @cached_property
    def path_sort_key(self) -> str:
        """
        The unique key of the node, which is the full path of the leaf node. It is used to sort the
        container, as column key and to identify the node in saved sessions.

        Returns
        -------
        str
            The full path of the leaf node.
        """

        return self.paths[0]

    @cached_property
    def node_type(self) -> str:
        """
        The type of the node, e.g. Double, Integer, String or composite types starting
        with ZI like ZIDemodSample, ZIAuxInSample, ...

        Returns
        -------
        str
            The type of the node.
        """

        if self.composite:
            return f"Element of {self.nodes[0].node_type}"
        return self.nodes[0].node_type

    @cached_property
    def node_type_casting(self) -> callable:
        """
        The type to which the streamed value is cast: int for Integer nodes and float for Double
        nodes and fields of composite nodes. String nodes are not cast, so None is returned.

        Returns
        -------
        callable | None
            The type to which the value should be cast.
        """

        if "Integer" in self.node_type:
            return int
        if "Double" in self.node_type:
            return float
        if "Element" in self.node_type:
            return float

    @cached_property
    def properties(self) -> str:
        """
        The properties of the node, e.g. Read, Write, Setting or Streaming or a combination
        of these.

        Returns
        -------
        str
            The properties of the node.
        """

        return self.nodes[0].properties

    @cached_property
    def unit(self) -> str:
        """
        The unit of the value of the node, if available.

        Returns
        -------
        str
            The unit of the value of the node.
        """

        return self.nodes[0].unit

    @cached_property
    def description(self) -> str:
        """
        A brief description of the node.

        Returns
        -------
        str
            A brief description of the node.
        """

        return self.nodes[0].description

    @cached_property
    def readable(self) -> bool:
        """
        True if the node is readable, False if otherwise.

        Returns
        -------
        bool
            True if the node is readable, False if otherwise.
        """

        return self.nodes[0].readable

    @cached_property
    def composite(self) -> bool:
        """
        True if the datatype consists of further entries, False if it is a simple type
        like Integer, Double or String.

        Returns
        -------
        bool
            True if the datatype consists of further entries, False if it is a simple type
            like Integer, Double or String.
        """

        return self.nodes[0].composite

    def extract_output(self, flat_dict: dict) -> np.ndarray | float | int | str | None:
        """
        Extracts the values of this node from the flattened poll dictionary. Non-composite nodes
        are streamed with a value and a timestamp, so the key is expanded by '/value'.

        Parameters
        ----------
        flat_dict : dict
            The flattened dictionary from the poll request of the DAQ server.

        Returns
        -------
        np.ndarray | float | int | str | None
            The values of the node, or None if the poll did not contain new data for it.
        """

        try:
            if self.composite:
                return flat_dict[self.path_sort_key]
            return flat_dict[self.path_sort_key + "/value"]
        except KeyError:
            return None
