import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from scripts.bihar_index import KEYS, file_keys, join_labels, read_listing


class TestBiharIndex(unittest.TestCase):
    def setUp(self):
        self.labels = pd.DataFrame(
            {
                "assembly_segment": ["2 - B", "1 - A", "1 - A"],
                "part_number": ["1 - Z", "1 - X", "2 - Y"],
            }
        )
        self.files = pd.DataFrame(
            {
                "pdf_path": [
                    f"test/FinalRoll_ACNo_{ac}PartNo_{part}.pdf#7"
                    for ac, part in [(1, 2), (2, 1), (1, 1)]
                ],
                "filesize": [12, 21, 11],
                "timestamp": ["a", "b", "c"],
            }
        )
        self.files[KEYS] = file_keys(self.files.pdf_path)

    def test_independent_label_and_file_order(self):
        index = join_labels(self.labels, self.files)
        self.assertEqual(index.part_number.tolist(), ["1 - X", "2 - Y", "1 - Z"])
        self.assertEqual(index.filesize.tolist(), [11, 12, 21])

    def test_duplicate_keys(self):
        with self.assertRaises(pd.errors.MergeError):
            join_labels(self.labels.iloc[[0, 0, 1]], self.files)
        with self.assertRaises(pd.errors.MergeError):
            join_labels(self.labels, self.files.iloc[[1, 1, 2]])

    def test_unmatched_keys_even_if_counts_agree(self):
        with self.assertRaises(ValueError):
            join_labels(self.labels.iloc[:2], self.files.iloc[:2])
        with self.assertRaises(ValueError):
            join_labels(self.labels, self.files.iloc[:2])
        with self.assertRaises(ValueError):
            join_labels(self.labels.iloc[:2], self.files)

    def test_invalid_keys(self):
        self.labels.loc[0, "part_number"] = "unknown"
        with self.assertRaises(ValueError):
            join_labels(self.labels, self.files)
        with self.assertRaises(ValueError):
            file_keys(pd.Series(["test/invalid.pdf#7"]))

    def test_listing_totals(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "listing.txt"
            rows = "11 2020-08-01 test/FinalRoll_ACNo_1PartNo_1.pdf#7 meta\n"
            path.write_text(rows + "TOTAL: 1 objects, 11 bytes (0 GiB)\n")
            self.assertEqual(read_listing(path).filesize.tolist(), [11])
            for footer in [
                "",
                "TOTAL: 2 objects, 11 bytes (0 GiB)",
                "TOTAL: 1 objects, 12 bytes (0 GiB)",
            ]:
                path.write_text(rows + footer)
                with self.assertRaises(ValueError):
                    read_listing(path)
