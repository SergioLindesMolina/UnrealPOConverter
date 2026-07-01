import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox

from parser import POParser
from exporter import CSVExporter
from importer import CSVImporter
from validator import CSVValidator
from pathlib import Path


class LocalizationTool:

    def __init__(self):
        """Initialize the localization tool GUI and its internal state."""

        self.root = tk.Tk()

        self.root.title("Unreal PO Localization Tool")
        self.root.geometry("950x700")
        self.root.minsize(900, 650)

        #
        # State
        #

        self.po_file = tk.StringVar()
        self.csv_file = tk.StringVar()
        self.translation_po = tk.StringVar()
        self.target_language = tk.StringVar(value="it")

        self.status = tk.StringVar(value="Ready.")

        #
        # Parsed data
        #

        self.gui_entries = []
        self.gui_header = {}

        #
        # Build UI
        #

        self._build_ui()

    # ------------------------------------------------------------

    def run(self):

        self.root.mainloop()

    # ------------------------------------------------------------

    def _build_ui(self):
        """Build the main application layout, tabs, and status bar."""

        self.notebook = ttk.Notebook(
            self.root
        )

        self.po_tab = ttk.Frame(
            self.notebook
        )

        self.csv_tab = ttk.Frame(
            self.notebook
        )

        self.translation_tab = ttk.Frame(
            self.notebook
        )

        self.notebook.add(
            self.po_tab,
            text="PO Source"
        )

        self.notebook.add(
            self.csv_tab,
            text="CSV Source"
        )

        self.notebook.add(
            self.translation_tab,
            text="Translated PO"
        )

        self.notebook.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=(10, 0)
        )

        #
        # Build tabs
        #

        self._build_po_tab()
        self._build_csv_tab()
        self._build_translation_tab()

        #
        # Disable translation tab
        #

        self.notebook.tab(
            self.translation_tab,
            state="disabled"
        )

        #
        # Status bar
        #

        ttk.Separator(
            self.root,
            orient="horizontal"
        ).pack(
            fill="x",
            padx=10,
            pady=5
        )

        status_frame = ttk.Frame(
            self.root
        )

        status_frame.pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        ttk.Label(
            status_frame,
            text="Status:"
        ).pack(
            side="left"
        )

        ttk.Label(
            status_frame,
            textvariable=self.status
        ).pack(
            side="left",
            padx=5
        )

    # ------------------------------------------------------------

    def _build_po_tab(self):
        """Build the PO source tab UI, including header and entry display."""

        padding = 10

        #
        # Source PO
        #

        source_frame = ttk.LabelFrame(
            self.po_tab,
            text="Source PO"
        )

        source_frame.pack(
            fill="x",
            padx=padding,
            pady=padding
        )

        ttk.Entry(
            source_frame,
            textvariable=self.po_file
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        source_frame.columnconfigure(
            0,
            weight=1
        )

        ttk.Button(
            source_frame,
            text="Browse...",
            command=self.browse_po
        ).grid(
            row=0,
            column=1,
            padx=(5, 10),
            pady=10
        )

        ttk.Button(
            source_frame,
            text="Export CSV",
            command=self.export_csv
        ).grid(
            row=1,
            column=1,
            sticky="e",
            padx=(5, 10),
            pady=(0, 10)
        )

        #
        # Header Information
        #

        header_frame = ttk.LabelFrame(
            self.po_tab,
            text="Header Information"
        )

        header_frame.pack(
            fill="x",
            padx=padding
        )

        self.gui_header_vars = {

            "Project-Id-Version": tk.StringVar(),
            "POT-Creation-Date": tk.StringVar(),
            "PO-Revision-Date": tk.StringVar(),
            "Language": tk.StringVar(),
            "Content-Type": tk.StringVar(),
            "Content-Transfer-Encoding": tk.StringVar()

        }

        labels = [

            ("Project ID Version", "Project-Id-Version"),
            ("POT Creation Date", "POT-Creation-Date"),
            ("PO Revision Date", "PO-Revision-Date"),
            ("Language", "Language"),
            ("Content Type", "Content-Type"),
            ("Transfer Encoding", "Content-Transfer-Encoding")

        ]

        for row, (label, key) in enumerate(labels):

            ttk.Label(
                header_frame,
                text=f"{label}:"
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=10,
                pady=2
            )

            ttk.Label(
                header_frame,
                textvariable=self.gui_header_vars[key]
            ).grid(
                row=row,
                column=1,
                sticky="w",
                padx=10,
                pady=2
            )

        #
        # Entries
        #

        entries_frame = ttk.LabelFrame(
            self.po_tab,
            text="Entries"
        )

        entries_frame.pack(
            fill="both",
            expand=True,
            padx=padding,
            pady=padding
        )

        columns = (

            "Key",
            "Context",
            "Source",
            "Translation"

        )

        self.entry_tree = ttk.Treeview(

            entries_frame,

            columns=columns,

            show="headings",

            height=16

        )

        for column in columns:

            self.entry_tree.heading(
                column,
                text=column
            )

        self.entry_tree.column(
            "Key",
            width=180,
            anchor="w"
        )

        self.entry_tree.column(
            "Context",
            width=180,
            anchor="w"
        )

        self.entry_tree.column(
            "Source",
            width=260,
            anchor="w"
        )

        self.entry_tree.column(
            "Translation",
            width=260,
            anchor="w"
        )

        scrollbar = ttk.Scrollbar(

            entries_frame,

            orient="vertical",

            command=self.entry_tree.yview

        )

        self.entry_tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.entry_tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )
        
    # ------------------------------------------------------------

    def _build_csv_tab(self):
        """Build the CSV source tab UI and display CSV validation details."""

        padding = 10

        #
        # CSV Source
        #

        source_frame = ttk.LabelFrame(
            self.csv_tab,
            text="CSV Source"
        )

        source_frame.pack(
            fill="x",
            padx=padding,
            pady=padding
        )

        ttk.Entry(
            source_frame,
            textvariable=self.csv_file
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        source_frame.columnconfigure(
            0,
            weight=1
        )

        ttk.Button(
            source_frame,
            text="Browse...",
            command=self.browse_csv
        ).grid(
            row=0,
            column=1,
            padx=(5, 10),
            pady=10
        )

        ttk.Button(
            source_frame,
            text="Verify CSV",
            command=self.verify_csv
        ).grid(
            row=1,
            column=1,
            sticky="e",
            padx=(5, 10),
            pady=(0, 10)
        )

        #
        # CSV Information
        #

        info_frame = ttk.LabelFrame(
            self.csv_tab,
            text="CSV Information"
        )

        info_frame.pack(
            fill="x",
            padx=padding
        )

        self.csv_info = {

            "Rows": tk.StringVar(value=""),
            "Translated": tk.StringVar(value=""),
            "Missing": tk.StringVar(value="")

        }

        for row, key in enumerate(self.csv_info):

            ttk.Label(
                info_frame,
                text=f"{key}:"
            ).grid(
                row=row,
                column=0,
                sticky="w",
                padx=10,
                pady=4
            )

            ttk.Label(
                info_frame,
                textvariable=self.csv_info[key]
            ).grid(
                row=row,
                column=1,
                sticky="w",
                padx=10,
                pady=4
            )

    # ------------------------------------------------------------

    def _build_translation_tab(self):
        """Build the translation output tab UI for creating translated PO files."""

        padding = 10

        #
        # Existing PO
        #

        source_frame = ttk.LabelFrame(
            self.translation_tab,
            text="Existing PO (Optional)"
        )

        source_frame.pack(
            fill="x",
            padx=padding,
            pady=padding
        )

        ttk.Entry(
            source_frame,
            textvariable=self.translation_po
        ).grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        source_frame.columnconfigure(
            0,
            weight=1
        )

        ttk.Button(
            source_frame,
            text="Browse...",
            command=self.browse_translation_po
        ).grid(
            row=0,
            column=1,
            padx=(5, 10),
            pady=10
        )

        #
        # Target language
        #

        language_frame = ttk.LabelFrame(
            self.translation_tab,
            text="Target Language"
        )

        language_frame.pack(
            fill="x",
            padx=padding
        )

        ttk.Entry(
            language_frame,
            textvariable=self.target_language,
            width=8
        ).grid(
            row=0,
            column=0,
            padx=10,
            pady=10,
            sticky="w"
        )

        #
        # Create button
        #

        ttk.Button(
            self.translation_tab,
            text="Create Translated PO",
            command=self.import_csv
        ).pack(
            anchor="e",
            padx=padding,
            pady=20
        )

    # ------------------------------------------------------------

    def set_status(
        self,
        text: str
    ):
        """Update the status text displayed at the bottom of the window."""

        self.status.set(text)

    # ------------------------------------------------------------

    def update_translation_tab(self):
        """Enable or disable the translation tab based on file selection state."""

        enabled = (
            self.po_file.get() != ""
            and
            self.csv_file.get() != ""
        )

        self.notebook.tab(
            self.translation_tab,
            state="normal" if enabled else "disabled"
        )
    
        # ------------------------------------------------------------


    def browse_po(self):
        """Open a file dialog to select a source PO file and load its entries."""

        filename = filedialog.askopenfilename(

            title="Select PO File",

            filetypes=[
                ("PO Files", "*.po"),
                ("All Files", "*.*")
            ]

        )

        if not filename:
            return

        self.po_file.set(filename)

        try:

            parser = POParser()

            self.gui_entries = parser.load_po_file(
                filename
            )

            #
            # If your parser exposes the header dictionary
            #

            self.gui_header = parser.get_header_dict()  

            self.populate_header()

            self.populate_entries()

            self.set_status(
                f"Loaded {len(self.gui_entries)} entries."
            )

            self.update_translation_tab()

        except Exception as error:

            messagebox.showerror(
                "PO Parser",
                str(error)
            )

    # ------------------------------------------------------------

    def populate_header(self):
        """Populate the header fields in the PO tab from the parsed PO header."""

        for variable in self.gui_header_vars.values():

            variable.set("")

        for key, value in self.gui_header.items():

            if key in self.gui_header_vars:

                self.gui_header_vars[key].set(value)

    # ------------------------------------------------------------

    def populate_entries(self):
        """Populate the entry tree view with parsed PO entries."""

        self.entry_tree.delete(

            *self.entry_tree.get_children()

        )

        for entry in self.gui_entries:

            self.entry_tree.insert(

                "",

                "end",

                values=(

                    entry.key,

                    entry.msgctxt,

                    entry.msgid,

                    entry.msgstr

                )

            )

    # ------------------------------------------------------------

    def export_csv(self):
        """Export the currently loaded PO entries to a CSV file."""

        if not self.gui_entries:
                self.set_status("Select a PO file.")
                return
                
        source = Path(self.po_file.get())

        output = filedialog.asksaveasfilename(

            title="Export CSV",

            initialdir=str(source.parent),

            initialfile=f"{source.stem}.csv",

            defaultextension=".csv",

            filetypes=[
                ("CSV Files", "*.csv"),
                ("All Files", "*.*")
             ]
        )

        if not output:
                return

        exporter = CSVExporter()

        exporter.export(
            self.gui_entries,
            output
        )

        self.csv_file.set(output)

        self.set_status(
            "CSV exported successfully."
        )

        self.update_translation_tab()

        messagebox.showinfo(
            "CSV Export",
            f"CSV exported successfully.\n\n{output}"
        )

    # ------------------------------------------------------------

    def browse_csv(self):
        """Open a file dialog to select a translated CSV file."""

        filename = filedialog.askopenfilename(

            title="Select CSV File",

            filetypes=[
                ("CSV Files", "*.csv"),
                ("All Files", "*.*")
            ]

        )

        if not filename:
            return

        self.csv_file.set(
            filename
        )

        self.update_translation_tab()

        self.set_status(
            "CSV selected."
        )

    # ------------------------------------------------------------

    def verify_csv(self):
        """Validate the selected CSV against the currently loaded PO file."""

        if not self.po_file.get():

            self.set_status(
                "Select a PO file."
            )

            return

        if not self.csv_file.get():

            self.set_status(
                "Select a CSV file."
            )

            return

        validator = CSVValidator()

        report = validator.validate(

            self.csv_file.get(),

            self.po_file.get()

        )

        #
        # Update UI
        #

        self.csv_info["Rows"].set(
            report["rows"]
        )

        self.csv_info["Translated"].set(
            report["rows"]
        )

        self.csv_info["Missing"].set(
            len(report["missing_keys"])
        )

        if report["valid"]:

            self.set_status(
                "Validation passed."
            )

            messagebox.showinfo(

                "Validation",

                f"""Validation passed successfully.

                Rows: {report['rows']}
                """

            )

        else:

            validator.print_report(report)

            self.set_status(
                "Validation failed."
            )

            messagebox.showerror(

                "Validation",

                f"""Validation failed.

                Header Valid : {report['header_valid']}
                Duplicate Keys : {len(report['duplicates'])}
                Missing Keys : {len(report['missing_keys'])}
                Empty Keys : {len(report['empty_keys'])}

                See console for details."""

            )

   

    def browse_translation_po(self):
        """Open a file dialog to select an existing translated PO file."""

        filename = filedialog.askopenfilename(

            title="Select Existing PO",

            filetypes=[
                ("PO Files", "*.po"),
                ("All Files", "*.*")
            ]

        )

        if filename:

            self.translation_po.set( 
                filename
            )

    # ------------------------------------------------------------

    def import_csv(self):
        """Import translations from the selected CSV into a new or existing PO file."""

        if not self.po_file.get():

            self.set_status(
                "Select a source PO."
            )

            return

        if not self.csv_file.get():

            self.set_status(
                "Select a CSV."
            )

            return

        importer = CSVImporter()

        #
        # Existing PO selected
        #

        if self.translation_po.get():

            output = self.translation_po.get()

        #
        # Ask where to create the new PO
        #

        else:

            source = Path(self.po_file.get())

            stem = source.stem

            #
            # Replace existing language suffix if present
            #

            if "_" in stem:

                stem = stem.rsplit("_", 1)[0]

            output = filedialog.asksaveasfilename(

                title="Create Translated PO",

                initialdir=str(source.parent),

                initialfile=f"{stem}_{self.target_language.get()}.po",

                defaultextension=".po",

                filetypes=[
                    ("PO Files", "*.po"),
                    ("All Files", "*.*")
                ]
            )

            if not output:
                return

            #
            # Remember the created file
            #

            self.translation_po.set(output)

        result = importer.import_csv(

            self.csv_file.get(),

            self.po_file.get(),

            output,

            self.target_language.get()

)

        self.set_status(

            f"Imported {result['updated']} translations."

        )

        messagebox.showinfo(

            "Import Complete",

            f"""Import completed successfully.

            Entries : {result['entries']}
            Updated : {result['updated']}
            Missing : {result['missing']}

            Output:

            {output}
            """

        )