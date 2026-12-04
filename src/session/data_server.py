# -*- coding: utf-8 -*-
"""
Created on Tue Oct 13 12:31:08 2026

@author: Administrator
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DataServer:
    """
    A dataclass to store information about the data server of a DAQ server.

    Attributes
    ----------
    host : str
        The host of the data server.
    port : str
        The port of the data server. It is stored as a string, as it is entered in a QLineEdit.
    connected : bool
        If the DAQ server was connected to the data server.
    """

    host: str = "localhost"
    port: str = "8004"
    connected: bool = False

    @classmethod
    def from_dict(cls, d: dict) -> DataServer:
        """
        Creates the class from the information given in the dictionary.

        Parameters
        ----------
        d : dict
            The dictionary which holds all the information for this class.

        Returns
        -------
        DataServer
            The constructed class.
        """

        return cls(
            host=d.get("host", "localhost"),
            port=str(d.get("port", "8004")),
            connected=d.get("connected", False),
        )
