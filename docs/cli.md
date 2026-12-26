# The `dzyga` command

| Command | What it does |
|---|---|
| [`dzyga run file.dzg`](#dzyga-run) | runs a program |
| [`dzyga run --watch file.dzg`](#dzyga-run---watch) | puts every change into the running program or runs it again |
| [`dzyga build file.dzg`](#dzyga-build) | compiles a program with numbers, strings, structs, classes, `enum`s, arrays and blocks into machine code |
| [`dzyga test`](#dzyga-test) | runs tests |
| [`dzyga check`](#dzyga-check) | looks for errors without running the program |
| [`dzyga fmt`](#dzyga-fmt) | writes the code in one style |
| [`dzyga config`](#dzyga-config) | shows the settings of a program and where they are from |
| [`dzyga doc`](#dzyga-doc) | shows the description of a name from the project |
| [`dzyga doc --html`](#dzyga-doc---html) | makes a site about the whole project |
| [`dzyga doc --json`](#dzyga-doc---json) | prints the same as JSON |
| [`dzyga expand file.dzg`](#dzyga-expand) | shows the code after macros |
| [`dzyga console`](#dzyga-console) | runs code line by line |
| [`dzyga install`](#dzyga-install) | downloads the spins of the project |
| [`dzyga add`](#dzyga-add) | adds a spin to the project |
| [`dzyga patch`](#dzyga-patch) | starts a fix of a method of a spin |
| [`dzyga lsp`](#dzyga-lsp) | a language server for editors |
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
| 1 | an error in the program or an error that nobody caught |
| 2 | the command was called incorrectly |
| your own | the program called [`exit code`](api/functions.md#exitcode--0) |
| 130, 143 | Ctrl+C and SIGTERM. A program with actors [stops them first](language/actors.md#the-end-on_stop) |

If there is a `Spinfile` next to the file or above it, the program sees the other files of the [project](language/project.md).

To stop the program in the middle and look at its variables, write [`debugger`](api/functions.md#debugger) in the code.

## `dzyga run --watch`

```bash
dzyga run --watch file.dzg args
```

- Watches the `Spinfile` and all `.dzg` files of the project, or just the one file if there is no `Spinfile`. Files that [macros](language/macros.md#reading-a-file) read and [`.env` files](language/config.md#where-a-value-comes-from) are watched too.
- If only the bodies of methods have changed, the program goes on with the new code and keeps its variables and objects: `dzyga: changed lib/a.dzg, reloaded`. After other changes it runs again: `dzyga: changed lib/a.dzg, restarting`.
- If a change has an error, the error is shown and the old program keeps running.
- When the program ends, it waits for the next change.
- `--watch` goes before the file name. After the name it is an argument of the program.
- To stop: Ctrl+C.

| What has changed | What happens |
|---|---|
| the body of a function or a method | the next call runs the new code |
| a new function, method or type | it is added |
| fields of an actor | actors of this type start again with the values from `spawn`, then `on_start` runs |
| tests | nothing, the program goes on |
| commands of the file you run, constants, `shared`, settings, `supervisor Root`, `Spinfile`, `.env` | the program runs again |
| the body of [`on_error`](language/errors.md#errors-that-nobody-caught-on_error) | the next error gets the new code. A new or a removed `on_error` runs the program again |
| fields of a `class` or a `struct`, a parent, `invariant`, a mixin, an `enum`, a macro | the program runs again |
| [marks](language/decorators.md#marks) in a class that is already there: a new or a removed line with `@`, its arguments, the order, `mark` of the decorator, an heir that now overrides a marked method | the program runs again |
| parameters, the result or `raises` of a function, a removed or renamed one | the program runs again |

- A call that has already started ends with the old code, and so does a message of an actor. A lambda keeps the code it was made from. So the body of a long loop is better in its own function.
- `lazy` and `@memoized` of a changed class are computed again. A value written to a `lazy` field stays.
- The state could come from the old code. To start from the beginning, save the file without changes.
- The program also runs again if it has a `debugger`, if a change touches your own `hash` or `==`, and if an actor with new fields is busy for more than a second.
- On Windows the program always runs again.

## `dzyga build`

```bash
dzyga build numbers.dzg          # makes ./numbers
dzyga build -o fib numbers.dzg   # makes ./fib
dzyga build --only-requires numbers.dzg   # without `ensures` and `invariant`
```

Makes an executable file. It runs without `dzyga` and works the same as in `dzyga run`: the same output, the same errors and exit code. `rescue` cannot be compiled yet.

You need `clang` 15 or newer: `xcode-select --install` on macOS, the package `clang` on Linux. To use another one, write its path in `DZYGA_CLANG`.

`--only-requires` is for code where checks cost too much: the program checks `requires`, but not `ensures` and `invariant`, see [Contracts](language/contracts.md#only-requires). Options go before the file name.

This is the first part of the compiler. For now it understands:

- `Int`, `Float` and `Bool` with all their operators, `to_f`, `to_i`, `floor`, `round` and `abs`;
- [strings](#strings-and-memory) with all their methods except `hash`, and `#{}`;
- functions, the type of every parameter must be written;
- `if`, `unless`, `?:`, `while`, `for` over a range, `break`, `next`, `return`;
- [`enum`, `case` and `in` branches](language/matching.md#in-a-compiled-program), tuples, symbols and ranges as values;
- `puts`, `panic`, `to_s` of all these values;
- `struct` with fields of these types, `enum`s, tuples, symbols, ranges, arrays, other such structs and their `T?`: `new`, default values, methods, `def self.`, `with`, operators, `==`, printing and your own `to_s`. `hash` and your own setters are not supported yet;
- [classes](#classes): fields, methods, inheritance and `super`, your own `new`, `invariant`, types in parentheses;
- methods from [`extend`](language/extensions.md) for these types, without `include`;
- [`T?` and `nil`](language/nil.md#in-a-compiled-program) for all these types: `?.`, `??`, `??=` and checks;
- [`forall`, a `struct` and an `enum` with types in parentheses](language/generics.md#in-a-compiled-program) for the same types;
- [contracts](language/contracts.md#in-a-compiled-program): `requires` and `ensures` with `old` and `result`, `invariant`;
- constants with values of these types and `nil`, but not with objects of classes, only in the file you run;
- arrays of these types and their `T?`, also inside each other: `[1, 2]`, `[]`, `[0, *items]`, reading and writing by index, slices, `<<`, `==`, `size`, `empty?`, `join`, `for`, `first, *rest = items`, `*parts` and printing;
- [blocks](language/functions.md#in-a-compiled-program): own functions with `&block`, `loop`, `break`, `next` and `return` from a block, `map`, `select`, `sort` and other methods of arrays and ranges.

For anything else the answer is `not supported yet`.

Types are checked first, with the same errors as in `dzyga run`. `not supported yet` is only about the code the program can reach: a function nobody calls does not get in the way.

Changing a copy of a struct is also an error here: `make_point().x = 5`. In `dzyga run` it is a `NoMethodError`.

### Arrays and `borrow`

A parameter with an array says what the function does with it: `borrow` only reads, `borrow mut` also changes.

```ruby
def fill(items : borrow mut Array(Int), count : Int)
  for n in 1..count
    items << n * n
  end
end

def largest(items : borrow Array(Int)) : Int
  best = items[0]
  for n in items
    best = n if n > best
  end
  best
end

squares : Array(Int) = []
fill(squares, 4)
largest(squares)  # => 16
```

A function cannot change an array it only reads, keep it, or get the same array twice if it changes it. `run`, `test`, `check` and `build` report the same errors, see [Borrowed arrays](language/types.md#borrowed-arrays).

`borrow` with a `struct`, a `Hash` or a `Set` works in `dzyga run`, here it is `not supported yet`.

### Arrays with several names

A second name, a field, a constant, another array, a parameter without `borrow` and the result of a function all keep the same array, as in `dzyga run`:

```ruby
struct Bag
  items : Array(Int)
end

items = [3, 1, 2]
bag = Bag.new(items: items)
bag.items << 4
items  # => [3, 1, 2, 4]
```

An array with one owner is the fastest: it is freed as soon as its variable goes away or gets another array. An array that somebody else can keep goes to the garbage collector, together with [strings](#strings-and-memory). `borrow` does not count as an owner, so for code that runs often write it in parameters.

`not supported yet`:

- `partition`, `group_by`, `sort_in_place`, `hash` and your own methods from `extend Array`;
- `*items` in a call, if its elements can get into ordinary parameters: `add(*items)`. For `*parts` of a function and in `puts` it works;
- `puts(*items, x)` with values of different types.

### Classes

An object works as in `dzyga run`: all names see one object, and a method is chosen by the class that `new` was called for.

```ruby
class Shape
  name : String

  def area : Float
    0.0
  end
end

class Square < Shape
  side : Float

  def area : Float
    side * side
  end
end

shape : Shape = Square.new(name: "square", side: 1.5)
shape.area  # => 2.25
```

The compiler knows all the classes of the program. If no subclass changes a method, the call is direct, as with a function. Otherwise the program looks at the class of the object first.

Memory of objects that nobody needs is used again, even if two objects keep each other.

`not supported yet`:

- `include` and `@memoized`;
- `hash` of an object;
- a call with a block, if a subclass changes the method or the class has an `invariant`.

### Strings and memory

You do not free strings. When the program has made enough new ones, a garbage collector finds the strings, arrays and objects that nothing can reach any more, and their memory is used again. So this loop does not need more memory when it runs longer:

```ruby
size = 0
for i in 0...100_000
  text = "item #{i}"
  size += text.size
end
```

A program that only prints strings, `puts "x = #{x}"`, has no collector and makes no strings at all.

### Limits

A function that calls itself can use up to 48 KB for its variables, all the others 16 MB together. If they need more, the program does not compile.

## `dzyga test`

```bash
dzyga test file.dzg   # tests from one file
dzyga test            # tests of the whole project, from any of its directories
dzyga test --tag db   # only tests with this tag
dzyga test --skip slow file.dzg   # all tests without this tag
dzyga test --seed 7   # other random arguments for contracts
```

The exit code is 0 if all tests passed and 1 if at least one failed. Tests run in parallel, each one has 10 seconds if it does not have [its own time](language/tests.md#tags-time-and-serial). `--tag` and `--skip` go before the file name and can be repeated: a test needs one of the `--tag` names and none of the `--skip` ones. A tag that no test has is an error. How to write them: [Tests](language/tests.md).

In the root of [a repository with several projects](language/spins.md#several-projects-in-one-repository) `dzyga test` runs the tests of all of them, with one report. If one project has an error, no tests run.

It also looks for arguments that break [contracts](language/contracts.md#random-tests) of your functions. They have no tags, so with `--tag` this is not done. `--seed` takes a whole number from 0 and goes before the file name too.

## `dzyga check`

```bash
dzyga check file.dzg   # one file, or its whole project
dzyga check            # the whole project, from any of its directories
```

Finds the same errors as `dzyga run`, in names and in [types](language/types.md), but runs nothing. Tests are checked too. The exit code is 0 if there are no errors and 1 if there are. In the root of [a repository with several projects](language/spins.md#several-projects-in-one-repository) all of them are checked.

Only one file of a project can have commands when it runs. So `dzyga check main.dzg`, like `dzyga run main.dzg`, shows an error at a command in another file. A file without commands and `dzyga check` without a file do not look at this.

If everything is fine, it lists all calls of names with `!` outside tests. By custom these are the places that raise an [error in the code](language/errors.md#errors-in-the-code) if there is no value:

```
shop.dzg:12:9: first!
shop.dzg:40:17: to_i!
```

After them are all [patches](language/spins.md#fix-a-method-of-a-spin) of the project, to see what to remove one day:

```
patches/http_client.dzg:3:3: patch Http::Client#read_body, until 1.4.0
```

### `dzyga check --docs`

```bash
dzyga check --docs file.dzg   # remarks about one file
dzyga check --docs            # about the whole project
```

Lists declarations without a comment above and names in square brackets that do not exist. The exit code is 1 if there is at least one line:

```
lib/shop.dzg:3: Shop::Cart has no description
lib/shop.dzg:9: no Shop::Cart.totl
```

- Fields, enum variants, constants, `private` and `internal` do not need a description. `to_s`, `==`, `hash`, `<=>` and code from macros do not need it either
- A method that replaces a described one from a parent or a mixin is fine without its own text
- `[Cart.total]` in a comment is a link: it must name something open in the project. Links with an address in parentheses, code and names of built-in types are not checked

## `dzyga fmt`

```bash
dzyga fmt                   # the whole project together with its Spinfile
dzyga fmt main.dzg lib      # only these files and folders
dzyga fmt --check           # change nothing, only name the files that would change
```

Writes the code again in one style and prints the names of the files that changed:

```
# before                      # after
def total( prices )           def total(prices)
sum=0                           sum = 0
  prices.each{|p| sum+=p}       prices.each { |p| sum += p }
sum                             sum
end                           end
```

- Only indents, spaces and empty lines change. Line breaks stay where you put them, and so do comments and the text of strings
- The code means the same. The command compares it before and after, and if there is any doubt, it leaves the file as it was and says so
- A type has a space on both sides of its colon, `def find(id:Int)` becomes `def find(id : Int)`. Names of arguments stay as they are: `find(id: 1)`
- Columns that you aligned with spaces, like `then` in branches or comments at the ends of lines, stay aligned
- A file with an error in the syntax is not changed, the others are
- In the root of [a repository with several projects](language/spins.md#several-projects-in-one-repository) `dzyga fmt` formats all of them

| Exit code | When |
|---|---|
| 0 | all files are in the style now |
| 1 | a file could not be read, parsed or written. With `--check` also if some file would change |
| 2 | the command itself is written wrong |

### Style

The style is in the `Spinfile` of the project. A file outside a project has the usual one:

```
format do
  indent 4
  hash_spaces true
end
```

| Setting | Usual value | Values | What it does |
|---|---|---|---|
| `indent` | `2` | from 1 to 8 | spaces in one step of the indent |
| `indent_branches` | `true` | `true`, `false` | `in` is one step deeper than its `case`. With `false` they are under each other |
| `max_blank_lines` | `1` | from 1 to 8 | how many empty lines in a row stay |
| `hash_spaces` | `false` | `true`, `false` | `{"a" => 1}`, and with `true` it is `{ "a" => 1 }` |
| `align_columns` | `true` | `true`, `false` | aligned columns stay. With `false` one space is left, and two before a comment |

A mistake in a setting is an error in the `Spinfile`, so other commands do not start either:

```
Spinfile:3:3: `format` has no setting `indnt`, maybe you meant `indent`
```

## `dzyga config`

```bash
dzyga config --env staging
```

```text
environment: staging
App.url = "db" (URL from the system)
App.log_level = debug (LOG_LEVEL from .env.staging)
App.page_size = 5 (on :staging)
App.per_hour = 100 (default)
App.api_key = [hidden] (API_KEY from the system)
```

- Shows all [settings](language/config.md) of the project, or of one file: `dzyga config main.dzg`. The program does not run.
- `--env` is stronger than `DZYGA_ENV`. Without both it is `development`.
- The names of variables are full, with `prefix:`. Secrets are hidden.
- If a value is missing or wrong, the error is the same as at the start of the program, and the exit code is 1.

## `dzyga doc`

```bash
dzyga doc Account.withdraw   # a method
dzyga doc Account            # a type or a module with everything open in it
dzyga doc LIMIT              # a constant, a function, a macro or a decorator
```

Prints the comment above the declaration. It works from any directory of the project and runs nothing:

```
Account.withdraw(sum : Int) : Int

Takes money from the account.

Errors:   NotEnoughMoney
Example:  acc.withdraw(80)  # => 20
File:     account.dzg:12
```

- Examples are the ones that [`dzyga test` runs](language/tests.md#examples-in-comments)
- A method of a parent or a mixin is found too, `Admin.name` can show `User.name`
- `private` is not shown. Write `internal` before `def`, `class`, `struct`, `module`, `mixin` or `enum` to hide something that is not `private`. [Other spins](language/spins.md#only-for-the-spin-itself-internal) do not see it either
- An error in another file does not get in the way, it goes to the error stream
- There are no descriptions of built-in types yet

### `dzyga doc --html`

```bash
dzyga doc --html               # to the folder doc in the project root
dzyga doc --html -o out/site   # to another folder
```

Makes a site about everything open in the project and prints the path to its first page. Open `index.html` from the disk: the site needs no server and loads nothing from the network.

- Every type and module has its own page. Functions, constants, macros and decorators from files are on `index.html`
- Next to a method there are its description, examples, errors, conditions from [contracts](language/contracts.md), the file and the line
- Methods from [`extend Int`](language/extensions.md) are on the page `Int`
- Descriptions are Markdown. `[Account.deposit]` becomes a link, tags are shown as text, a picture becomes a link to it
- A name with square brackets, like `Money.[]`, does not become a link
- Only addresses with `http`, `https` and `mailto` are links. A link to a file of the project stays text
- Pages of removed types are deleted. Other files in the folder stay as they are, and if one of them has the name of a page, nothing is written
- If a file of the project has an error, the site is not written, the exit code is 1

### `dzyga doc --json`

```bash
dzyga doc --json
dzyga doc --json | jq '.declarations[] | select(.kind == "class") | .name'
```

Prints everything open in the project for editors, agents and scripts. Each declaration is on its own line, in the order of files and lines:

```json
{"format":1,"declarations":[
{"name":"Account.withdraw","kind":"method","in":"Account","signature":"Account.withdraw(sum : Int) : Int","text":"Takes money.","examples":["acc.withdraw(80)  # => 20"],"raises":["NotEnoughMoney"],"requires":["sum > 0"],"ensures":[],"invariant":[],"includes":[],"abstract":false,"use":null,"file":"account.dzg","line":12}
]}
```

| Field | What is in it |
|---|---|
| `name` | the full name, `User.self.find` for `def self.find` |
| `kind` | `class`, `struct`, `error`, `mixin`, `actor`, `enum`, `module`, `function`, `method`, `field`, `variant`, `constant`, `macro` or `decorator` |
| `in` | the type or the module around, `null` directly in a file |
| `signature` | the first line of `dzyga doc` |
| `text` | the description without examples, in Markdown. Empty if there is none |
| `examples` | the code of each example |
| `raises`, `requires`, `ensures`, `invariant`, `includes` | what is written in the code after these words, `includes` are mixins |
| `abstract` | `true` for `abstract def` |
| `use` | `TimeUnits` for a method from `extend Int as TimeUnits`, otherwise `null` |
| `file`, `line` | the path from the project root and the line |

- All fields are always there. A module from two files has two lines
- `format` gets a new number when a field disappears or changes its meaning. New fields can appear without it
- If a file of the project has an error, the rest is still printed, the error goes to the error stream, and the exit code is 1

## `dzyga expand`

```bash
dzyga expand file.dzg
```

Prints the file with the code that [macros](language/macros.md) have made in place of their calls. The program does not run.

```
macro twice(x)
  quote
    $x * 2
  end
end

y = twice(1 + 2)
```

```
y = (1 + 2) * 2
```

It is for reading, not for running: variables of a macro keep their names from `quote`, though in the program they never mix with yours. A name that `quote` takes from its module is printed in full: `::Money.format(500)`.

## `dzyga console`

```
dzyga 1> def twice(x : Int) : Int
  x * 2
end
dzyga 2> twice(4)
=> 8
```

The console waits until the input is finished, indents new lines itself and colors the code.

| Keys | What they do |
|---|---|
| Up, Down | earlier inputs, and lines inside an input of several lines |
| Ctrl+R | search in the earlier inputs |
| Tab | completes a name, a method after a dot or a name after `doc`. If there are several, the second Tab shows them |
| Ctrl+C | cancels what is typed or stops the input that is running, variables stay. If it does not stop, the second one closes the console with the code 130 |
| Ctrl+D | closes the console on an empty prompt |

- The last 1000 inputs are kept in `~/.dzyga_history`, one file for all projects. Do not type passwords into the code: they get there too. What you answer to `gets` does not.
- `use Spec` works for all inputs after it.
- Tab runs nothing. If there is a macro or an error to the left of the dot, it offers nothing.
- If `NO_COLOR` is set, there are no colors.
- A function, class or constant can be declared again.
- In a project directory all project names are visible, but the commands in its files are not executed.
- `doc Account.withdraw` shows the same as [`dzyga doc`](#dzyga-doc). A comment entered right before a declaration becomes its description.
- A function with [`debugger`](api/functions.md#debugger) stops here too, Ctrl+D then goes on with it.
- To leave: `exit` or Ctrl+D on an empty prompt.
- In a simple terminal (`TERM=dumb`) these keys and colors do not work. There `*` in the prompt means that the input is not finished yet, Ctrl+D cancels it, and Ctrl+C closes the console.

## `dzyga install`

```bash
dzyga install                # what the Spinfile names
dzyga install --update       # new versions of everything
dzyga install --update http  # only of these spins
```

- Downloads [spins from git](language/spins.md#spins-from-git) and writes their exact versions to `Spinfile.lock`. `git` must be installed.
- Prints what has changed: `http 1.4.0 → 1.5.0`.
- `--update http` leaves the other spins as they are, so it takes the newest `http` that suits them.
- If something is wrong, `Spinfile.lock` stays as it was, and the exit code is 1.
- Adds the code of methods with a new [`patch`](language/spins.md#fix-a-method-of-a-spin) and removes what has no patch any more. The code of a method that has changed stays old: only [`dzyga patch`](#dzyga-patch) accepts it.
- In [a repository with several projects](language/spins.md#several-projects-in-one-repository) it works for all of them from any directory.

## `dzyga add`

```bash
dzyga add http --git https://github.com/dzyga-lang/http
dzyga add http "~> 1.2" --git https://github.com/dzyga-lang/http
```

Writes a `spin` to the `Spinfile` and installs it. Without a version takes the newest one that suits the other spins: for `1.4.2` it writes `"~> 1.4"`, and for `0.4.2` it writes `"~> 0.4.2"`. If the spin cannot be installed, the `Spinfile` does not change.

## `dzyga patch`

```bash
dzyga patch http Http::Client#read_body   # a method of an object
dzyga patch http Http::Client.open        # `def self.open`
dzyga patch http Http.get                 # a function of a module
```

Writes [a patch](language/spins.md#fix-a-method-of-a-spin) with the current code of the method to `patches/http_client.dzg`, and the code itself to `Spinfile.lock`. If the method already has a patch, the file stays as it is, and only `Spinfile.lock` gets the new code: this is how to say that the patch fits the new version of the spin. Does not use the network.

## `dzyga lsp`

A [language server](https://microsoft.github.io/language-server-protocol/): an editor starts it and talks to it through stdin and stdout. How to set it up: [Installation](install.md#editor).

- Errors and warnings of [`dzyga check`](#dzyga-check) while you type, for the text in the editor. In a [project](language/project.md) all its files are checked, a file without a `Spinfile` is checked alone
- Go to definition by types: `user.name` leads to the field of `User`, also from a parent, a mixin or another file
- Hover: the type of a variable, the header of a method, its errors and the comment above it
- Formatting, the same as [`dzyga fmt`](#dzyga-fmt). The style is from the `Spinfile`, not from the settings of the editor

While there is an error in the syntax, definitions and hover come from the last text without one. If the server does not know the answer, it gives nothing and does not guess.

The program does not run, but its macros do, as in `dzyga check`. A macro that works for more than 5 seconds is stopped with an error. Do not start the server for code that you do not trust.

There is no completion, renaming or search for uses yet.
