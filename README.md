# Unreal PO Localization Tool

UnrealPOConverter is an open-source utility for working with Unreal Engine localization (.po) files and is tested with Unreal Engine 5.7.4(and expected to work with recent UE5 versions) and Windows 11. It helps you export PO strings to CSV, validate translated CSV files, and import translations back into PO files.
The goal is to provide a reliable round-trip workflow between .po and .csv. After translating the .csv file, UnrealPOConverter reconstructs a .po file that preserves the original structure, allowing Unreal Engine to import the translations correctly without breaking the localization data.

<img width="946" height="730" alt="image" src="https://github.com/user-attachments/assets/8a9c2361-0e39-4145-acf8-f0f920623996" />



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
- The source `.po` file should be the original file exported by Unreal Engine without manual modifications.
- Do not reorder, remove, or rename CSV rows or columns. Only modify the `Translation` column.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

Copyright (c) 2026 Sergio Lindes Molina
