# Theory of Computation Concepts in CodeSentinel

| Concept | Implementation | Application |
|---|---|---|
| Regular languages and finite-state recognition | `backend/app/lexer/automata.py`, `backend/app/lexer/lexer.py` | Explicit identifier and integer DFAs recognize lexical patterns |
| Longest match / token priority | `backend/app/lexer/lexer.py` | Two-character operators (`==`, `!=`, `<=`, `>=`) are chosen before their one-character prefixes |
| Lexemes and tokens | `backend/app/models/tokens.py` | Positioned lexical units passed from lexer to parser |
| Context-free grammar | `docs/MINI_CPP_SPECIFICATION.md` | Defines nested statements and expression structure |
| Recursive descent and lookahead | `backend/app/parser/parser.py` | One-token lookahead selects statement and expression productions |
| Parse tree | `backend/app/models/tokens.py`, `backend/app/parser/parser.py` | Returned tree retains production labels and terminal leaves |
| Unicode code points and character categories | `backend/app/security/scanner.py` | Detects selected control/format and bidi characters; mixed-script heuristic warns conservatively |

The API returns the identifier and integer DFA state tables to the Automaton tab. Unicode scanning uses standard-library Unicode metadata and configured code-point sets, not a complete confusables database. The parser is a CFG-oriented recursive-descent implementation, not an external parsing library.
