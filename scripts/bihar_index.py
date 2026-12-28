"""Rebuild the index from local upload metadata and dropdown labels."""

import re
from io import StringIO
from pathlib import Path

import pandas as pd

KEYS = ["ac_no", "part_no"]
FIELDS = ["pdf_path", "filesize", "timestamp"]


def read_listing(path):
    """Read the entire listing and check its object and byte totals."""
    rows, _, footer = Path(path).read_text(encoding="utf-8").rstrip().rpartition("\n")
    totals = re.fullmatch(r"TOTAL: (\d+) objects, (\d+) bytes \(.*\)", footer)
    if not totals:
        raise ValueError("Expected object and byte totals at the end of the listing")
    files = pd.read_csv(
        StringIO(rows), sep=r"\s+", names=["filesize", "timestamp", "pdf_path", "meta"]
    )
    if (len(files), files.filesize.sum()) != tuple(map(int, totals.groups())):
        raise ValueError("Listing does not match its object and byte totals")
    return files


def file_keys(paths):
    """Extract the two numbers from each versioned object name."""
    return paths.str.extract(r"/FinalRoll_ACNo_(\d+)PartNo_(\d+)\.pdf#\d+$").astype(int)


def join_labels(labels, files):
    """Require one label and one file for every constituency and part."""
    labels = labels.copy()
    for key, field in zip(KEYS, ["assembly_segment", "part_number"]):
        labels[key] = labels[field].str.extract(r"^(\d+)\s*-", expand=False).astype(int)
    index = labels.merge(
        files[KEYS + FIELDS],
        on=KEYS,
        how="outer",
        validate="one_to_one",
        indicator=True,
        sort=True,
    )
    if (index["_merge"] != "both").any():
        raise ValueError("Constituency and part keys differ between labels and files")
    return index[KEYS + ["assembly_segment", "part_number"] + FIELDS]
