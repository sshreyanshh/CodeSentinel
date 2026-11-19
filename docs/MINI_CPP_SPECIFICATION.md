# Mini-C++ Supported Subset

CodeSentinel accepts common beginner C++ programs, with a deliberately limited grammar. It checks lexical validity, syntax against the grammar below, and selected source-integrity warnings. It does not compile or execute code and does not implement all of C++.

## Program structure and declarations

A program is one `int main()` (or `int main(void)`) function, optionally preceded by supported `#include` directives and `using namespace std;`. Supported headers are `iostream`, `string`, and `bits/stdc++.h`. Blocks may contain declarations, assignments, stream I/O, control flow, jumps, returns, empty statements, and nested blocks.

Variable types: `int`, `float`, `double`, `char`, `bool`, `string`, `long`, `short`, `signed`, and `unsigned` (including common two-keyword combinations such as `long long` and `unsigned int`). Declarations may initialize variables and declare comma-separated names.
`std::string` is also accepted as a type.

## Input/output

The parser accepts `cout << expression << ...;` and `cin >> identifier >> ...;`, with optional `std::` qualification. `endl` and `std::endl` are accepted as output expressions. String and character literals support common escaped characters. I/O syntax is parsed; the analyzer does not execute the program.

## Statements and operators

- Assignments: `=`, `+=`, `-=`, `*=`, `/=`, `%=`; prefix/postfix `++` and `--` on a simple identifier.
- Arithmetic: unary `+`/`-`, `*`, `/`, `%`, `+`, `-`.
- Comparisons: `<`, `>`, `<=`, `>=`, `==`, `!=`.
- Logical: `!`, `&&`, `||`.
- Shift: `<<`, `>>` in expressions; also used for stream insertion/extraction.
- Control flow: `if`/`else`, `while`, `do`/`while`, and `for` (including the usual declaration/condition/increment form).
- Other statements: nested blocks, empty statements (`;`), `return` with optional expression, `break`, and `continue`.

Identifiers are ASCII letters or `_` followed by ASCII letters, digits, or `_`. Integer and decimal floating-point literals are supported. `//` and `/* ... */` comments are recognized.

## Grammar outline (EBNF)

```text
program       = { include }, [ "using namespace std;" ], "int main(", ["void"], ")", block, EOF ;
include       = "#include <iostream>" | "#include <string>" | "#include <bits/stdc++.h>" ;
block         = "{", { statement }, "}" ;
statement     = declaration | assignment, ";" | output | input | if | while | do_while
              | for | return | jump | block | ";" ;
declaration   = type, declarator, { ",", declarator }, ";" ;
type          = "int" | "float" | "double" | "char" | "bool" | "string" | "std::string" | ... ;
declarator    = identifier, [ "=", expression ] ;
assignment    = identifier, assignment_operator, expression | identifier, ("++" | "--") | ("++" | "--"), identifier ;
output        = ["std::"], "cout", { "<<", expression }, ";" ;
input         = ["std::"], "cin", { ">>", identifier }, ";" ;
if            = "if", "(", expression, ")", statement, ["else", statement] ;
while         = "while", "(", expression, ")", statement ;
do_while      = "do", statement, "while", "(", expression, ")", ";" ;
for           = "for", "(", [declaration | assignment], ";", [expression], ";", [assignment], ")", statement ;
return        = "return", [expression], ";" ;
jump          = ("break" | "continue"), ";" ;
expression    = logical_or ;
logical_or    = logical_and, { "||", logical_and } ;
logical_and   = equality, { "&&", equality } ;
equality      = comparison, { ("==" | "!="), comparison } ;
comparison    = shift, { ("<" | ">" | "<=" | ">="), shift } ;
shift         = sum, { ("<<" | ">>"), sum } ;
sum           = product, { ("+" | "-"), product } ;
product       = unary, { ("*" | "/" | "%"), unary } ;
unary         = ("!" | "+" | "-" | "++" | "--"), unary | primary, ["++" | "--"] ;
primary       = identifier | integer | float | character | string | "true" | "false"
              | identifier, "::", identifier | "(", expression, ")" ;
```

The implementation is recursive descent with precedence climbing. Binary operators are left-associative; precedence follows the expression tiers above. `else` binds to the nearest unmatched `if`.

## Limitations

This is syntax checking, not type checking, name resolution, linking, or execution. It does not validate that variables were declared, operations have compatible types, a header is actually included before use, or `break`/`continue` occur inside loops. It does not support user-defined functions, parameters other than `void` in `main`, classes, arrays, pointers/references, templates, namespaces beyond `std::` streams and `string`, arbitrary function calls, ternary expressions, bitwise operators, C-style `printf`/`scanf`, `switch`, exceptions, or the full preprocessor. Unicode warnings are separate from syntax validity.
