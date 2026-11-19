from app.lexer.automata import IDENTIFIER_DFA, INTEGER_DFA
from app.lexer.lexer import tokenize
from app.parser.parser import parse
from app.security.scanner import scan_security


def analyze_source(code: str) -> dict:
    security = [item.to_dict() for item in scan_security(code)]
    lexical = tokenize(code)
    tree, syntax_errors = (None, []) if lexical.errors else parse(lexical.tokens)
    lexical_errors = [item.to_dict() for item in lexical.errors]
    syntax = [item.to_dict() for item in syntax_errors]
    return {
        "tokens": [token.to_dict() for token in lexical.tokens if token.kind != "EOF"],
        "lexical": {"errors": lexical_errors},
        "syntax": {"status": "skipped" if lexical_errors else "errors" if syntax else "ok", "errors": syntax},
        "syntax_valid": None if lexical_errors else not syntax,
        "security": {"findings": security},
        "tree": tree.to_dict() if tree else None,
        "automaton": {
            "recognizers": [
                {"name": "Identifier", "states": ["START", "IDENTIFIER"], "alphabet": ["LETTER", "DIGIT", "OTHER"], "startState": IDENTIFIER_DFA.start, "acceptingStates": sorted(IDENTIFIER_DFA.accepting), "transitions": IDENTIFIER_DFA.transitions},
                {"name": "Integer literal", "states": ["START", "INTEGER"], "alphabet": ["DIGIT", "OTHER"], "startState": INTEGER_DFA.start, "acceptingStates": sorted(INTEGER_DFA.accepting), "transitions": INTEGER_DFA.transitions},
            ]
        },
        "summary": {"token_count": len(lexical.tokens) - 1, "lexical_error_count": len(lexical_errors), "syntax_error_count": len(syntax), "security_finding_count": len(security)},
        "success": not lexical_errors and not syntax,
    }
