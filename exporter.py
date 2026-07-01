from __future__ import annotations

import csv
from pathlib import Path
from typing import List

from models import POEntry


class CSVExporter:

    HEADER = [
        "Key",
        "Source",
        "Original",
        "Translation"
    ]

    def export(
        self,
        entries: List[POEntry],
        filename: str
    ):

        path = Path(filename)

        with path.open(
            "w",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            writer = csv.writer(
                file,
                delimiter=",",
                quotechar='"',
                quoting=csv.QUOTE_MINIMAL
            )

            writer.writerow(self.HEADER)

            for entry in entries:
                
                self.export_entry(
                    writer,
                    entry
                )
                
                

    def export_entry(
        self,
        writer,
        entry: POEntry
    ):

        writer.writerow(
            [
                entry.key,
                entry.source_location,
                entry.msgid,
                entry.msgstr
            ]
        )

    @staticmethod
    def validate_header(
        row: List[str]
    ) -> bool:
        
        if row != CSVExporter.HEADER:
            raise RuntimeError(
                "Invalid CSV header."
            )

