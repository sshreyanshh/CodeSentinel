import unicodedata

from app.models.tokens import Diagnostic, Position, Span

BIDI = {chr(value) for value in (*range(0x202A, 0x202F), *range(0x2066, 0x206A), 0x200E, 0x200F, 0x061C)}


def scan_security(source: str) -> list[Diagnostic]:
    findings: list[Diagnostic] = []
    line, column = 1, 1
    for char in source:
        category = unicodedata.category(char)
        if char in BIDI:
            findings.append(Diagnostic("Bidirectional control character can change displayed text order.", Span(Position(line, column), Position(line, column + 1)), "SEC_BIDI_CONTROL", "warning", found=f"U+{ord(char):04X}"))
        elif category in {"Cf", "Cc", "Cs"} and char not in "\n\r\t":
            findings.append(Diagnostic(f"Unexpected Unicode {unicodedata.name(char, 'control character')} in source.", Span(Position(line, column), Position(line, column + 1)), "SEC_INVISIBLE_CONTROL", "warning", found=f"U+{ord(char):04X}"))
        if char == "\n":
            line, column = line + 1, 1
        else:
            column += 1
    # Conservative mixed-script warning: only identifiers containing Latin and another alphabetic script.
    for match in _identifiers(source):
        scripts = {"LATIN" if "LATIN" in unicodedata.name(ch, "") else unicodedata.name(ch, "").split(" ")[0] for ch in match[0] if ch.isalpha()}
        if "LATIN" in scripts and len(scripts) > 1:
            text, ln, col = match
            findings.append(Diagnostic("Identifier mixes Latin with another script; review for visually confusable characters.", Span(Position(ln, col), Position(ln, col + len(text))), "SEC_MIXED_SCRIPT_IDENTIFIER", "warning", found=text))
    return findings


def _identifiers(source: str):
    line, col, i = 1, 1, 0
    while i < len(source):
        ch = source[i]
        if ch.isalpha() or ch == "_":
            start, start_col = i, col
            while i < len(source) and (source[i].isalnum() or source[i] == "_"):
                i += 1; col += 1
            yield source[start:i], line, start_col
            continue
        if ch == "\n": line, col = line + 1, 1
        else: col += 1
        i += 1
