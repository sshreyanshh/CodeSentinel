# What the Mini Compiler Checks

CodeSentinel checks whether source matches the supported Mini-C++ grammar in [MINI_CPP_SPECIFICATION.md](MINI_CPP_SPECIFICATION.md). It returns positioned lexical errors, a syntax result, and a parse tree only when parsing succeeds. It does **not** compile or run the source.

## Accepted syntax

| Area | Supported forms |
|---|---|
| Program | One `int main()` or `int main(void)` function; optional supported headers and `using namespace std;` |
| Headers | `#include <iostream>`, `#include <string>`, `#include <bits/stdc++.h>` (also quote form for the first two) |
| Types and variables | `int`, `float`, `double`, `char`, `bool`, `string`/`std::string`, `long`, `short`, `signed`, `unsigned`; initialization and comma-separated declarations |
| Assignment | `=`, `+=`, `-=`, `*=`, `/=`, `%=`; identifier `++` and `--` |
| Values | ASCII identifiers, integer/decimal literals, character/string literals, `true`, `false` |
| Expressions | Parentheses, unary `! + - ++ --`, `* / %`, `+ -`, `<< >>`, comparisons, equality, `&&`, `||`; standard precedence and left associativity for binary operators |
| Console I/O | `cout << value << ...;`, `cin >> name >> ...;`, optional `std::` qualification, `endl`/`std::endl` |
| Control flow | `if`/`else`, `while`, `do`/`while`, `for`, nested blocks, empty statements, `break`, `continue` |
| Return and comments | `return;`, `return expression;`, `//` and `/* ... */` comments |

## Diagnostics and validity

- Invalid characters, malformed literals, and unsupported preprocessor directives are lexical errors.
- Parsing runs only when there are no lexical errors. In that case `syntax_valid` is `true` or `false`; otherwise it is `null` and syntax status is `skipped`.
- Parse errors include the source position and expected token when the parser can identify one.
- A parse tree is returned only for valid syntax.
- Unicode integrity findings are warnings. They are not proof of malicious intent and do not independently make syntax invalid.

## Checks not performed

CodeSentinel does not check variable declarations or scope, inferred/declared type compatibility, whether standard headers match used names, whether break/continue are inside a loop, runtime behavior, compiler/linker errors, or full C++ semantics. It does not support user functions, parameters, classes, arrays, pointers/references, templates, arbitrary function calls, C-style I/O, or the full preprocessor. See the language specification for the complete current boundary.

## Example accepted by the analyzer

```cpp
#include <iostream>
using namespace std;

int main() {
    int x = 0;
    cin >> x;
    for (int i = 0; i < 3; i++) {
        if (x > i) cout << "value: " << x << endl;
        else cout << i << '\n';
    }
    return 0;
}
```
