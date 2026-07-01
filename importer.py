from __future__ import annotations

import csv
from pathlib import Path

from parser import POParser
from exporter import CSVExporter


class CSVImporter:

    def import_csv(
        self,
        csv_filename: str,
        po_filename: str,
        output_filename: str,
        language: str
    ):

        parser = POParser()

        entries = parser.load_po_file(po_filename)

        parser.set_header_value(
            "Language",
            language
            )

        updated = 0
        missing = 0

        path = Path(csv_filename)

        if not path.exists():
            raise FileNotFoundError(csv_filename)

        with path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            CSVExporter.validate_header(reader.fieldnames)

            for row in reader:

                key = row["Key"]
                translation = row["Translation"]

                entry = parser.find_by_key(
                    entries,
                    key
                )

                if entry is None:

                    missing += 1
                    continue

                parser.update_translation(
                    entry,
                    translation
                )

                updated += 1

        parser.save_po_file(
            entries,
            output_filename
        )

        return {
            "entries": len(entries),
            "updated": updated,
            "missing": missing
        }

    # ---------------------------------------------------------

    
            