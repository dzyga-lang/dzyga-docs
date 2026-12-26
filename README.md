# Dzyga documentation

Dzyga is a programming language with Ruby-like syntax and strict types. The compiler is written in Rust, and the files have the extension `.dzg`.

```ruby
def greet(name : String, greeting : String = "Hello")
  puts "#{greeting}, #{name}!"
end

greet("Anya")
["Boris", "Vera"].each { |name| greet(name, greeting: "Welcome") }
```

```text
Hello, Anya!
Welcome, Boris!
Welcome, Vera!
```

> The language is at an early stage, the latest version is [0.3.0](CHANGELOG.md). Programs are run by an interpreter, `dzyga build` [compiles](docs/cli.md#dzyga-build) only a part of the language yet: no `Hash`, `rescue` or actors. [Types](docs/language/types.md) are checked before the run, but not everywhere yet. More: [what works now](#what-works-now).

## Installation

- [Installation](docs/install.md): install `dzyga` and run your first program

## Where to start

- [Dzyga in 20 minutes](docs/quickstart.md): a quick tour of the language
- [Dzyga for Ruby programmers](docs/from-ruby.md): what is different and what to write instead of the usual things
- [Example programs](https://github.com/dzyga-lang/dzyga/tree/main/examples): programs and their output

## Language

| Page | What it covers |
|---|---|
| [Basics](docs/language/basics.md) | variables, numbers, strings, conditions, loops |
| [Types](docs/language/types.md) | what is checked before the run, `# dynamic` |
| [Functions, blocks and lambdas](docs/language/functions.md) | `def`, named arguments, `*parts`, `&block`, `->` |
| [Classes, structs and modules](docs/language/objects.md) | `class`, `struct`, fields, inheritance, `lazy`, `module` |
| [`enum` and `in` branches](docs/language/matching.md) | variants with data, `case`, patterns |
| [Mixins](docs/language/mixins.md) | `mixin`, `include`, `abstract def`, a mixin as a type |
| [Extensions](docs/language/extensions.md) | `extend`, `use`, a mixin for another type |
| [Decorators](docs/language/decorators.md) | `@logged`, `decorator`, `around`, `@memoized` |
| [Macros](docs/language/macros.md) | `macro`, `quote`, `$x`, `compile_error` |
| [Types in parentheses](docs/language/generics.md) | `class Stack(T)`, `forall`, what `T` can do |
| [`nil`](docs/language/nil.md) | `T?`, `?.`, `??`, `??=`, calls with `!` |
| [Errors](docs/language/errors.md) | `error`, `raises`, `rescue`, `finally`, `panic`, names of all errors |
| [Actors](docs/language/actors.md) | `actor`, `spawn`, closed fields, copies of data, falls and starting again, `single actor` for the whole program, `supervisor` |
| [Shared tables](docs/language/shared-tables.md) | `shared Sessions : Table(String, User)`: one table for the whole program |
| [Settings and environments](docs/language/config.md) | `config`, `env`, `secret`, `on`, `.env` files, `ENV` |
| [Contracts](docs/language/contracts.md) | `requires`, `ensures`, `invariant`, `old` and `result` |
| [Tests](docs/language/tests.md) | `test`, `describe`, `let`, `assert` |
| [A project with several files](docs/language/project.md) | `Spinfile`, which names are visible |
| [Spins](docs/language/spins.md) | libraries from other directories and from git |
| [Functions in Rust](docs/language/rust.md) | calls of a Rust crate: `rust def` |

## Reference

Built-in types and their methods, one page per type: [the full list](docs/api/README.md).

[`Int`](docs/api/Int.md) ·
[`Float`](docs/api/Float.md) ·
[`String`](docs/api/String.md) ·
[`Array`](docs/api/Array.md) ·
[`Hash`](docs/api/Hash.md) ·
[`Set`](docs/api/Set.md) ·
[`Range`](docs/api/Range.md) ·
[`Enumerable`](docs/api/Enumerable.md) ·
[tuple](docs/api/Tuple.md) ·
[lambda](docs/api/Lambda.md) ·
[`Error`](docs/api/Error.md) ·
[`JSON`](docs/api/JSON.md) ·
[built-in functions](docs/api/functions.md)

## Tools

- [The `dzyga` command](docs/cli.md): `run`, `build`, `test`, `check`, `config`, `doc`, `expand`, `console`
- [VS Code extension](https://github.com/dzyga-lang/dzyga-vscode): highlighting, errors while you type, go to definition, running a file

## What's new

- [Changelog](CHANGELOG.md)

## What works now

| Stage | What it includes | |
|---|---|---|
| 1 | the interpreter: functions, classes, modules, collections, `nil`, errors, tests, projects, the console | works |
| 2 | type checking before running, a speed trial on LLVM, then the LSP | started: types are checked before the run, `dzyga lsp` works in editors, `dzyga build` compiles numbers, strings, structs, classes and arrays |
| 3 | mixins, `Comparable`, `Enumerable`, extensions, decorators, macros, `Json`, `Log` | works |
| 4 | actors and contracts | started: actors, their restarts, shared tables, settings, contracts and `parallel_map` in the interpreter, the caller always waits for the answer |
| 5 | machine code for the whole language, `spin` packages, a formatter | not yet |

If something does not exist yet, `dzyga` usually answers `not supported yet: …`.

## For developers of the language

- [dzyga](https://github.com/dzyga-lang/dzyga): the compiler

## How this documentation works

The pages are written in Markdown, and `build.py` builds the site from them. After a push to `main`, GitHub Actions publishes it.

```bash
pip install -r requirements.txt
python3 build.py                # the site, in the _site directory
python3 check.py path/to/dzyga  # run all the examples and check the links
```

A new page has to be added to `GROUPS` in `build.py`.
