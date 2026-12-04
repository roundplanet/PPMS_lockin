# -*- coding: utf-8 -*-
"""
Created on Wed Dec  2 14:06:56 2026

@author: Administrator
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class InfoTableEntry:
    """
    A dataclass to store information about an entry in the info table of the save settings.

    Attributes
    ----------
    info_name : str
        The name of the info entry, written as the second field of the INFO line in the header.
    info_value : str
        The value of the info entry, written as the third field of the INFO line in the header.
    """

    info_name: str = ""
    info_value: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> InfoTableEntry:
        """
        Creates the class from the information given in the dictionary.

        Parameters
        ----------
        d : dict
            The dictionary which holds all the information for this class.

        Returns
        -------
        InfoTableEntry
            The constructed class.
        """
        return cls(**d)
