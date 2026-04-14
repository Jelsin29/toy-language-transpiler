# SlothLang Transpiler

A toy language transpiler I'm building from scratch to learn how programming languages actually work. SlothLang compiles to runnable Python.

## What I'm learning

How a compiler pipeline is structured: source string → tokens → AST → target code. Turns out the "magic" is just a series of well-defined transformations, each one simple enough to hold in your head.

## Milestone progress

- [x] **1. Lexer** — tokenizes arithmetic expressions with variables (`x = 5 + 3 * y`)
- [ ] **2. Parser** — builds an AST from tokens, handling operator precedence
- [ ] **3. Code generator** — walks the AST and emits valid Python
- [ ] **4. Control flow** — if/else, while loops, function definitions

## Running tests

```bash
make test
# or: python -m pytest -v
```

## Language

Python
