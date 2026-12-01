# -*- coding: utf-8 -*-
"""
Created on Tue Oct  6 10:36:33 2026

@author: Administrator
"""

from __future__ import annotations
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from .mfli_abstract_node import MFLIAbstractNode


class MFLIDataInterpreter:
    """
    A class to interprete a nested dictionary acquired from an MFLI. With the given
    nodes that should be evaluated from the Lockin response and which standard
    deviation or length of the data should be saved, the unused entries can be
    eliminated.

    Parameters
    ----------
    nodes_to_interprete : list[MFLIAbstractNode]
        The list of nodes which data should be taken from the nested dictionary
        of the Lockin.
    nodes_to_evalueate_std : list[MFLIAbstractNode]
        The list of nodes which standard deviation of the data from the nested
        dictionary should be saved.
    nodes_to_evaluate_len : list[MFLIAbstractNode]
        The list of nodes which lenght of the data from the nested dictionary
        should be saved.

    Attributes
    ----------
    nodes_to_interprete : list[MFLIAbstractNode]
        The list of nodes which data should be taken from the nested dictionary
        of the Lockin.
    _nti_path_streaming : dict[str, MFLIAbstractNode]
        Maps the streaming path of a node to its MFLIAbstractNode item. Is
        neccessary to construct due to composite datatypes.
    nodes_to_evalueate_std : list[MFLIAbstractNode]
        The list of nodes which standard deviation of the data from the nested
        dictionary should be saved.
    nodes_to_evaluate_len : list[MFLIAbstractNode]
        The list of nodes which lenght of the data from the nested dictionary
        should be saved.

    """

    def __init__(
        self,
        nodes_to_evaluate: list[MFLIAbstractNode],
        nodes_to_evaluate_std: list[MFLIAbstractNode] | None = None,
        nodes_to_evaluate_len: list[MFLIAbstractNode] | None = None,
    ) -> None:

        self.nodes_to_interprete: list[MFLIAbstractNode] = nodes_to_evaluate
        self.nodes_to_evaluate_std: list[MFLIAbstractNode] = nodes_to_evaluate_std or []
        self.nodes_to_evaluate_len: list[MFLIAbstractNode] = nodes_to_evaluate_len or []

    def flatten_and_evaluate_nested_dict(
        self, nested_dict: dict, parent_key: str = "", sep: str = "/"
    ) -> dict[str, np.ndarray]:
        """
        Flattens the given nested dictionary and returns in the end a flat dictionary, where the
        former path is set as the key, devided with the separation key. It is designed as a
        recursive function.

        Parameters
        ----------
        nested_dict : dict
            The nested dictionary, which should be flattened.
        parent_key : str, optional
            The parent key of the dictionary so far one layer higher. The default is "".
        sep : str, optional
            The string which should separate different layers of the nested dictionary.
            The default is "/".

        Returns
        -------
        dict[str, np.ndarray]
            The flattened dictionary, where in the keys the different layers are divided by the
            separation key.
        """

        result: dict[str, np.ndarray] = {}

        for key, value in nested_dict.items():
            new_key: str = f"{parent_key}{sep}{key}" if parent_key else key
            if isinstance(value, dict):
                result.update(self.flatten_and_evaluate_nested_dict(value, new_key, sep))
            else:
                result["/" + new_key]: np.ndarray = value

        return result

    def interprete_nested_dict(self, nested_dict: dict) -> dict[str, float | int | str]:
        """
        Interpretes the nested dictionary. Therefore the data corresponding to the definded nodes
        in the class is read out and if neccessary, the standard deviation and the length of the
        responses are also calculated. In the end there will be a flat dictionary with the node
        streaming paths as the keys and the corresponding value.

        Parameters
        ----------
        nested_dict : dict
            The nested dictionary from the MFLI to evaluate.

        Returns
        -------
        dict[str, float | int | str]
            The flatten dictionary after interpreting.

        Raises
        ------
        ValueError
            If a type from a node is not knwon.
        """

        result: dict[str, float | int | str] = {}
        flattend_dict: dict = self.flatten_and_evaluate_nested_dict(nested_dict)
        for node in self.nodes_to_interprete:
            output: np.ndarray | float | str | int | None = node.extract_output(flattend_dict)
            if output is not None:  # check if new data is available
                if isinstance(output, np.ndarray):
                    if "String" in node.node_type:
                        result.update({node.path_sort_key: str(output[-1])})
                    else:
                        result.update(
                            {node.path_sort_key: node.node_type_casting(node.compute_mean(output))}
                        )
                        if node in self.nodes_to_evaluate_std:
                            result.update({node.path_sort_key + "_std": node.compute_std(output)})
                        if node in self.nodes_to_evaluate_len:
                            result.update({node.path_sort_key + "_len": output.shape[0]})
                else:
                    if "String" in node.node_type:
                        result.update({node.path_sort_key: str(output)})
                    else:
                        result.update({node.path_sort_key: node.node_type_casting(output)})
                        if node in self.nodes_to_evaluate_std:
                            result.update({node.path_sort_key + "_std": 0})
                        if node in self.nodes_to_evaluate_len:
                            result.update({node.path_sort_key + "_len": 1})

        return result
