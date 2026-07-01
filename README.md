# Unreal PO Localization Tool

A small desktop utility for Unreal Engine localization workflows version 5.7.4. It helps you export PO strings to CSV, validate translated CSV files, and import translations back into PO files.

## Features

- Load a source `.po` file and view header metadata and translation entries.
- Export PO entries to a CSV file for external translation.
- Select a translated CSV and verify it against the source PO file.
- Create or update a translated `.po` file from CSV translations.

## Getting Started

1. Install Python 3.10+.
2. Run the app using:

```bash
python main.py
```

## How to Use

1. In the `PO Source` tab:
   - Browse for the source `.po` file.
   - Review header metadata and string entries.
   - Click `Export CSV` to save a CSV with translation columns.

2. In the `CSV Source` tab:
   - Browse for the translated CSV file.
   - Click `Verify CSV` to validate its header, duplicate keys, and missing keys.

3. In the `Translated PO` tab:
   - Optionally browse for an existing translated PO file to update.
   - Enter the target language code (e.g. `it`).
   - Click `Create Translated PO` to generate the translated PO.

## File Layout

- `main.py` - Application entry point.
- `gui.py` - Tkinter user interface and user interaction logic.
- `parser.py` - PO parsing and file I/O.
- `exporter.py` - CSV export logic.
- `importer.py` - Importing CSV translations into PO files.
- `validator.py` - CSV validation logic.
- `models.py` - Data model definitions.

## Notes

- The app expects Unreal-style PO headers and entries.
- CSV files must use the header: `Key,Source,Original,Translation`.
- Translation import updates the PO file and preserves the source header.
