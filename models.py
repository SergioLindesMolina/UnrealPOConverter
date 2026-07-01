from dataclasses import dataclass, field


@dataclass
class POEntry:
    # Unreal identifier
    key: str = ""

    # msgctxt
    msgctxt: str = ""

    # English text
    msgid: str = ""

    # Translation
    msgstr: str = ""

    # SourceLocation comment
    source_location: str = ""

    # Original block exactly as read
    lines: list[str] = field(default_factory=list)

    # Location of msgstr inside lines
    msgstr_start: int = -1
    msgstr_end: int = -1

    @property
    def translated(self):
        return self.msgstr != ""

    @property
    def valid(self):
        return (
            self.key != "" and
            self.msgctxt != "" and
            self.msgid != "" and
            self.msgstr_start >= 0
        )