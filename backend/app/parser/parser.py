from app.lexer.lexer import TYPE_KEYWORDS
from app.models.tokens import Diagnostic, Span, Token, TreeNode


class ParseFailure(Exception):
    def __init__(self, message: str, token: Token, expected: tuple[str, ...] = ()):
        code = "SYN_UNEXPECTED_EOF" if token.kind == "EOF" else "SYN_UNEXPECTED_TOKEN"
        self.diagnostic = Diagnostic(message, token.span, code, "error", expected, token.kind)


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens, self.i = tokens, 0

    @property
    def current(self) -> Token:
        return self.tokens[min(self.i, len(self.tokens) - 1)]

    def take(self, kind: str) -> Token:
        if self.current.kind != kind:
            raise ParseFailure(f"Expected {kind}, found {self.current.kind}.", self.current, (kind,))
        token = self.current
        self.i += 1
        return token

    def node(self, name: str, *children: TreeNode, span: Span | None = None) -> TreeNode:
        starts = [child.span.start for child in children if child.span]
        ends = [child.span.end for child in children if child.span]
        if span is None:
            span = Span(starts[0], ends[-1]) if starts else self.current.span
        return TreeNode(name, tuple(children), span)

    def terminal(self, token: Token) -> TreeNode:
        return TreeNode(token.kind, (), token.span, token.lexeme)

    def parse(self) -> TreeNode:
        children: list[TreeNode] = []
        while self.current.kind == "PREPROCESSOR":
            token = self.current
            if token.lexeme not in {
                "#include <iostream>", "#include<iostream>", '#include "iostream"',
                "#include <string>", "#include<string>", '#include "string"',
                "#include <bits/stdc++.h>", "#include<bits/stdc++.h>",
            }:
                raise ParseFailure("Unsupported include; use iostream, string, or bits/stdc++.h.", token, ("supported #include",))
            children.append(self.terminal(token)); self.i += 1
        if self.current.kind == "KW_USING":
            using = self.take("KW_USING")
            namespace = self.take("KW_NAMESPACE")
            std = self.take("IDENTIFIER")
            if std.lexeme != "std":
                raise ParseFailure("Expected std after using namespace.", std, ("std",))
            semi = self.take("SEMI")
            children.extend(map(self.terminal, (using, namespace, std, semi)))
        typ = self.take("KW_INT")
        name = self.take("IDENTIFIER")
        if name.lexeme != "main":
            raise ParseFailure("The supported program entry point must be main.", name, ("main",))
        left = self.take("LPAREN")
        parameters: list[TreeNode] = []
        if self.current.kind == "KW_VOID":
            parameters.append(self.terminal(self.take("KW_VOID")))
        right = self.take("RPAREN")
        body = self.block()
        self.take("EOF")
        children.extend([self.terminal(typ), self.terminal(name), self.terminal(left), *parameters, self.terminal(right), body])
        # Keep the complete main signature and body in the tree in source order.
        return self.node("Program", *children)

    def block(self) -> TreeNode:
        left = self.take("LBRACE")
        statements = []
        while self.current.kind not in {"RBRACE", "EOF"}:
            statements.append(self.statement())
        right = self.take("RBRACE")
        return self.node("Block", self.terminal(left), self.node("StatementList", *statements), self.terminal(right))

    def parse_type(self) -> list[TreeNode]:
        if self.current.kind == "IDENTIFIER" and self.current.lexeme == "std" and self.i + 2 < len(self.tokens) and self.tokens[self.i + 2].kind == "KW_STRING":
            namespace = self.terminal(self.current); self.i += 1
            scope = self.terminal(self.take("SCOPE"))
            string = self.terminal(self.take("KW_STRING"))
            return [namespace, scope, string]
        if self.current.kind not in TYPE_KEYWORDS:
            raise ParseFailure("Expected a variable type.", self.current, tuple(sorted(TYPE_KEYWORDS)))
        parts = [self.terminal(self.current)]
        previous = self.current.kind
        self.i += 1
        if previous in {"KW_LONG", "KW_SHORT", "KW_SIGNED", "KW_UNSIGNED"} and self.current.kind in TYPE_KEYWORDS:
            parts.append(self.terminal(self.current)); self.i += 1
        return parts

    def declaration(self, with_semicolon: bool = True) -> TreeNode:
        parts = self.parse_type()
        while True:
            parts.append(self.terminal(self.take("IDENTIFIER")))
            if self.current.kind == "ASSIGN":
                parts.append(self.terminal(self.current)); self.i += 1
                parts.append(self.expression())
            if self.current.kind != "COMMA":
                break
            parts.append(self.terminal(self.take("COMMA")))
        if with_semicolon:
            parts.append(self.terminal(self.take("SEMI")))
        return self.node("Declaration", *parts)

    def assignment(self, with_semicolon: bool = False) -> TreeNode:
        parts = []
        if self.current.kind in {"INC", "DEC"}:
            parts.append(self.terminal(self.current)); self.i += 1
            parts.append(self.terminal(self.take("IDENTIFIER")))
        else:
            parts.append(self.terminal(self.take("IDENTIFIER")))
            if self.current.kind in {"INC", "DEC"}:
                parts.append(self.terminal(self.current)); self.i += 1
                if with_semicolon:
                    parts.append(self.terminal(self.take("SEMI")))
                return self.node("Assignment", *parts)
            op_kinds = {"ASSIGN", "PLUS_ASSIGN", "MINUS_ASSIGN", "STAR_ASSIGN", "SLASH_ASSIGN", "PERCENT_ASSIGN"}
            if self.current.kind not in op_kinds:
                raise ParseFailure("Expected an assignment operator or increment/decrement.", self.current, tuple(sorted(op_kinds | {"INC", "DEC"})))
            parts.append(self.terminal(self.current)); self.i += 1
            parts.append(self.expression())
        if with_semicolon:
            parts.append(self.terminal(self.take("SEMI")))
        return self.node("Assignment", *parts)

    def stream_name(self) -> list[TreeNode]:
        parts = []
        if self.current.kind == "IDENTIFIER" and self.current.lexeme == "std":
            parts.append(self.terminal(self.current)); self.i += 1
            parts.append(self.terminal(self.take("SCOPE")))
        name = self.take("IDENTIFIER")
        if name.lexeme not in {"cout", "cin", "endl"}:
            raise ParseFailure("Expected cout or cin stream.", name, ("cout", "cin"))
        parts.append(self.terminal(name))
        return parts

    def io_statement(self) -> TreeNode:
        parts = self.stream_name()
        stream = parts[-1].lexeme
        if stream == "endl":
            raise ParseFailure("endl is only valid in output expressions.", self.current)
        if stream == "cout":
            while self.current.kind == "SHL":
                parts.append(self.terminal(self.current)); self.i += 1
                parts.append(self.expression(stop_kinds={"SHL"}))
        else:
            while self.current.kind == "SHR":
                parts.append(self.terminal(self.current)); self.i += 1
                target = self.take("IDENTIFIER")
                parts.append(self.node("InputTarget", self.terminal(target)))
        parts.append(self.terminal(self.take("SEMI")))
        return self.node("OutputStatement" if stream == "cout" else "InputStatement", *parts)

    def statement(self) -> TreeNode:
        kind = self.current.kind
        if kind == "SEMI":
            return self.node("EmptyStatement", self.terminal(self.take("SEMI")))
        if kind == "LBRACE":
            return self.block()
        if kind in TYPE_KEYWORDS:
            return self.declaration()
        if kind == "IDENTIFIER":
            if self.current.lexeme == "std" and self.i + 2 < len(self.tokens) and self.tokens[self.i + 2].kind == "KW_STRING":
                return self.declaration()
            if self.current.lexeme in {"cout", "cin"} or self.current.lexeme == "std" and self.i + 2 < len(self.tokens) and self.tokens[self.i + 2].lexeme in {"cout", "cin"}:
                return self.io_statement()
            return self.assignment(with_semicolon=True)
        if kind in {"INC", "DEC"}:
            return self.assignment(with_semicolon=True)
        if kind == "KW_RETURN":
            kw = self.take("KW_RETURN")
            parts = [self.terminal(kw)]
            if self.current.kind != "SEMI":
                parts.append(self.expression())
            parts.append(self.terminal(self.take("SEMI")))
            return self.node("ReturnStatement", *parts)
        if kind == "KW_IF":
            kw = self.take("KW_IF"); lp = self.take("LPAREN"); cond = self.expression(); rp = self.take("RPAREN"); body = self.statement()
            parts = [self.terminal(kw), self.terminal(lp), cond, self.terminal(rp), body]
            if self.current.kind == "KW_ELSE":
                parts.extend((self.terminal(self.take("KW_ELSE")), self.statement()))
            return self.node("IfStatement", *parts)
        if kind == "KW_WHILE":
            kw = self.take("KW_WHILE"); lp = self.take("LPAREN"); cond = self.expression(); rp = self.take("RPAREN"); body = self.statement()
            return self.node("WhileStatement", self.terminal(kw), self.terminal(lp), cond, self.terminal(rp), body)
        if kind == "KW_FOR":
            return self.for_statement()
        if kind == "KW_DO":
            kw = self.take("KW_DO"); body = self.statement(); while_kw = self.take("KW_WHILE"); lp = self.take("LPAREN"); condition = self.expression(); rp = self.take("RPAREN"); semi = self.take("SEMI")
            return self.node("DoWhileStatement", self.terminal(kw), body, self.terminal(while_kw), self.terminal(lp), condition, self.terminal(rp), self.terminal(semi))
        if kind in {"KW_BREAK", "KW_CONTINUE"}:
            keyword = self.current; self.i += 1
            return self.node("JumpStatement", self.terminal(keyword), self.terminal(self.take("SEMI")))
        raise ParseFailure("Expected a declaration, assignment, I/O, control-flow statement, return, or block.", self.current, tuple(sorted(TYPE_KEYWORDS | {"IDENTIFIER", "KW_RETURN", "KW_IF", "KW_WHILE", "KW_FOR", "KW_DO", "LBRACE"})))

    def for_statement(self) -> TreeNode:
        kw = self.take("KW_FOR"); lp = self.take("LPAREN"); parts = [self.terminal(kw), self.terminal(lp)]
        if self.current.kind in TYPE_KEYWORDS:
            parts.append(self.declaration(with_semicolon=False))
        elif self.current.kind != "SEMI":
            parts.append(self.assignment())
        parts.append(self.terminal(self.take("SEMI")))
        if self.current.kind != "SEMI":
            parts.append(self.expression())
        parts.append(self.terminal(self.take("SEMI")))
        if self.current.kind != "RPAREN":
            parts.append(self.assignment())
        parts.append(self.terminal(self.take("RPAREN")))
        parts.append(self.statement())
        return self.node("ForStatement", *parts)

    def expression(self, minimum: int = 0, stop_kinds: set[str] | None = None) -> TreeNode:
        stop_kinds = stop_kinds or set()
        if self.current.kind in {"MINUS", "PLUS", "NOT", "INC", "DEC"}:
            op = self.current; self.i += 1
            left = self.node("UnaryExpression", self.terminal(op), self.expression(8))
        elif self.current.kind == "LPAREN":
            lp = self.take("LPAREN"); inner = self.expression(); rp = self.take("RPAREN")
            left = self.node("ParenthesizedExpression", self.terminal(lp), inner, self.terminal(rp))
        elif self.current.kind in {"IDENTIFIER", "INT_LITERAL", "FLOAT_LITERAL", "CHAR_LITERAL", "STRING_LITERAL", "KW_TRUE", "KW_FALSE"}:
            token = self.current; self.i += 1
            left = self.node("Primary", self.terminal(token))
            if token.kind == "IDENTIFIER" and self.current.kind == "SCOPE":
                scope = self.take("SCOPE")
                qualified = self.take("IDENTIFIER")
                left = self.node("QualifiedName", left, self.terminal(scope), self.terminal(qualified))
            if token.kind == "IDENTIFIER" and self.current.kind in {"INC", "DEC"}:
                left = self.node("PostfixExpression", left, self.terminal(self.current)); self.i += 1
        else:
            raise ParseFailure("Expected a name, literal, unary operator, or parenthesized expression.", self.current, ("IDENTIFIER", "INT_LITERAL", "FLOAT_LITERAL", "STRING_LITERAL", "LPAREN"))
        precedence = {
            "OR": 1, "AND": 2, "EQ": 3, "NEQ": 3,
            "LT": 4, "GT": 4, "LE": 4, "GE": 4,
            "SHL": 5, "SHR": 5, "PLUS": 6, "MINUS": 6,
            "STAR": 7, "SLASH": 7, "PERCENT": 7,
        }
        while self.current.kind in precedence and self.current.kind not in stop_kinds and precedence[self.current.kind] >= minimum:
            op = self.current; level = precedence[op.kind]; self.i += 1
            right = self.expression(level + 1, stop_kinds)
            left = self.node("BinaryExpression", left, self.terminal(op), right)
        return left


def parse(tokens: list[Token]) -> tuple[TreeNode | None, list[Diagnostic]]:
    try:
        return Parser(tokens).parse(), []
    except ParseFailure as error:
        return None, [error.diagnostic]
