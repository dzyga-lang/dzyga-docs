# A project with several files

[Documentation](../../README.md) · previous: [Tests](tests.md)

The project root is the directory with a `Spinfile`:

```
shop/
  Spinfile
  main.dzg
  lib/
    item.dzg
    prices.dzg
  tests/
    item.dzg
```

For now a `Spinfile` can only contain the language version and the list of [environments](config.md#environments):

```
dzyga "0.1"
```

This is the version of the language, not of the command: `dzyga` 0.2.0 also needs `"0.1"` here.

```bash
dzyga run main.dzg   # run
dzyga test           # tests of the whole project
```

- `dzyga` looks for a `Spinfile` from the directory of the file upwards. Without one the file works on its own.
- All `.dzg` files of a project see each other's functions, constants, classes and modules. Nothing needs to be imported, and the order of files does not matter.
- The same name in two files is an error. But `module Shop` can be split over several files, it is one module.
- Only the commands of the file you run are executed. The others can contain declarations, constants and tests.

A complete project: [examples/project](https://github.com/dzyga-lang/dzyga/tree/main/examples/project).

There are no packages yet.
