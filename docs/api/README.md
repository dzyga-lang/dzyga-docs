# Type reference

[Documentation](../../README.md)

| Type | What it is | Example |
|---|---|---|
| [`Int`](Int.md) | integer, 64 bits | `42` |
| [`Float`](Float.md) | number with a fractional part | `1.5` |
| [`String`](String.md) | string | `"text"` |
| `Bool` | yes or no | `true` |
| `Symbol` | a name as a value | `:ok` |
| [`Array(T)`](Array.md) | array | `[1, 2]` |
| [`Hash(K, V)`](Hash.md) | values by key | `{"a" => 1}` |
| [`Set(T)`](Set.md) | values without repeats | `Set[1, 2]` |
| [`Range`](Range.md) | range of integers | `1..5` |
| [`Enumerable(T)`](Enumerable.md) | everything that has `each` | `include Enumerable(Song)` |
| [`(A, B)`](Tuple.md) | tuple | `(1, "a")` |
| [`A -> B`](Lambda.md) | lambda | `->(x : Int) { x }` |
| [`Error`](Error.md) | any error | `error NotFound` |
| [`JSON`](JSON.md) | writing and reading JSON | `include Json` |

`T?` means "`T` or [`nil`](../language/nil.md)".

Functions called without a dot (`puts`, `gets`, `exit` and others): [built-in functions](functions.md).

## How to read the pages

`first → T?` means that the method `first` returns an element or `nil`. In the examples `# =>` shows the value, `# IndexError:` or another name shows that the program stops with [this error](../language/errors.md#errors-in-the-code).

There are few methods yet: the reference lists all of them. Methods that arrays, `Set` and ranges share are on the page [`Enumerable`](Enumerable.md).

## What every value has

| Method | What it does |
|---|---|
| `to_s → String` | text, the same as `puts` prints |
| `==`, `!=` | comparison. Objects of classes without their own `==` are equal only if they are the same object |
| `hash → Int` | a number for the keys of `Hash` and `Set`. Only for values that can be a [key](Hash.md#keys) |

Structs also have [`with`](../language/objects.md#structs). Values with JSON have [`to_json`](JSON.md#to_json--string).
