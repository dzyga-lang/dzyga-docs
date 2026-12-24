# The `dzyga` command

| Command | What it does |
|---|---|
| [`dzyga run file.dzg`](#dzyga-run) | runs a program |
| [`dzyga run --watch file.dzg`](#dzyga-run---watch) | runs it again after every change |
| [`dzyga test`](#dzyga-test) | runs tests |
| [`dzyga console`](#dzyga-console) | runs code line by line |
| `dzyga --version`, `-V` | shows the version |
| `dzyga --help`, `-h` | shows the help |

## `dzyga run`

```bash
dzyga run file.dzg args
```

The program gets everything after the file name in [`ARGS`](api/functions.md#args--arraystring).

| Exit code | When |
|---|---|
| 0 | the program reached the end |
| 1 | an error in the program, an uncaught error or a `panic` |
| 2 | the command was called incorrectly |
| your own | the program called [`exit code`](api/functions.md#exitcode--0) |

If there is a `Spinfile` next to the file or above it, the program sees the other files of the [project](language/project.md).

## `dzyga run --watch`

```bash
dzyga run --watch file.dzg args
```

- Watches the `Spinfile` and all `.dzg` files of the project, or just the one file if there is no `Spinfile`.
- If a change has an error, the error is shown and the old program keeps running.
- When the program ends, it waits for the next change.
- `--watch` goes before the file name. After the name it is an argument of the program.
- To stop: Ctrl+C.

## `dzyga test`

```bash
dzyga test file.dzg   # tests from one file
dzyga test            # tests of the whole project, from any of its directories
```

The exit code is 0 if all tests passed and 1 if at least one failed. Tests run in parallel, each one has 10 seconds. How to write them: [Tests](language/tests.md).

## `dzyga console`

```
dzyga 1> def twice(x : Int) : Int
dzyga 1*   x * 2
dzyga 1* end
dzyga 2> twice(4)
=> 8
```

- `*` in the prompt means that the input is not finished yet. Ctrl+D cancels it.
- A function, class or constant can be declared again.
- In a project directory all project names are visible, but the commands in its files are not executed.
- To leave: `exit`, Ctrl+D on an empty prompt, or Ctrl+C.
- There are no arrow keys or history yet. You get them with `rlwrap` if it is installed: `rlwrap dzyga console`.
