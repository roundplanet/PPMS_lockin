# -*- coding: utf-8 -*-
"""
Created on Wed Dec  2 14:06:56 2026

@author: Administrator
"""

from dataclasses import dataclass


@dataclass
class InfoTableEntry:
    """
    A dataclass to store information about an entry in the info table of the save settings.

    Attributes
    ----------

    """

    info_name: str = ""
    info_value: str = ""

    @classmethod
    def from_dict(cls, d: dict) -> StreamingTableEntry:
        """
        Creats the class from the information given in the dictionary.

        Parameters
        ----------
        d : dict
            The dictionary which holds all the information for this class.

        Returns
        -------
        StreamingTableEntry
            The constructed class.
        """
        return cls(**d)
