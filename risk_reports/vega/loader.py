import pandas as pd
from pathlib import Path
from risk_reports.config import load_config

REQUIRED_COLUMNS = {"vega", "desk"}


def load_vega(desks: str | list[str] | None = None) -> pd.DataFrame:
    """
    Load vega for one or more desks.

    Args:
        desks:
            - None       -> load all desks
            - str        -> load a single desk e.g. "eqd" or "Liquid Index"
            - list[str]  -> load multiple desks e.g. ["eqd", "rates"]

    Returns:
        Combined DataFrame with a 'desk' column added.

    Raises:
        ValueError:        Unknown desk name supplied.
        FileNotFoundError: CSV path in config does not exist.
        ValueError:        Loaded data is missing required columns.
    """
    config = load_config()
    all_paths = config["vega_paths"]

    # Normalise input: lowercase + strip + spaces to underscores
    if desks is None:
        desks = list(all_paths.keys())
    elif isinstance(desks, str):
        desks = [desks]

    desks = [d.lower().strip().replace(" ", "_") for d in desks]

    # Validate desk names upfront
    unknown = set(desks) - set(all_paths.keys())
    if unknown:
        raise ValueError(
            f"Unknown desks: {unknown}. Valid desks: {list(all_paths.keys())}"
        )

    frames = []
    for desk in desks:
        path = Path(all_paths[desk])
        if not path.exists():
            raise FileNotFoundError(
                f"Vega CSV not found for desk '{desk}': {path}"
            )
        df = pd.read_csv(path)
        df.columns = [c.lower().strip() for c in df.columns]
        df["desk"] = desk
        frames.append(df)

    out = pd.concat(frames, ignore_index=True)

    # Validate required columns are present
    missing = REQUIRED_COLUMNS - set(out.columns)
    if missing:
        raise ValueError(f"Loaded data missing required columns: {missing}")

    if "expiry" in out.columns:
        out["expiry"] = pd.to_datetime(out["expiry"])

    return out
