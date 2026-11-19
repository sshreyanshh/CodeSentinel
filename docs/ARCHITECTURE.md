# Architecture

```text
React + Monaco -> POST /api/analyze -> source integrity scanner
                                  -> DFA-style lexer -> token stream
                                  -> recursive-descent CFG parser -> tree
                                  -> consolidated JSON report -> results UI
```

`backend/app/lexer/lexer.py` scans characters and performs longest-match operator recognition. `backend/app/security/scanner.py` independently reports configured control/bidi characters and mixed-script identifier warnings. `backend/app/parser/parser.py` consumes positioned lexer tokens and builds a concrete, grammar-oriented tree. `backend/app/pipeline.py` keeps orchestration separate from HTTP. `backend/app/api/main.py` applies request limits and configured CORS. The React app owns only presentation and Monaco coordinate mapping.
