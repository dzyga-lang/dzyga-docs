# Functions in Rust: `rust def`

[Documentation](../../README.md) · previous: [Spins](spins.md)

A program can call functions written in Rust: to use a ready crate or to make a slow part fast. For now this works in `dzyga run`, `dzyga test` and `dzyga console`. `dzyga build` answers `not supported yet`.

## The first function

The `Spinfile` names a directory with an ordinary Rust crate. The directory has to be inside the project:

```
dzyga "0.1"
rust "rust"
```

`rust/Cargo.toml`:

```toml
[package]
name = "calc"
version = "0.1.0"
edition = "2021"
```

`rust/src/lib.rs` has ordinary public functions, nothing special is needed:

```rust
pub fn add(a: i64, b: i64) -> i64 {
    a + b
}
```

In a `.dzg` file `rust def` says that there is such a function. It has no body and no `end`:

```
module Calc
  # Adds two numbers.
  rust def add(a : Int, b : Int = 1) : Int
end

puts Calc.add(2, 3)   # 5
puts Calc.add(2)      # 3
```

`dzyga` builds the crate with `cargo` before the program starts, and only if the program has a `rust def`. Rust has to be installed: [rustup.rs](https://rustup.rs). `cargo` downloads the dependencies of the crate as usual. `dzyga check`, `dzyga doc` and the editor do not need Rust.

A complete project: [programs/spelling](https://github.com/dzyga-lang/dzyga/tree/main/programs/spelling).

## Where to write it

- `rust def` stands directly in a file or a module, not in a class. `internal` can be before it.
- The name has small letters, digits and `_`. It is the same in Rust, and the function is in `lib.rs`, not in a module of the crate.
- It cannot have a block, `*rest`, `borrow`, `forall` and [contracts](contracts.md). For a contract write an ordinary `def` that calls it.
- `rust def` cannot be typed in the console, but functions of the project can be called there.
- It can be called anywhere except in a contract and in the code of a macro.

## Types

| Dzyga | Parameter in Rust | Result in Rust |
|---|---|---|
| `Int`, `Float`, `Bool` | `i64`, `f64`, `bool` | the same |
| `String` | `&str` | `String` |
| `Array(T)` | `&[T]` | `Vec<T>` |
| `T?` | `&Option<T>` | `Option<T>` |
| `(A, B)` | `&(A, B)` | `(A, B)` |

Inside of other types a string is `String` and an array is `Vec<T>`: `Array(String)` is `&[String]`. Other types cannot be passed yet. Every parameter needs a type, in a [dynamic file](types.md) too.

If the crate has no such function or its types are different, the program does not start, and the error shows what is needed:

```
calc.dzg:3:3: the Rust crate needs `pub fn add(a: i64, b: i64) -> i64` in `lib.rs`: there is no such function, it is not `pub`, or it has other types
```

Values are copied in both directions, so Rust cannot change an array of the program. The arguments of one call and one result can have up to 256 MB.

## Errors

With `raises RustError` the function returns `Result<T, E>`, where `E` can be shown as text, for example `String`:

```rust
pub fn half(text: &str) -> Result<i64, String> {
    let number: i64 = text.parse().map_err(|_| format!("`{text}` is not a number"))?;
    Ok(number / 2)
}
```

```
rust def half(text : String) : Int raises RustError

begin
  puts try half("ten")
rescue error : RustError
  puts error.message     # `ten` is not a number
end
```

A `panic!` in Rust is a `PanicError` at the place of the call, its `message` has the name of the function, the text and the line in `lib.rs`. The same happens if the crate ends its process, for example with `abort`. Like [any error in the code](errors.md) it can be caught, and after it the crate can be called again.

## How it works

- Each crate works in its own process, it starts with the first call. An error in `unsafe` code does not break `dzyga` itself.
- What Rust keeps in a `static` lives until the end of the program or of its own process. After a `panic!` it stays. Every test has its own process.
- A call takes about 10 µs. It is better to give Rust the whole work at once than to call it for every letter.
- One crate does one call at a time, other [actors](actors.md) wait. The one who waits for an actor longer than its limit gets `ActorTimeout` as usual.
- `println!` prints to the output of the program in the right order. The input belongs to the program, Rust sees an empty one.
- `dzyga run --watch` builds the crate again after a change in it and starts the program again.
- `dzyga test` does not call functions that use Rust [with random arguments](contracts.md#random-tests).
- Everything that `cargo` builds is in `target` of the crate, add it to `.gitignore`. `Cargo.lock` of the crate is used if it is there. `[patch]` and `[profile]` from its `Cargo.toml` are not.

## In a spin

A [spin](spins.md) can have its own crate: `rust "rust"` is in its `Spinfile`. Functions with the same names in different crates do not get in the way. Everyone who uses this spin needs `cargo`.
