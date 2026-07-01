from __future__ import annotations

from email import header
from pathlib import Path
from typing import List
from typing import Dict


from models import POEntry


class POParser:

    def __init__(self):

        self.header: List[str] = []

    # ==========================================================
    # PUBLIC
    # ==========================================================

    def load_po_file(self, filename: str) -> List[POEntry]:
    
        path = Path(filename)

        if not path.exists():
            raise FileNotFoundError(filename)

        with path.open(
            "r",
            encoding="utf-8",
            newline=""
        ) as file:

            lines = file.readlines()

        blocks = self._split_into_blocks(lines)

        entries: List[POEntry] = []

        for block in blocks:

            entry = self._parse_block(block)

            entries.append(entry)

        return entries

    # ==========================================================
    # INTERNAL
    # ==========================================================

    def _split_into_blocks(
        self,
        lines: List[str]
    ) -> List[List[str]]:

        self.header.clear()

        blocks: List[List[str]] = []

        current: List[str] = []

        header_finished = False

        for line in lines:

            #
            # Every Unreal entry begins with:
            #
            #   #. Key:
            #

            if line.startswith("#. Key:"):

                header_finished = True

                while current and current[-1].strip() == "":
                    current.pop()

                if current:
                    blocks.append(current)
                    current = []

            #
            # Preserve header separately.
            #

            if not header_finished:

                self.header.append(line)
                continue

            current.append(line)

        while current and current[-1].strip() == "":
            current.pop()

        if current:
            blocks.append(current)

        return blocks
        

    # This function parses a block of lines representing a single PO entry 
    # and extracts the relevant information to create a POEntry object. 
    # It iterates through each line in the block, checking for specific prefixes 
    # to identify the key, source location, msgctxt, msgid, and msgstr. 
    def _parse_block(
        self,
        block: List[str]
    ) -> POEntry:

        entry = POEntry()

        entry.lines = block.copy()

        line_index = 0

        while line_index < len(block):

            line = block[line_index].strip()

            #
            # Unreal Key
            #

            if line.startswith("#. Key:"):

                entry.key = line[len("#. Key:"):].strip()

            #
            # SourceLocation
            #

            elif line.startswith("#. SourceLocation:"):

                entry.source_location = line[len("#. SourceLocation:"):].strip()

            #
            # msgctxt
            #

            elif line.startswith("msgctxt"):

                multiline_content, new_line_index = self._read_and_extract_multiline_string(
                    block,
                    line_index
                )

                entry.msgctxt = multiline_content

                line_index = new_line_index

            #
            # msgid
            #

            elif line.startswith("msgid"):

                multiline_content, new_line_index = self._read_and_extract_multiline_string(
                    block,
                    line_index
                )

                entry.msgid = multiline_content

                line_index = new_line_index

            #
            # msgstr
            #

            elif line.startswith("msgstr"):

                entry.msgstr_start = line_index

                multiline_content, new_line_index = self._read_and_extract_multiline_string(
                    block,
                    line_index
                )

                entry.msgstr = multiline_content

                entry.msgstr_end = new_line_index

                line_index = new_line_index

            line_index += 1

        return entry


    #This function extract a multiline string from a block of lines,
    # starting from a specified line index.
    #  It reads the lines until it finds a line that does not start 
    # with a double quote, indicating the end of the multiline string. 
    # The function returns the extracted string and the index of the last line read.
    def _read_and_extract_multiline_string(
        self,
        block: List[str],
        start_line: int
    ) -> tuple[str, int]:

        line = block[start_line].rstrip("\r\n")

        quote = line.find('"')

        if quote == -1:
            return "", start_line

        value = line[quote + 1:-1]

        current = start_line + 1

        while current < len(block):

            next_line = block[current].rstrip("\r\n").strip()

            if not next_line.startswith('"'):
                break

            value += next_line[1:-1]

            current += 1

        return self._decode_escape_sequences(value), current - 1


    
        
    def save_po_file(
        self,
        entries: List[POEntry],
        filename: str
    ):

        path = Path(filename)

        with path.open(
            "w",
            encoding="utf-8",
            newline=""
            ) as file:

            #
            # Header
            #

            file.writelines(self.header)

            #
            # Entries
            #

            for index, entry in enumerate(entries):

                file.writelines(entry.lines)

                #
                # Unreal separates entries with one blank line.
                #

                if index < len(entries) - 1:
                    file.write("\n")


    def find_by_key(
        self,
        entries: List[POEntry],
        key: str
    ) -> POEntry | None:

        for entry in entries:

            if entry.key == key:
                return entry

        return None


    def entry_count(
        self,
        entries: List[POEntry]
    ) -> int:

        return len(entries)

    # This function updates the translation of a given 
    # POEntry object with a new translation string.
    # It modifies the msgstr attribute of the entry 
    # and constructs a replacement block of lines
    def update_translation(
        self,
        entry: POEntry,
        translation: str
    ):

        entry.msgstr = translation

        translation_encoded = self._encode_escape_sequences(translation)

        #
        # Build replacement
        #

        replacement: List[str] = []

        if "\n" not in translation:

            replacement.append(
                f'msgstr "{translation_encoded}"\n'
            )

        else:

            replacement.append('msgstr ""\n')

            lines = translation_encoded.split("\\n")

            for index, line in enumerate(lines):

                if index == len(lines) - 1:
                    replacement.append(
                        f'"{line}"\n'
                    )
                else:
                    replacement.append(
                        f'"{line}\\n"\n'
                    )

        #
        # Replace original msgstr block
        #

        entry.lines[
            entry.msgstr_start:
            entry.msgstr_end + 1
        ] = replacement

        entry.msgstr_end = (
            entry.msgstr_start +
            len(replacement) - 1
        )

    # This function takes a string with escape sequences and converts it into a string 
    # with the actual characters represented by those escape sequences.
    def _encode_escape_sequences(
        self,
        text: str
    ) -> str:

        result = []

        for c in text:

            if c == "\\":
                result.append("\\\\")

            elif c == '"':
                result.append(r"\"")

            elif c == "\n":
                result.append(r"\n")

            elif c == "\r":
                result.append(r"\r")

            elif c == "\t":
                result.append(r"\t")

            else:
                result.append(c)

        return "".join(result)
    
    # This function parses escape sequences in a given string and returns 
    # the unescaped version of the string.
    def _decode_escape_sequences(
        self,
        text: str
    ) -> str:

        result = []

        i = 0

        while i < len(text):

            # Handle escape sequences 
            if text[i] == "\\" and i + 1 < len(text):

                next_character = text[i + 1]

                if next_character == "n":
                    result.append("\n")
                elif next_character == "t":
                    result.append("\t")
                elif next_character == "r":
                    result.append("\r")
                elif next_character == '"':
                    result.append('"')
                elif next_character == "\\":
                    result.append("\\")
                else:
                    result.append(next_character)

                i += 2

            # Add the current character to the result 
            # if it's not part of an escape sequence
            else:

                result.append(text[i])

                i += 1

        # Concatenate the list of characters into a single string and return it
        return "".join(result)
    
    def get_header_dict(
        self
    ) -> Dict[str, str]:

        header_dic = {}

        for line in self.header:

            line = line.strip()

            #
            # Skip the msgid/msgstr block
            #

            if not line.startswith('"'):
                continue

            #
            # Remove quotes
            #

            line = line[1:-1]

            #
            # Remove trailing newline escape
            #

            if line.endswith(r"\n"):
                line = line[:-2]

            #
            # Ignore malformed lines
            #

            if ":" not in line:
                continue

            key, value = line.split(":", 1)

            header_dic[key.strip()] = value.strip()

        return header_dic
    
    def get_header_value(
        self,
        key: str
    ) -> str:

        return self.get_header_dict().get(
        key,
        ""
    )

    def set_header_value(
    self,
    key: str,
    value: str
    ):

        for index, line in enumerate(self.header):

            if not line.startswith('"'):
                continue

            text = line[1:-1]

            if text.endswith(r"\n"):
                text = text[:-2]

            if not text.startswith(f"{key}:"):
                continue

            self.header[index] = f'"{key}: {value}\\n"\n'
            return