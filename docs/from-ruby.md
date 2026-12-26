# Dzyga for Ruby programmers

The syntax is similar, but this is a different language. Here is what a Ruby programmer will trip over first.

## The main points

- Types of fields, arguments and results are required: `def add(a : Int, b : Int) : Int`.
- `nil` is only possible in types with `?`: `String?`.
- Errors are visible in the signature: `raises NotFound`. A function catches the errors of its calls or names them there.
- Fields have no `@`. From outside a field is read-only, `writable` allows writing.
- `new` is created for you and takes the fields by name. Instead of `initialize` write [`def self.new`](language/objects.md#your-own-new), `super(...)` in it creates the object.
- Any function argument can be passed by name.
- A `struct` is copied, a `class` is passed by reference.
- Declared classes cannot be reopened. [`extend`](language/extensions.md) adds methods to any type, but replaces nothing. To fix a method of someone else, there is [`patch`](language/spins.md#fix-a-method-of-a-spin).

## What to write instead

| Ruby | Dzyga |
|---|---|
| `'text'` | `"text"` |
| `"a" + b` | `"a#{b}"` |
| `a; b` | each command on its own line |
| `@name` | `name`, or `self.name` if a parameter has the same name |
| `attr_accessor :name` | `writable name : String` |
| `attr_reader :name` | `name : String` |
| `x \|\|= 1` | `x ??= 1` |
| `user&.name` | `user?.name`, on `nil` the whole chain is skipped |
| `and`, `or`, `not` | `&&`, `\|\|`, `!` |
| `until x` | `while !x` |
| `case x when 1, 2` | `case x` and `in 1 \| 2` |
| `else` in `case` | `in _` |
| `yield x` | `block.call(x)` and `&block : Int -> Int` in the signature |
| `-> { 5 }`, `-> x { x }` | `->() { 5 }`, `->(x : Int) { x }` |
| `lambda.(1)`, `lambda[1]` | `lambda.call(1)` |
| `raise "text"` | `panic "text"` or your own `error` |
| `class NotFound < StandardError` | `error NotFound` |
| `class Timeout < HttpError` for errors | `error Timeout < HttpError` |
| `rescue NotFound => e` | `rescue e : NotFound` |
| `ensure` | `finally` |
| `{a: 1}` | `{"a" => 1}` or a `struct` |
| `%w[a b]` | `["a", "b"]` |
| `<<~TEXT` | `"""` |
| `a, b = 1, 2` | `a, b = (1, 2)` |
| `def self.f` in a module | `def f` |
| `x =~ /re/` | no regular expressions yet |
| `010` | `0o10` |
| `items[-1]` | `items.last` |
| `items[1, 2]` | `items[1..2]` |
| `items.sort!` | `items.sort_in_place` |
| `ARGV` | `ARGS` |

## Looks similar, works differently

`!` at the end of a name is a part of the name, as in Ruby. In the library it does not mean "changes the object itself": such a method gives a value or raises an [error in the code](language/errors.md#errors-in-the-code), and the one without `!` gives `nil`:

```ruby
"42".to_i!   # => 42
"abc".to_i   # => nil
"abc".to_i!  # ParseError: `to_i!` needs a text with `Int`, found "abc"
```

`to_i` does not guess a number from the start of a string:

```ruby
"42abc".to_i  # => nil
```

An array does not grow when you write past the end, and reading past the end is an `IndexError`:

```ruby
items = [1, 2]
items[5] = 1  # IndexError: there is no element with index 5
```

The result of `&&` and `||` is always `Bool`. For a default value there is `??`:

```ruby
name : String? = "Anya"
name && name.size > 3  # => true
name ?? "guest"        # => "Anya"
```

## What is the same

Interpolation `#{}`, `if` and `unless` at the end of a line, `unless` with `else`, `?:`, blocks `{ }` and `do ... end`, `&:name`, `*args`, `first, *rest = items`, `[*a, *b]`, ranges `1..5`, `1...5` and `..5`, bitwise operators, `x || raise Invalid`, `private` on its own line, `super`, operators with `def +(other)`.

There are currently no regular expressions, `include`, `require`, `method_missing`, `send` or `eval`.
