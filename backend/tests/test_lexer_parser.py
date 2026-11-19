from app.lexer.lexer import tokenize
from app.parser.parser import parse


def test_lexer_longest_match_and_positions():
    result = tokenize("int x=1<=2;\nreturn x!=0;")
    assert [token.kind for token in result.tokens[:5]] == ["KW_INT", "IDENTIFIER", "ASSIGN", "INT_LITERAL", "LE"]
    assert result.tokens[5].span.start.line == 1
    assert next(token for token in result.tokens if token.lexeme == "return").span.start.line == 2
    assert not result.errors


def test_lexer_recognizes_logical_not():
    result = tokenize("!")
    assert result.tokens[0].kind == "NOT"
    assert not result.errors


def test_parser_rejects_missing_semicolon_and_reports_expected_token():
    result = tokenize("int main() { int x = 1 }")
    tree, errors = parse(result.tokens)
    assert tree is None
    assert errors[0].expected == ("SEMI",)


def test_parse_tree_terminal_leaves_preserve_source_token_order():
    result = tokenize("int main() { return 0; }")
    tree, errors = parse(result.tokens)
    assert not errors

    def leaves(node):
        if node.lexeme is not None:
            return [node.lexeme]
        return [lexeme for child in node.children for lexeme in leaves(child)]

    assert leaves(tree) == [token.lexeme for token in result.tokens if token.kind != "EOF"]


def test_security_flags_mixed_script_identifier():
    from app.security.scanner import scan_security

    findings = scan_security("int main() { int aа = 1; }")
    assert any(item.code == "SEC_MIXED_SCRIPT_IDENTIFIER" for item in findings)
