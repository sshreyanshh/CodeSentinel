from dataclasses import dataclass

from app.lexer.automata import IDENTIFIER_DFA, INTEGER_DFA
from app.models.tokens import Diagnostic, Position, Span, Token

KEYWORDS = {
    "int": "KW_INT", "float": "KW_FLOAT", "double": "KW_DOUBLE", "char": "KW_CHAR",
    "bool": "KW_BOOL", "void": "KW_VOID", "string": "KW_STRING", "long": "KW_LONG",
    "short": "KW_SHORT", "signed": "KW_SIGNED", "unsigned": "KW_UNSIGNED",
    "if": "KW_IF", "else": "KW_ELSE", "while": "KW_WHILE", "for": "KW_FOR",
    "do": "KW_DO", "return": "KW_RETURN", "break": "KW_BREAK",
    "continue": "KW_CONTINUE", "true": "KW_TRUE", "false": "KW_FALSE",
    "using": "KW_USING", "namespace": "KW_NAMESPACE",
}
OPERATORS = {
    "<<": "SHL", ">>": "SHR", "++": "INC", "--": "DEC", "+=": "PLUS_ASSIGN",
    "-=": "MINUS_ASSIGN", "*=": "STAR_ASSIGN", "/=": "SLASH_ASSIGN", "%=": "PERCENT_ASSIGN",
    "==": "EQ", "!=": "NEQ", "<=": "LE", ">=": "GE", "&&": "AND", "||": "OR",
    "::": "SCOPE", "=": "ASSIGN", "+": "PLUS", "-": "MINUS", "*": "STAR",
    "/": "SLASH", "%": "PERCENT", "<": "LT", ">": "GT", "!": "NOT",
}
DELIMITERS = {"(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE", ";": "SEMI", ",": "COMMA"}
TYPE_KEYWORDS = {"KW_INT", "KW_FLOAT", "KW_DOUBLE", "KW_CHAR", "KW_BOOL", "KW_STRING", "KW_LONG", "KW_SHORT", "KW_SIGNED", "KW_UNSIGNED"}


@dataclass
class LexResult:
    tokens: list[Token]
    errors: list[Diagnostic]


def tokenize(source: str) -> LexResult:
    """Tokenize the supported Mini-C++ subset using DFA scans and longest-match operators."""
    tokens: list[Token] = []
    errors: list[Diagnostic] = []
    i, line, column = 0, 1, 1

    def advance(text: str) -> None:
        nonlocal line, column
        for char in text:
            if char == "\n":
                line, column = line + 1, 1
            else:
                column += 1

    while i < len(source):
        ch = source[i]
        if ch.isspace():
            advance(ch); i += 1; continue
        if source.startswith("//", i):
            end = source.find("\n", i)
            text = source[i:] if end < 0 else source[i:end]
            advance(text); i += len(text); continue
        if source.startswith("/*", i):
            start = Position(line, column)
            end = source.find("*/", i + 2)
            text = source[i:] if end < 0 else source[i:end + 2]
            if end < 0:
                errors.append(Diagnostic("Unterminated block comment.", Span(start, start), "LEX_UNTERMINATED_COMMENT"))
            advance(text); i += len(text); continue

        start, start_index = Position(line, column), i
        if ch == "#":
            end = source.find("\n", i)
            text = source[i:] if end < 0 else source[i:end]
            if text.lstrip().startswith("#include"):
                i += len(text); advance(text)
                tokens.append(Token("PREPROCESSOR", text.strip(), Span(start, Position(line, column))))
            else:
                errors.append(Diagnostic("Only #include directives are supported.", Span(start, Position(line, column + 1)), "LEX_INVALID_DIRECTIVE", found=ch))
                advance(ch); i += 1
            continue
        if ch.isascii() and (ch.isalpha() or ch == "_"):
            i = IDENTIFIER_DFA.longest_accepting_prefix(source, i)
            text = source[start_index:i]
            kind = KEYWORDS.get(text, "IDENTIFIER")
        elif ch.isascii() and ch.isdigit() or ch == "." and i + 1 < len(source) and source[i + 1].isdigit():
            if ch == ".":
                i += 1
                while i < len(source) and source[i].isascii() and source[i].isdigit():
                    i += 1
            else:
                i = INTEGER_DFA.longest_accepting_prefix(source, i)
            is_float = False
            if i < len(source) and source[i] == ".":
                is_float = True; i += 1
                while i < len(source) and source[i].isascii() and source[i].isdigit():
                    i += 1
            if i < len(source) and source[i] in "eE":
                exponent = i; i += 1
                if i < len(source) and source[i] in "+-": i += 1
                digits = i
                while i < len(source) and source[i].isascii() and source[i].isdigit(): i += 1
                if digits == i:
                    text = source[start_index:i]
                    errors.append(Diagnostic("Malformed exponent in number literal.", Span(start, Position(line, column + len(text))), "LEX_MALFORMED_NUMBER", found=text))
                    advance(text); continue
                is_float = True
                if exponent == i:  # Defensive; the digit loop necessarily advances for valid exponents.
                    is_float = True
            text, kind = source[start_index:i], "FLOAT_LITERAL" if is_float else "INT_LITERAL"
        elif ch in "\"'":
            quote = ch; i += 1; escaped = False; closed = False
            while i < len(source) and source[i] != "\n":
                current = source[i]
                if escaped:
                    escaped = False
                elif current == "\\":
                    escaped = True
                elif current == quote:
                    i += 1; closed = True; break
                i += 1
            text = source[start_index:i]
            if not closed:
                errors.append(Diagnostic("Unterminated string or character literal.", Span(start, Position(line, column + len(text))), "LEX_UNTERMINATED_LITERAL", found=text))
                advance(text); continue
            if quote == "'":
                content = text[1:-1]
                logical_length = len(content.replace("\\n", "x").replace("\\t", "x").replace("\\r", "x").replace("\\\\", "x").replace("\\'", "x").replace('\\"', "x"))
                if logical_length != 1:
                    errors.append(Diagnostic("A character literal must contain exactly one character.", Span(start, Position(line, column + len(text))), "LEX_MALFORMED_CHAR", found=text))
            kind = "STRING_LITERAL" if quote == '"' else "CHAR_LITERAL"
        else:
            operator = next((op for op in (source[i:i + 2], ch) if op in OPERATORS), None)
            if operator is not None:
                text, kind = operator, OPERATORS[operator]; i += len(text)
            elif ch in DELIMITERS:
                text, kind = ch, DELIMITERS[ch]; i += 1
            else:
                errors.append(Diagnostic(f"Invalid character U+{ord(ch):04X} ({ch!r}).", Span(start, Position(line, column + 1)), "LEX_INVALID_CHARACTER", found=ch))
                advance(ch); i += 1; continue
        advance(text)
        tokens.append(Token(kind, text, Span(start, Position(line, column))))
    tokens.append(Token("EOF", "", Span(Position(line, column), Position(line, column))))
    return LexResult(tokens, errors)
