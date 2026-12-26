# Changelog

Newest first. ⚠️ marks changes that may stop an old program from starting or make it work differently. How to update: [Installation](docs/install.md#update).

## 0.3.0, 2026-12-26

The language version in a `Spinfile` is still `dzyga "0.1"`.

### Tools

- [`dzyga patch http Http::Client#read_body`](docs/cli.md#dzyga-patch) starts a fix of a method of a spin, `dzyga check` lists all patches
- [`dzyga install`](docs/cli.md#dzyga-install) and [`dzyga add`](docs/cli.md#dzyga-add) download spins from git and write their exact versions to `Spinfile.lock`. The other commands do not use the network
- `dzyga test`, `dzyga check` and `dzyga fmt` in the root of [a repository with several projects](docs/language/spins.md#several-projects-in-one-repository) go through all of them
- `dzyga check` also checks the [description of a spin](docs/language/spins.md#your-own-spin-in-git), `http.spinspec`
- [`dzyga lsp`](docs/cli.md#dzyga-lsp), a language server: errors while you type, go to definition by types, types and comments on hover. The [VS Code extension](docs/install.md#editor) starts it by itself
- [`dzyga fmt`](docs/cli.md#dzyga-fmt) writes the code of a project in one style, `dzyga fmt --check` only names the files that differ. The [style](docs/cli.md#style) is set in the `Spinfile`. Editors format files through `dzyga lsp`
- [`dzyga config --env staging`](docs/cli.md#dzyga-config) shows the settings of a program, their variables and where each value is from. Secrets are hidden
- [`dzyga run --watch`](docs/cli.md#dzyga-run---watch) puts new bodies of methods into the running program: variables, objects and actors keep their state. After other changes the program runs again, as before
- [`dzyga run --watch`](docs/cli.md#dzyga-run---watch) also watches `.env` files
- [`dzyga doc --html`](docs/cli.md#dzyga-doc---html) makes a site about the whole project that opens from the disk, [`dzyga doc --json`](docs/cli.md#dzyga-doc---json) prints the same for editors and agents
- `dzyga test` [calls functions with `ensures` and methods of classes with `invariant`](docs/language/contracts.md#random-tests) with random arguments and shows the simplest call that breaks a contract: `broken by: cut(42)`. The arguments are the same every time, `dzyga test --seed 7` takes others. ⚠️ `dzyga test` can fail in an old project if a contract there is wrong
- [`dzyga console`](docs/cli.md#dzyga-console) has history, search with Ctrl+R, Tab for names and methods, indents and colors. An input of several lines can be edited as a whole. [`debugger`](docs/api/functions.md#debugger) has the same
- ⚠️ Ctrl+C in the console no longer closes it: it cancels what is typed or stops the input that is running. To leave: `exit` or Ctrl+D
- `dzyga build` compiles [contracts](docs/language/contracts.md#in-a-compiled-program): `requires` and `ensures` of functions and of methods of a `struct`
- [`dzyga build --only-requires`](docs/language/contracts.md#only-requires) makes a program that checks `requires`, but not `ensures` and `invariant`: for code where these checks cost too much
- `dzyga build` compiles [`T?` and `nil`](docs/language/nil.md#in-a-compiled-program) for numbers, `Bool` and structs: `?.`, `??`, `??=` and checks
- `dzyga build` compiles [`forall` and a `struct` with types in parentheses](docs/language/generics.md#in-a-compiled-program): own machine code for every set of types
- `dzyga build` compiles [`enum`, `case` and `in` branches](docs/language/matching.md#in-a-compiled-program), tuples, symbols and ranges in variables
- `dzyga build` compiles [blocks](docs/language/functions.md#in-a-compiled-program): functions with `&block`, `loop`, `break`, `next` and `return` from a block, `each`, `map`, `select`, `sum`, `sort` and other methods of arrays and ranges. `each` is as fast as `for`
- `dzyga build` compiles [strings](docs/cli.md#strings-and-memory) in variables, fields, arrays and everywhere else, with their methods and `#{}`, `to_s` of a value, your own `to_s` of a `struct` and `join`. Memory of strings that nobody needs is used again
- `dzyga build` compiles [arrays with several names](docs/cli.md#arrays-with-several-names): `b = a`, an array in a field, a constant, another array and as a result, parameters without `borrow`, slices, `==`, `*items` and `*parts`. Memory of arrays that nobody needs is used again, and an array with one owner is as fast as before
- `dzyga build` compiles [classes](docs/cli.md#classes): objects, inheritance and `super`, your own `new`, getters and setters, `lazy` fields, `invariant`, classes with types in parentheses. Memory of objects that nobody needs is used again. Also `last` of an array and an `enum` that contains itself, `node(left : Tree, right : Tree)`

### Language

- [`type Rows = Hash(String, Array(Row))`](docs/language/types.md#a-second-name-type-rows--) is a second name of a type, `type Pairs(T) = Array((T, T))` has parameters. Errors show both names
- [`struct OrderId(Int)`](docs/language/objects.md#one-value-inside-struct-orderidint) is a type of its own around one value: `OrderId` does not fit where `UserId` or `Int` is needed. It prints as the value, is the value in JSON and costs nothing after `dzyga build`. ⚠️ `struct Pair(A, B)` with an empty body is an error now
- [`on_error do |e, place, actor|`](docs/language/errors.md#errors-that-nobody-caught-on_error) gets every error that nobody caught: from the program, actors, `async`, timers. [`on_error Billing do |e|`](docs/language/actors.md#its-own-on_error) in `supervisor Root` gets the errors of one actor. ⚠️ `on_error do` at the start of a line in a file is this block now, and not a call of your own function
- ⚠️ With `DZYGA_ENV=production` and in other environments except `development` and `test` the error that stops the program is a [record of the log](docs/api/functions.md#loginfotext-name-value--nil), one line of JSON, and not a text with the code. Values of `secret` settings are hidden in it, and in the text too
- ⚠️ [`!` is a part of a name](docs/language/nil.md#names-with-) and does not come by itself any more. `def find!` can be written, but without it there is no `find!`, even if there is `find`. To update a program: `find!(1)` becomes `find(1) ?? raise NotFound.new` with your own `error` if the result can be `nil`, and just `find(1)` if there is `raises`. `JSON.parse!` and `gets!` are gone too, the error says what to write. `first!`, `last!`, `max!`, `min!`, `to_i!` and `to_f!` stay as methods of the library: they raise `EmptyError` and `ParseError`, and `[nil].first!` is now `nil`
- [A method of an heir can return a more precise type](docs/language/objects.md#a-more-precise-result): `def copy : Dog` instead of `def copy : Animal`, `Int` instead of `Int?`. It works for operators, `def self.`, getters and methods of mixins too, and `dzyga build` compiles it for classes. The type of a field cannot change. For classes with different pets there are two ways: [a mixin `HasPet`](docs/language/mixins.md#a-more-precise-type) with `abstract def pet : Animal` and a field `pet : Dog`, or [`class Owner(T)`](docs/language/objects.md#a-field-with-its-own-type-in-every-class)
- [`patch`](docs/language/spins.md#fix-a-method-of-a-spin) replaces a method of a spin, `original` calls the former one. If the method changes in a new version of the spin, or the version reaches `until: "1.4.0"`, the program does not start until you check the patch
- ⚠️ There is no word `try` any more: an [error of a call](docs/language/errors.md#declare-and-raise) goes further by itself. Inside a function it is still caught with `rescue` or named in `raises`. To update a program, remove `try` everywhere, the error at the word says so too. A function or a field can now be called `try`
- ⚠️ [Every error has a name and can be caught](docs/language/errors.md#errors-in-the-code): `rescue ZeroDivisionError`, `rescue IndexError`, `rescue MathError` for a group. `1 / 0`, `[1][5]`, `panic "text"`, `first!` of an empty array and a broken contract were a `panic` that nothing could catch. Now `rescue Error` and `x = f() rescue 0` catch them too, so an old program can go on where it used to stop. Name the errors you expect
- ⚠️ A message about an error that nobody caught has its name instead of `panic`: `a.dzg:1:6: ZeroDivisionError: division by zero`. The exit code is the same. If an actor falls, the one who waited for it stops with `ActorDown: Calc is down: division by zero`
- [Your own error with the parent `CodeError`](docs/language/errors.md#errors-in-the-code) needs no `raises`. `ActorError` is the parent of `ActorDown` and `ActorTimeout`, and `rescue` for them works in any function above the call
- ⚠️ [One array under two names](docs/language/types.md#borrowed-arrays) in a call with `borrow mut` raises `BorrowError`: `b = a`, then `copy(a, b)`. It is the same for a `Hash` and a `Set`. Before, the call ran. In a dynamic file it was a `CallError`
- A program from `dzyga build` could count wrong or crash if a function with a block got one array twice, `f(a, a) { ... }`, and changed it through one of the names. Now the answer is the same as in `dzyga run`, or an error
- `rescue Error` over code that cannot raise anything is not an error any more. ⚠️ A `rescue` of an heir below its group still is: `rescue ZeroDivisionError` after `rescue MathError`
- [Functions in Rust](docs/language/rust.md): `rust def add(a : Int, b : Int) : Int` calls a function of the Rust crate that `rust "rust"` in the `Spinfile` names. `dzyga run`, `test` and `console` build the crate with `cargo` themselves. `Err` is a `RustError`, `panic!` is a `PanicError`. `dzyga build` cannot do it yet. ⚠️ The name `RustError` is taken now. ⚠️ `.dzg` files in `target` next to a `Cargo.toml` are no longer a part of a project
- [Spins](docs/language/spins.md): `spin "http", path: "../http"` in the `Spinfile` adds the module `Http` from another directory. A spin has all its code in one module and can need other spins, a program sees only the spins from its own `Spinfile`.
- [Macros in a module](docs/language/macros.md#macros-in-a-module), also in a spin: `Spec.twice(4)` in any file, and after `use Spec` just `twice(4)` in this file. In a module `describe`, `it` and other words of tests can be macros. `internal macro` is only for the spin itself
- [Decorators in a module](docs/language/decorators.md#decorators-in-a-module), also in a spin: `@Web.get("/")` in any file, and after `use Web` just `@get("/")` in this file. Names in `around` belong to the module of the decorator. `internal decorator` is only for the spin itself
- [Marks](docs/language/decorators.md#marks): a decorator with `mark do |method|` does not change the call, it only says something about the method. `marks(app, Route)` gives the marks of all methods of an object, so a spin can have `@get("/hello")` above a method and find it. ⚠️ `marks` is a built-in function now: your own function with this name directly in a file needs another one
- ⚠️ [Functions, types, constants and macros in `quote`](docs/language/macros.md#names-in-quote) are first looked for where the macro is written, and only then where it is called. A macro of a mixin in a module now calls the function of this module, and not the one with the same name near the call.
- [`internal`](docs/language/spins.md#only-for-the-spin-itself-internal) before a class, a function and others leaves them to the spin: in a program that uses it such a name is an error before the start. ⚠️ A public declaration in a module cannot name an `internal` type, also in a program without spins, and `internal` cannot stand before a method that is public in the parent or that a mixin needs, `to_s`, `hash` and operators
- [Spins from git](docs/language/spins.md#spins-from-git): `spin "http", "~> 1.2", git: "https://github.com/dzyga-lang/http"`. Versions are tags like `v1.2.0`, a program has one version of every spin, `force: true` lets the program choose it
- [`members "apps/*"`](docs/language/spins.md#several-projects-in-one-repository) in the `Spinfile` of the root joins several projects of one repository: one `Spinfile.lock` and one version of every spin for all of them
- [`allow_dynamic false`](docs/language/spins.md#dynamic-spins) in the `Spinfile` forbids spins with `# dynamic` files
- [`::Http`](docs/language/objects.md#from-the-top-http) looks a name up from the top of the program and skips the names nearby. An error about a name that is hidden by a nearer one offers it
- [`unless`](docs/language/basics.md#conditions) is `if` with the opposite condition: `puts 1 unless ready`, with a body and `else`, on one line and after a pattern of `in`. After `return unless user` the variable `user` is not `nil`. ⚠️ The word is reserved now: a variable, a parameter, a field and a function of a file can no longer be called `unless`
- ⚠️ [`gets`](docs/api/functions.md#gets--string-raises-inputerror) raises `InputError` if a line is not UTF-8 text or the input cannot be read. Before it stopped the program. At the end of input it is still `nil`. An old program with `gets` does not start: write `raises InputError` in the function, or `gets rescue nil` if the reason does not matter. `gets!` and dynamic files need no changes
- [Groups of errors](docs/language/errors.md#groups-of-errors): `error Timeout < HttpError` has the fields of its parent. `rescue`, `raises` and `assert_raises` with the parent are for its heirs too. A `rescue` of an heir below its parent is an error
- [Settings](docs/language/config.md): `config App` with typed fields, `env("NAME", default: 5)`, `secret`, values `on :staging`, `.env` files, mixins with `prefix:`. All errors are shown before the program starts
- [Environments](docs/language/config.md#environments): `DZYGA_ENV`, `Dzyga.env`, `environments` in the `Spinfile`. `ENV["NAME"]` reads any variable
- ⚠️ `env(...)` as the value of a field in a mixin is always a variable of the system, even if the program has its own function `env`
- [Actors](docs/language/actors.md): `actor Account`, `Account.spawn(...)`, methods are called through messages, and only copies of data go in and out
- [`acc.async.withdraw(80)`](docs/language/actors.md#not-waiting-async) sends a message to an actor and does not wait, `await` gets the answer later. Errors come to `await`, and without it they go to the log. The queue of an actor holds 1000 messages. ⚠️ `Future` is now a type of the language, a program cannot have its own
- [A call of an actor waits for 5 seconds](docs/language/actors.md#how-long-the-caller-waits), `acc.within(30.seconds).report` says another time. A late answer is an `ActorTimeout`. The actor does not fall and goes on later
- [`5.seconds`](docs/api/Int.md#seconds--duration) gives a `Duration`
- [Falls of actors](docs/language/actors.md#when-an-actor-falls): `rescue` around a call of an actor gets `ActorDown` if an error has left its method, and the actor starts again from its first state. `on_start` runs at each start. After the fourth fall in 5 seconds its owner falls too. Every fall is in the log
- [`on_stop` of an actor](docs/language/actors.md#the-end-on_stop) runs when the program stops: at its end, after `exit`, SIGTERM and Ctrl+C. ⚠️ A program with actors no longer ends right after Ctrl+C: it finishes the messages that are already sent, 30 seconds at most, and the second Ctrl+C ends it at once
- [`key user_id : Int`](docs/language/actors.md#one-for-each-key-key) in an actor: `Wallet.at(5)` is always the same one, the first `at` starts it. `idle_stop 10.minutes` stops it when nobody calls it
- [`single actor Metrics`](docs/language/actors.md#one-for-the-whole-program) is one actor for the whole program: the language starts it itself, `Metrics.increment("login")` calls it by its name, every test gets its own. [`main actor Ui`](docs/language/actors.md#main-actor) is the same, but a program has only one.
- [`supervisor Root`](docs/language/actors.md#rules-for-falls-supervisor) says which actors the program starts and what to do when they fall: `restart :one`, `:all` or `:rest`, `limit 3, within: 5.seconds`, `child Metrics`. [`pool Mailer, size: 4`](docs/language/actors.md#several-equal-actors-pool) keeps several equal actors, a free one answers. For now all of them work in one thread, so a `pool` is not faster. [`Root.spawn(Account, balance: 100)`](docs/language/actors.md#rootspawn) starts an actor that does not stop together with the one who started it. ⚠️ `supervisor Name` at the start of a line is a declaration now
- [`every 1.minutes do`](docs/language/actors.md#later-and-again-after-and-every) in an actor runs code again and again, `after 5.seconds do` runs it once. The program works while there are such timers, `exit` ends it. [`on RateChanged do |event|`](docs/language/actors.md#events-on-and-eventspublish) gets what `Events.publish(RateChanged.new(rate: 42))` sends to all actors. `1.minutes` is the same as `60.seconds`. ⚠️ An actor cannot have its own `after` now
- [`urls.parallel_map(limit: 10) { |url| download(url) }`](docs/api/Enumerable.md#parallel_maplimit-n--element----array): `map` for parallel work. The order is kept, the first error stops the rest, the block works with copies and cannot change outer variables. For now the blocks run one after another, so it is not faster yet. ⚠️ An extension of `Array`, `Set` or `Range` and a field of a type with `Enumerable` cannot have this name now
- [Shared tables](docs/language/shared-tables.md): `shared Sessions : Table(String, User)` is one table for all functions and actors. `Sessions[key]` gives a copy with the type `User?`, `Sessions[key] = user` writes a copy. There are also `size`, `empty?`, `key?`, `keys`, `values` and `delete`
- [`Hits.update("a") { |old| (old ?? 0) + 1 }`](docs/language/shared-tables.md#a-new-value-from-the-old-one-update) changes a value of a shared table in one operation, so actors can count together. The block cannot use shared tables and other actors
- [Your own `new`](docs/language/objects.md#your-own-new) in a class: `def self.new(...)` takes any parameters, and `super(...)` in it creates the object from its fields
- [Contracts](docs/language/contracts.md): `requires` and `ensures` in a `def`, `invariant` in a class and an actor. A broken contract is a `RequiresError`, `EnsuresError` or `InvariantError`. A `requires` in a message stops only the caller, the actor works on
- [`borrow` and `borrow mut` with a `struct`, a `Hash` and a `Set`](docs/language/types.md#structs-hashes-and-sets), not only with an array. A borrowed struct is not a copy: `move_right(points[1], 5)` changes the struct in the array. `dzyga build` cannot compile it yet
- [`Kernel.puts`](docs/api/functions.md#full-names-kernel) is the full name of the built-in `puts`, also where your own `puts` hides it. The same for `gets`, `exit`, `loop` and `dbg`. ⚠️ The name `Kernel` is taken now. ⚠️ A `puts` of your own that starts with a call of itself is an error before the start: it could never end
- [`type : Type(T)`](docs/language/generics.md#a-type-as-an-argument): a function can take a type and pass it on to `JSON.parse`, as in `load(text, User)`. ⚠️ The name `Type` is taken now, a program cannot have its own
- [`"\r"`](docs/language/basics.md#strings) in strings is a carriage return, so `text.gsub("\r\n", "\n")` works. Inside an array such a string is printed as `"a\rb"`
- In a macro `$x` is whole after a line that goes on, inside `{ |v| ... }` and when it ends with `do ... end`. ⚠️ `2 *` with `$x` on the next line and the argument `2 + 3` gave 7, now it gives 10
- ⚠️ `requires`, `ensures` and `invariant` check a `lazy` field of the same class too: if its value changes something, it is an error before the start
- A value by default can use the type of the call: `z : Box(T) = Box(T).new(v: x)`. A function with `requires` or `ensures` and with `T` only in its result works as without them
- `a.sum.round` works for an empty `Array(Float)`, before it stopped `dzyga run`
- A lot of `after` timers no longer slow down every call of an actor, and an actor in a field of its owner no longer keeps the owner in memory
- `dzyga build` compiles `==` and `!=` of `Int?` and `Float`
- `dzyga fmt` no longer puts an empty line before `#!`
- The compiler no longer crashes on a function with `requires` or a decorator after a class with `include Comparable` or a repeated `def`
- ⚠️ A symbol in the place of an `enum` with a type in parentheses needs that type: in `one(:none)` with `o : Option(T)` nothing says what `T` is, write `one(Option(Int).none)`. If another argument says it, as in `get(:none, 5)`, the symbol is enough
- `dzyga build` no longer fails when a stopped build has left its temporary folder
- ⚠️ `x = if a then "text" else 5 end` as the last line of a block is an error before the start, as everywhere else: the branches have different types. Before it was let through
- ⚠️ `invariant` that uses a shared table is an error before the start if the block of `update` creates the object or calls a method of one made in the same function. Before it was found only while the program worked
- `for x in items` that changes its own `x` no longer spoils what is known about `x` outside: after `return unless x` and such a loop `x` is still not `nil`
- An error in a piece that a macro inserts several times is shown once
- `dzyga --help`, `dzyga --version` and errors no longer crash when nobody reads them, as in `dzyga --help | head -1`
- `dzyga lsp` checks files on their own after the `Spinfile` next to them is gone, and answers `"id": 1e999` with an error instead of a wrong `id`
- ⚠️ [A field `to_s`](docs/language/objects.md) can only be a `String`. With another type `x.to_s` crashed `dzyga` where only the parent of `x` was known
- ⚠️ [`x.hash`](docs/api/Hash.md#keys) where the type of `x` is a parent, a mixin or `T` is always the built-in `hash` or `def hash`. Before it read a field `hash` of the heir, and a `String` there crashed `dzyga`
- ⚠️ [A spin](docs/language/spins.md) cannot have any name of the language: `json`, `parse_error`. `spin "json"` hid the built-in `Json`
- ⚠️ [`dzyga check main.dzg`](docs/cli.md#dzyga-check) shows an error at a command in another file of the project, as `dzyga run main.dzg` does
- ⚠️ [A macro](docs/language/macros.md#errors) stops with an error after 10 000 000 steps in one call. Before an endless loop there hung every command

## 0.2.0, 2026-12-25

The language version in a `Spinfile` is still `dzyga "0.1"`: it is not the version of the command.

### Tools

- ⚠️ `Array`, `Hash`, `Set` and tuples are checked before the start: elements of one collection have one type, `[1, "a"]` and `x = {}` without a type are errors. `counts["a"] += 1` is an error too, because the value can be `nil`: write `counts["a"] = (counts["a"] ?? 0) + 1`
- ⚠️ Blocks, lambdas and `let` are checked before the start: `&block` needs a type, and so does a parameter of a lambda if nothing around says it. `x = items.each { |n| break n }` is an error, because `each` can also return `items`
- ⚠️ `in` branches must take all the values of their types, and a condition after `if` must change nothing. A forgotten value is an error with an example: `` `:failed(_)` has no branch ``. A branch that never runs gives a warning
- ⚠️ Errors are checked before the start: a function must name in `raises` every error that can leave it, a call that can raise needs `try` or `rescue`. A `try` or a `rescue` with nothing to do is an error
- ⚠️ [`borrow`](docs/language/types.md#borrowed-arrays) is checked by `run`, `test` and `check` too, not only by `build`: a borrowed array cannot be changed without `borrow mut`, saved or seen by a lambda
- ⚠️ Calls into a [dynamic file](docs/language/types.md#calling-a-dynamic-file) are checked: they give `Dynamic` and need `try`. Values that go from a dynamic file to an ordinary one are checked while the program runs, a wrong one is a `panic`
- ⚠️ [Arrays, `Hash` and `Set` remember the type of their elements](docs/language/types.md#collections-from-a-dynamic-file): a dynamic file cannot put a string into `Array(Int)`, and its own `[1, 2]` does not fit `Array(Int)` without `.to`
- `dzyga build` compiles a project with dynamic files if the program never gets to them
- ⚠️ [`debugger`](docs/api/functions.md#debugger) stops the program and runs the code you type there: see variables, change them, go on with `continue`. A variable, a parameter and a function of a file can no longer be called `debugger`
- [`dzyga doc Account.withdraw`](docs/cli.md#dzyga-doc) shows the comment above a declaration, `doc` in the console does the same. `internal` before `def`, `class` and others hides them there
- [`dzyga check --docs`](docs/cli.md#dzyga-check---docs) lists declarations without a description and broken links in comments
- [`dzyga expand file.dzg`](docs/cli.md#dzyga-expand) shows the code after macros
- [`dzyga test --tag db --skip slow`](docs/cli.md#dzyga-test) chooses tests by tags
- `dzyga run --watch` watches files that macros read
- ⚠️ Types are checked before the program starts, in `dzyga run`, `dzyga test` and `dzyga console` too. A program with a wrong type no longer runs. To turn the check off for a file, make `# dynamic` its first line
- ⚠️ Classes, `enum` and errors are checked before the start as well: a typo in a method, a wrong argument, a write to a closed field, a change of a copy, an object in a constant. If no branch of an `if` has the common type of all of them, write the type: `pet : Animal = ...`
- ⚠️ Values that can be `nil` are checked before the start: `user.name` with `user : User?` is an error until you check `user`, write `?.`, `??` or `!`. After `if user` it is an ordinary `User`. `count ?? "none"` with `count : Int?`, `x = nil` without a type and `if flag` with `flag : Bool?` are errors too
- `dzyga check`: finds errors without running anything and lists calls with `!`
- `dzyga build`: compiles programs with numbers, structs, arrays, constants, functions and loops into machine code and checks their types. Needs `clang`

### Language

- [Mixins](docs/language/mixins.md): `mixin`, `include`, `abstract def`, and the name of a mixin as a type
- [`Comparable`](docs/language/objects.md#order), `max` and `min` of an array. `sort` works with objects and structs that have their own `<=>`
- [`Enumerable`](docs/api/Enumerable.md): `reject`, `find`, `reduce`, `group_by`, `partition`, `sort_by` and other methods of arrays, `Set` and ranges. An own type gets them with `include Enumerable(Song)` and its own `each`
- [Extensions](docs/language/extensions.md): `extend Int` adds methods to any type, `use TimeUnits` takes them from another file, `include` inside adds a mixin
- [Decorators](docs/language/decorators.md): `@logged` above `def` wraps a method, `decorator` with `around do |call|` declares your own one
- [`@memoized`](docs/language/decorators.md#memoized) remembers the result of a method for its arguments
- [Macros](docs/language/macros.md): `macro` gives new code with `quote` before the program starts, `$x` inserts pieces, `compile_error` stops with your own text. `sql"id = #{id}"` calls a macro with the parts of a string, `File.read!` reads a file of the project
- [`include Json`, `to_json` and `JSON.parse!(text, Array(Order))`](docs/api/JSON.md). ⚠️ Numbers, strings, arrays and `Hash` have `to_json` now, so an extension cannot add its own one
- [Tags, `timeout:` and `serial:`](docs/language/tests.md#tags-time-and-serial) of tests, [`around`](docs/language/tests.md#around) and [`test_setup`](docs/language/tests.md#test_setup) with common code for all tests
- [`stub Http.get(url : String) : String`](docs/language/tests.md#stub) replaces a function until the end of the test and remembers its calls
- [`include` and macros in `describe`](docs/language/tests.md#mixins-and-macros-in-groups), `let` in a mixin, [`shared_examples`](docs/language/tests.md#shared_examples) and [`matcher` with `should`](docs/language/tests.md#matcher-and-should)
- ⚠️ [`dzyga test` runs examples from comments](docs/language/tests.md#examples-in-comments): code with an indent above a method is a test, `# => 20` and `# => raises NotFound` check its result. Put code that must not run between ` ``` ` lines
- [`factory`, `build(User, :admin)` and `build_list(User, 3)`](docs/language/tests.md#factories) make ready objects for tests
- [A type as an argument of a macro](docs/language/macros.md#where-to-call): `list_of :tags, Array(String)`
- `lines` of a string
- [`Log.info("paid", sum: 100)`](docs/api/functions.md#loginfotext-name-value--nil), `debug`, `warn` and `error` write to the error stream
- [`Dynamic`](docs/language/types.md#dynamic) as a type and `.as(Int)` to say what the value is, `.to(Array(Int))` to check and copy a collection
- [`send` and `respond_to?`](docs/language/types.md#calling-a-method-by-name) in dynamic files
- ⚠️ `borrow` in a dynamic file is an error
- ⚠️ [Types in parentheses](docs/language/generics.md): `class Stack(T)`, `struct Pair(A, B)`, `enum Option(T)` and functions with `forall T`. The body of a function with `forall` is checked now, `x.size` with `x : T` is an error
- ⚠️ `prices << 3`, `car.prices[0] = 3` and `prices["a"] = 3` store `3.0` if the elements are `Float`, no matter how the code gets to the collection. In a dynamic file the number stays whole
- ⚠️ A lambda `Int -> Int` that got into a place with the type `Int -> nil` gives `nil` there
- ⚠️ `sum` of an empty `Array(Float)` is `0.0`
- ⚠️ A function with `?` at the end of its name must return `Bool`
- ⚠️ A type name with a typo is an error: `Strng` suggests `String`
- Strings: `text[0]`, `text[1..3]`, `chars`, `split`, `include?`, `start_with?`, `end_with?`, `index`, `empty?`, `sub`, `gsub`, `ljust`, `rjust` and `upcase`. `items.join(", ")` makes a string from an array
- `"-" * 20` repeats a string
- Objects that refer to each other are printed as `A(b: B<A(...)>)` even if one of them has its own `to_s`
- An array of more than 100,000,000 elements from a range is a `panic` at once and does not take all the memory
- A typo in a variant in `case self.status` is found before the program runs
- `borrow` and `borrow mut` in the type of an array parameter: `items : borrow Array(Int)`.
- If a variable has the type `Array(Float)`, `prices << 3` and `prices[0] = 3` store `3.0`
- `p.x = f.call` and `p.move(f.call)` no longer lose the change if `f` replaces the struct in `p`. The same for fields, array elements and `Hash` values
- `calc.first([1, 2])` with the parameter `Array(Float)` gets `[1.0, 2.0]`, the same as a call without a dot

### ⚠️ Breaks old programs

- A line of only spaces inside `"""` keeps the spaces after the common indentation. They used to be removed
- Built-in methods do not take named arguments: `[1].include?(x: 1)` is a `panic`. The name used to be ignored
- All `dzyga` messages, warnings, test reports and help are now in English. Update scripts that parse the output, and update the VS Code extension together with `dzyga`

## 0.1.0, 2026-12-24

The first version with prebuilt binaries.

### Tools

- `dzyga console`: type code line by line and see the answer at once
- `dzyga run --watch`: runs the program again after every change
- `dzyga test`: runs tests in parallel and prints a report
- Projects with several files and a `Spinfile`. `dzyga test` without a file runs the tests of the whole project

### Language

- Bitwise operators `&`, `|`, `^`, `~`, `<<`, `>>` for `Int`, and `|=`, `<<=` and the like. Numbers `0b1010` and `0o17`
- `first, *rest = items`, `[*a, *b]` and ranges with no beginning: `..5`
- `raise` after `||`, `&&` and in `?:`
- For `unless`, `until`, `and`, `or`, `not`, `yield`, `ensure` and `when` the error says what to write instead
- Tests: `test`, `describe`, `context`, `it`, `let`, `before`, `after`, `assert`
- `assert_raises` checks that a block raised an error, and returns it
- `lazy` fields, `exit`, `ARGS`, `gets` and `dbg`
- `*parts` in `def` and `*items` in a call, `|` and ranges in `in` branches, `rescue A, B`, `private` on its own line, `condition ? a : b`, `raise NotFound` without `new`
- `&:name` instead of a block, a range as a value of type `Range`, slices `items[1..2]`
- Errors: `error`, `raise`, `try`, `begin`, `rescue`, `finally`
- `Hash`, `Set`, tuples and your own `hash`
- `?.`, `??`, `??=` and calls with `!`. Strings now have `size`

### ⚠️ Breaks old programs

- A number with an extra zero at the start, like `010`, is an error
- `items.map & f` with spaces on both sides is now a bitwise "and". Write `items.map &f`
- Your own functions `unless` and `until` need parentheses when called with an argument
- A file with a `Spinfile` next to it or above it sees the other files of the project. An error or a repeated name in any of them stops it from running
- `dzyga run a.dzg b.dzg` runs `a.dzg` with the argument `b.dzg`
- An unknown option before the file name gives exit code 2. To run a file whose name starts with `-`, write `./-a.dzg`
- If an error leaves a block, `try` is also needed before the call with that block
- `def ==` without `def hash` in the same type is an error
- A name ending with `!` cannot be declared
- `describe "a" do` at the top level of a file is a test group, even if you have your own function `describe`
- The names `Hash`, `Set`, `Error`, `Range` and `ARGS` are taken

## 2026-12-22

The first day of the language: programs run in an interpreter.

### Tools

- `dzyga run file.dzg`
- [VS Code extension](https://github.com/dzyga-lang/dzyga-vscode): highlighting, go to definition, find references, running a file

### Language

- `enum` with data, `case` and `in` branches
- `module`, `def self.`, constants and types inside a class
- Inheritance and `super`
- `struct`, `with` and your own operators
- `class` with fields, getters and setters
- Lambdas
- Arrays, blocks and `loop`
- Strings are compared with `<`, `<=`, `>`, `>=`
- Variables, numbers, strings, functions, conditions and loops

### ⚠️ Breaks old programs

- If ordinary `Float` numbers give infinity, it is a `panic`
- `return 5` in a function without a result type and an empty `return` in a function with one are errors
- `puts`, `panic`, `exit`, `gets`, `loop` and `dbg` cannot be declared as your own functions at the top level of a file
