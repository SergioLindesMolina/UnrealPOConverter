from __future__ import annotations

import csv
from pathlib import Path

from parser import POParser


class CSVValidator:

    EXPECTED_HEADER = [
        "Key",
        "Source",
        "Original",
        "Translation"
    ]

    def validate(
        self,
        csv_filename: str,
        po_filename: str
    ) -> dict:

        parser = POParser()

        entries = parser.load_po_file(po_filename)

        po_keys = {
            entry.key
            for entry in entries
        }

        result = {
            "valid": True,
            "rows": 0,
            "duplicates": [],
            "missing_keys": [],
            "empty_keys": [],
            "header_valid": True
        }

        path = Path(csv_filename)

        if not path.exists():
            raise FileNotFoundError(csv_filename)

        seen_keys = set()

        with path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if reader.fieldnames != self.EXPECTED_HEADER:

                result["header_valid"] = False
                result["valid"] = False

                return result

            for row_number, row in enumerate(reader, start=2):

                result["rows"] += 1

                key = row["Key"].strip()

                #
                # Empty key
                #

                if key == "":

                    result["empty_keys"].append(
                        row_number
                    )

                    result["valid"] = False

                    continue

                #
                # Duplicate key
                #

                if key in seen_keys:

                    result["duplicates"].append(
                        key
                    )

                    result["valid"] = False

                    continue

                seen_keys.add(key)

                #
                # Missing in PO
                #

                if key not in po_keys:

                    result["missing_keys"].append(
                        key
                    )

                    result["valid"] = False

        return result

    def print_report(
        self,
        report: dict
    ):

        print()

        print("========== CSV VALIDATION ==========")

        print(f"Rows           : {report['rows']}")
        print(f"Header         : {'OK' if report['header_valid'] else 'INVALID'}")
        print(f"Duplicate Keys : {len(report['duplicates'])}")
        print(f"Missing Keys   : {len(report['missing_keys'])}")
        print(f"Empty Keys     : {len(report['empty_keys'])}")

        print()

        if report["valid"]:

            print("Validation PASSED")

        else:

            print("Validation FAILED")

            if report["duplicates"]:

                print("\nDuplicate Keys:")

                for key in report["duplicates"]:

                    print(key)

            if report["missing_keys"]:

                print("\nMissing Keys:")

                for key in report["missing_keys"]:

                    print(key)

            if report["empty_keys"]:

                print("\nRows With Empty Key:")

                for row in report["empty_keys"]:

                    print(row)