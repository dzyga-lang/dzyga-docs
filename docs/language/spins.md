# Spins

[Documentation](../../README.md) · previous: [A project with several files](project.md) · next: [Functions in Rust](rust.md)

A spin is a library: a directory with its own `Spinfile`. A program takes it from a directory on the same machine or [from git](#spins-from-git).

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

- `spin "http"` is `module Http`, `spin "http_client"` is `module HttpClient`. The name has small letters, digits and `_`, a letter comes after each `_`. Names of the language are taken: `string`, `json`, `parse_error`.
- The module can be split over several files. Outside of it a file can only have an `extend` without a name, tests and what they need, `use` and calls of macros that make only these. A function, a class or a command there is an error.
- Tests of a spin run in its own directory: `dzyga test`. They are not a part of the program that uses the spin.
- A command such as `puts` in a file of a spin is an error for the program that uses it. Keep a demo in a directory with its own `Spinfile`.

## Which names are visible

- A program sees its own names and the spins from its own `Spinfile`.
- A spin does not see the names of the program.
- A spin can need other spins, they are in its own `Spinfile`. The program does not see them until it names them too: the error says which `spin` to add.
- A program cannot have its own `Http` at the top if one of its spins has this name. Inside of a module it can, and then [`::Http`](objects.md#from-the-top-http) is the spin.

## Macros of a spin

[Macros in the module](macros.md#macros-in-a-module) of a spin are called as `Spec.it "works" do`. After `use Spec` in a file of the program the short name works there too:

```
use Spec

describe Account do
  it "takes money" do
    assert Account.new.balance == 0
  end
end
```

[Decorators](decorators.md#decorators-in-a-module) work the same way: `@Web.get("/")`, and `@get("/")` after `use Web`.

A spin can use macros of another spin, `use` in its files is not visible in the program.

## Only for the spin itself: `internal`

`internal` before `class`, `struct`, `enum`, `mixin`, `module`, `actor`, `type`, `def`, `macro` or `decorator` leaves the name to the spin and its tests:

```ruby
module Http
  mixin Page
    abstract def text : String
  end

  internal class Parser
    include Page

    def text : String
      "parsed"
    end
  end

  def open : Page
    Parser.new
  end
end

puts Http.open.text # => parsed
```

Here everything is in one project, so `Http::Parser` works too. In a program that takes `Http` as a spin it is an error before the start, in a dynamic file too:

```
main.dzg:1:5: `Http::Parser` is `internal`, only the code of spin `http` can use it
```

- Only the name is closed. The program can call public methods of a `Parser` that it got as a `Page`.
- `internal module` closes everything inside of it. This is how to close an `error` or a constant, `internal` does not stand before them. All parts of the module need `internal`.
- An `internal` method of a public class cannot be called from another package, from a subclass too. A subclass cannot have its own method with this name. In a dynamic file the call raises `NoMethodError`.
- Code from a macro belongs to the place of the call: a macro of the spin cannot use `internal` functions and types of the spin in a program.
- `internal macro` and `internal decorator` in a module are for the spin itself, and macros of the spin can use them in `quote` wherever they are called.
- The code of a decorator belongs to the spin that declares it: `around` can use `internal` names of its spin.

What is public in a module cannot name an `internal` type: not in parameters, the result, `raises`, fields, constants, the parent and mixins. The spin itself gets the error:

```ruby
module Http
  internal class Parser
  end

  def open : Parser
    Parser.new
  end
end # error: `Http::Parser` is `internal`, but function `open` is public
```

A public type is needed there, for example a mixin like `Page` above. Declarations outside of modules are not checked, other packages do not see them.

`internal` also cannot stand before a method that is public in the parent or that a public mixin needs, before operators, `to_s` and `hash`.

## One spin for everyone

A spin that several others need is in the program once. These are errors in a `Spinfile`:

- there is no such directory, or it has no `Spinfile`
- spins need each other in a circle: `a` → `b` → `a`
- two directories have the same name of a spin, or one directory has two names

`force: true` in the `Spinfile` of the program settles an argument about one name: everybody gets the spin from this command.

## Several projects in one repository

Two programs and a spin for both of them:

```
shop/
  Spinfile
  Spinfile.lock
  apps/
    billing/
      Spinfile
      billing.dzg
    cli/
      Spinfile
      main.dzg
    web/
      Spinfile
      main.dzg
```

The `Spinfile` in the root names the others:

```
dzyga "0.1"
members "apps/*"
```

`apps/web/Spinfile` names the neighbor like any other spin. Without this line `Billing` is not visible in `web`, even though it is in the next directory:

```
spin "billing", path: "../billing"
```

- `*` is any directory with a `Spinfile`, it stands for a whole name: `"apps/*"`, but not `"app-*"`. There can be several paths: `members "apps/*", "tools/cli"`. A path that finds nothing is an error, and so is a link.
- A project that is not in the list is on its own, even if it is inside of the repository. A member cannot have own `members`.
- Versions of [spins from git](#spins-from-git) are the same for everyone, they are in one `Spinfile.lock` in the root. `dzyga install` in any directory of the repository installs spins for all members, `dzyga add` writes to the `Spinfile` of the directory where you are.
- `dzyga test`, `dzyga check` and `dzyga fmt` in the root go through the root and all members. In the directory of a member they are only about it.
- [Patches](#fix-a-method-of-a-spin) lie in the root too, for example in `patches/`, and every member with this spin gets them.
- `environments`, `allow_dynamic` and `force: true` can only be in the root, they work for everyone.
- `format` from the root works for the members that do not have their own. `dzyga`, `rust`, `config` and `.env` files are own for everyone.
- The spins that the root itself needs are not visible in the members.

## Spins from git

```
dzyga "0.1"
spin "http", "~> 1.2", git: "https://github.com/dzyga-lang/http"
```

```bash
dzyga install                                            # everything from the Spinfile
dzyga install --update                                   # the newest versions that suit
dzyga add money --git https://github.com/dzyga-lang/money   # a new spin
```

- `dzyga install` downloads spins with the installed `git` and writes `Spinfile.lock`: the exact version and the commit of each one. Keep this file in git: with it every machine gets the same files.
- Only `install` and `add` use the network. If something is not installed, the other commands say `run dzyga install`.
- `install` keeps the versions from `Spinfile.lock` while they suit the `Spinfile`. If one does not, only it and the spins that disagree with it change. A tag that was moved to another commit is an error.
- An address starts with `https://`, `ssh://` or `file://`, or looks like `git@github.com:team/http`. A password or a token cannot be in it. Nobody is asked for a password: access has to be set up in `git` before.
- The code of a spin is not run while it is installed. Git hooks, submodules and links do not get into it.
- A spin from git cannot have [functions in Rust](rust.md) yet: building them runs its code. Take such a spin from a directory.
- Downloaded spins are in `~/.cache/dzyga`. `XDG_CACHE_HOME` and `DZYGA_CACHE` change the place. The directory can be deleted, `dzyga install` downloads what is needed.

### Versions

A version is a tag of the repository: `v1.2.0`. Other tags and branches do not count.

| In the `Spinfile` | Which versions |
|---|---|
| nothing | any, the newest one is taken |
| `"1.2.0"` | only this one |
| `"~> 1.2"` | from `1.2.0`, less than `2.0.0` |
| `"~> 1.2.3"` | from `1.2.3`, less than `1.3.0` |
| `">= 1.2, < 1.5"` | both conditions, there are also `>` and `<=` |

`1.3.0-beta` is less than `1.3.0`, and it is taken only if the condition names it: `"1.3.0-beta"` or `"~> 1.3.0-beta"`.

A program has one version of every spin. If two spins do not agree, `dzyga install` tries their older versions, and if that does not help, it shows who asks for what:

```
dzyga: no version of `http` suits everybody:
  `billing` 1.0.0 asks for `~> 1.2`
  `mailer` 1.0.0 asks for `~> 2.0`
versions of `http`: 2.0.0, 1.2.0
`billing` 1.1.0 is out, it asks for `~> 2.0`
```

The program can choose by itself, and then it is up to you to check that everything works:

```
spin "http", "2.0.0", git: "https://github.com/dzyga-lang/http", force: true
```

`force: true` works with `path:` too, for example to try a change in `http` before its release.

### Your own spin in git

A repository is one spin. Next to its `Spinfile` there is a description, `http.spinspec`:

```
name "http"
version "1.2.0"
dzyga "0.1"
license "MIT"
```

The spins that it needs stay in the `Spinfile`. To release a version, write it here and make the tag `v1.2.0` with the same number. `dzyga check` finds mistakes in the description.

### Dynamic spins

Types in files with [`# dynamic`](types.md#dynamic-files) are not checked before the start. `dzyga install` finds such files in spins itself, shows a warning the first time and writes `dynamic yes` to `Spinfile.lock`. `dynamic through mocks` is a spin that needs a dynamic one. Tests of a spin do not count.

To forbid dynamic spins, or all but a few, write in the `Spinfile` of the program:

```
allow_dynamic false, except: ["mocks"]
```

Your own `# dynamic` files are still allowed.

## Fix a method of a spin

A spin has a mistake, and there is no new version yet. `patch` replaces its method, and everyone calls the new one, the code of the spin too:

```
# patches/http_client.dzg
# Does not close the socket after a timeout, fixed in 1.4.0
patch Http::Client, until: "1.4.0"
  private def read_body(socket : Socket) : String raises Timeout
    original
  rescue e : Timeout
    socket.close
    raise e
  end
end
```

`dzyga patch http Http::Client#read_body` makes such a file with the code of the method as it is now. `Http::Client.open` is a `def self.`, and `Http.get` is a function of a module.

- `original` calls the method of the spin with the same arguments and block. `original(1)` and `original() { |x| x + 1 }` give others.
- A [mark](decorators.md#marks) above the method of the spin, such as `@get("/")`, has to be in the patch too: without it `marks` does not find the method.
- The first line of the method, together with `private` and `raises`, stays as it is in the spin. New methods and fields cannot be added.
- Names are looked up as in the code of the spin: `Socket` is `Http::Socket`, `private` and `internal` are visible, and names of your program are not. So a file with patches has nothing else, and all of them are for one spin.
- Methods of classes, structs, actors and mixins and functions of modules can be patched, `rust def` too, in any spin of the program. For a method from a parent or a mixin write the patch of that type. Methods from `extend` and from macros and `def self.new` cannot be patched, and neither can types of the language.
- Only a program can have patches, a spin cannot.

The code of the method is written to `Spinfile.lock`, and the program does not start if the patch may not fit any more:

| The method in the spin | What happens |
|---|---|
| is the same | the patch works. Spaces and comments do not count |
| has changed | an error with the old and the new code. Check the patch, and then `dzyga patch http Http::Client#read_body` remembers the new code |
| the version is already `until` | an error asks to remove the patch |
| is gone or has another name | an error at the patch |

`until` can be left out. For a spin from a directory the version is taken from [its description](#your-own-spin-in-git). If a patch was written by hand, `dzyga install` adds the method to `Spinfile.lock`. `dzyga check` lists all patches.

## Files and settings

- [`File.read!`](macros.md#reading-a-file) in a macro takes a file from the project or the spin where the macro is called.
- `on :staging` in a `config` of a spin is checked by [`environments`](config.md#environments) of the spin, and for [a member of a repository](#several-projects-in-one-repository) by the list from its root.
- `.env` files are taken only from the program.
