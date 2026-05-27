import pandas as pd
from dataclasses import dataclass
from ipydatagrid import DataGrid
from .loader import load_vega


@dataclass
class VegaReport:
    df: pd.DataFrame

    # ------------------------------------------------------------------ #
    # Constructor                                                          #
    # ------------------------------------------------------------------ #

    @classmethod
    def load(cls, desks: str | list[str] | None = None) -> "VegaReport":
        """
        Load vega data for one or more desks and return a VegaReport.

        Args:
            desks:
                - None       -> load all desks
                - str        -> single desk e.g. "eqd" or "Liquid Index"
                - list[str]  -> multiple desks e.g. ["eqd", "rates"]
        """
        return cls(load_vega(desks))

    # ------------------------------------------------------------------ #
    # Grid conversion                                                      #
    # ------------------------------------------------------------------ #

    @staticmethod
    def to_grid(df: pd.DataFrame) -> DataGrid:
        """Convert any DataFrame to an ipydatagrid DataGrid."""
        return DataGrid(df, auto_fit_columns=True)

    # ------------------------------------------------------------------ #
    # Private helpers                                                      #
    # ------------------------------------------------------------------ #

    def _grouped_vega(self, by: list[str]) -> pd.DataFrame:
        """Group and sum vega by one or more columns."""
        return (
            self.df.groupby(by)["vega"]
            .sum()
            .reset_index()
            .sort_values("vega", ascending=False)
        )

    # ------------------------------------------------------------------ #
    # Public reporting methods                                             #
    # ------------------------------------------------------------------ #

    def total_vega(self, desk: str | None = None) -> float:
        """
        Return total vega across all loaded desks, or filtered to one desk.

        Args:
            desk: Optional desk name to filter by before summing.
        """
        df = self.df
        if desk is not None:
            desk = desk.lower().strip().replace(" ", "_")
            df = df[df["desk"] == desk]
        return float(df["vega"].sum())

    def by_desk(self) -> pd.DataFrame:
        """Return vega grouped and summed by desk."""
        return self._grouped_vega(["desk"])

    def by_book(self) -> pd.DataFrame:
        """Return vega grouped and summed by desk and book."""
        return self._grouped_vega(["desk", "book"])
