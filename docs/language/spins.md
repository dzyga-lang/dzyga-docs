# Spins

[Documentation](../../README.md) · previous: [A project with several files](project.md) · next: [Functions in Rust](rust.md)

A spin is a library: a directory with its own `Spinfile`. For now a spin is taken only from a directory on the same machine, there are no versions and no downloads yet.

```
code/
  shop/
    Spinfile
    main.dzg
  http/
    Spinfile
    http.dzg
```

`Spinfile` of the program names the spin and the way to it from this `Spinfile`:

```
dzyga "0.1"
spin "http", path: "../http"
```

The code of the spin is in one module with the same name:

```ruby
module Http
  class Client
    host : String

    def get(path : String) : String
      "GET #{host}#{path}"
    end
  end
end

puts Http::Client.new(host: "dzyga.dev").get("/") # => GET dzyga.dev/
```

The program uses `Http` as if it was its own, nothing needs to be imported. The commands `run`, `test`, `check`, `build`, `console`, `doc`, `config`, `expand` and `lsp` know spins, and `dzyga run --watch` watches their files too.

A complete project: [programs/shop](https://github.com/dzyga-lang/dzyga/tree/main/programs/shop).

## Writing a spin

- `spin "http"` is `module Http`, `spin "http_client"` is `module HttpClient`. The name has small letters, digits and `_`, a letter comes after each `_`. Names of the language, such as `string`, are taken.
- The module can be split over several files. Outside of it a file can only have an `extend` without a name, tests and what they need. A function, a class or a command there is an error.
- Tests of a spin run in its own directory: `dzyga test`. They are not a part of the program that uses the spin.
- A command such as `puts` in a file of a spin is an error for the program that uses it. Keep a demo in a directory with its own `Spinfile`.

## Which names are visible

- A program sees its own names and the spins from its own `Spinfile`.
- A spin does not see the names of the program.
- A spin can need other spins, they are in its own `Spinfile`. The program does not see them until it names them too: the error says which `spin` to add.
- A program cannot have its own `Http` at the top if one of its spins has this name. Inside of a module it can, and then [`::Http`](objects.md#from-the-top-http) is the spin.

## One spin for everyone

A spin that several others need is in the program once. These are errors in a `Spinfile`:

- there is no such directory, or it has no `Spinfile`
- spins need each other in a circle: `a` → `b` → `a`
- two directories have the same name of a spin, or one directory has two names

## Files and settings

- [`File.read!`](macros.md#reading-a-file) in a macro takes a file from the project or the spin where the macro is called.
- `on :staging` in a `config` of a spin is checked by [`environments`](config.md#environments) of the spin.
- `.env` files are taken only from the program.
