import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook

from tools.update_samples_from_local_excel import CSV_FIELDS, workbook_to_csv


class WorkbookExportTests(unittest.TestCase):
    def test_exports_only_requested_fields_and_maps_legacy_locations(self):
        with tempfile.TemporaryDirectory() as directory:
            workbook_path = Path(directory) / "samples.xlsx"
            output_path = Path(directory) / "samples.csv"
            workbook = Workbook()
            worksheet = workbook.active
            worksheet.append([
                "Sample ID",
                "Plant Location",
                "Location",
                "Date Received",
                "Quantity",
                "Other",
            ])
            worksheet.append([
                "SED/001 #A",
                "Site, North",
                "Shelf A",
                datetime(2026, 6, 9),
                "3 jars",
                "discard",
            ])
            workbook.save(workbook_path)

            count = workbook_to_csv(workbook_path, output_path)

            with output_path.open(encoding="utf-8-sig", newline="") as csv_file:
                reader = csv.DictReader(csv_file)
                rows = list(reader)

            self.assertEqual(count, 1)
            self.assertEqual(reader.fieldnames, CSV_FIELDS)
            self.assertEqual(rows[0]["Sample ID"], "SED/001 #A")
            self.assertEqual(rows[0]["Sample Location"], "Site, North")
            self.assertEqual(rows[0]["Storage Location"], "Shelf A")
            self.assertEqual(rows[0]["Sample Date"], "2026-06-09")
            self.assertEqual(rows[0]["Quantity"], "3 jars")
            self.assertEqual(rows[0]["QR Code"], "")
            self.assertTrue(rows[0]["Hyperlink"].endswith("SED%2F001%20%23A"))

    def test_requires_sample_id_column(self):
        with tempfile.TemporaryDirectory() as directory:
            workbook_path = Path(directory) / "samples.xlsx"
            output_path = Path(directory) / "samples.csv"
            workbook = Workbook()
            workbook.active.append(["Name", "Storage Location"])
            workbook.save(workbook_path)

            with self.assertRaisesRegex(RuntimeError, "Sample ID"):
                workbook_to_csv(workbook_path, output_path)


if __name__ == "__main__":
    unittest.main()
