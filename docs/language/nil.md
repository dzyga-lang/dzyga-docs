# `nil`

[Documentation](../../README.md) · previous: [`enum` and `in` branches](matching.md) · next: [Errors](errors.md)

`nil` is only possible in types with `?`: a `String?` holds a string or `nil`.

| Code | What it does |
|---|---|
| `x?.name` | if `x` is `nil`, skips the whole chain and gives `nil` |
| `x ?? y` | `y` if `x` is `nil`. `false` stays |
| `x ??= y` | writes `y` if `x` is `nil` now |
| `x ?? raise NotFound.new` | the value, or [your own error](errors.md#declare-and-raise) if `x` is `nil` |

```ruby
class User
  name : String
  city : String? = nil
end

error NotFound
  id : Int
  message : String = "no user #{id}"
end

def find(id : Int) : User?
  id == 1 ? User.new(name: "Anya") : nil
end

find(1)?.name                  # => "Anya"
find(1)?.city ?? "not set"     # => "not set"
find(2)?.name                  # => nil

port : Int? = nil
port ??= 8080
port ??= 3000
port                           # => 8080

find(2) ?? raise NotFound.new(id: 2)  # NotFound: no user 2
```

### Names with `!`

Some methods of the library have a pair with `!`, for places where there is always a value. It has no `?` in its type and raises an [error in the code](errors.md#errors-in-the-code) instead of `nil`:

| Method | Error if there is no value |
|---|---|
| `first!`, `max!`, `min!` of everything with [`each`](../api/Enumerable.md), except `Hash`, and `last!` of an array | `EmptyError` |
| `to_i!` and `to_f!` of a string | `ParseError` |

```ruby
[3, 4].first! + 1              # => 4
"42".to_i! + 1                 # => 43
"4x".to_i!                     # ParseError: `to_i!` needs a text with `Int`, found "4x"
```

`!` is an ordinary part of a name, so your own functions and methods can have it too. It does not come by itself: for `port!` write `def port!`. By custom such a name raises an error in the code instead of `nil`, but the language does not check this. An error with the parent [`CodeError`](errors.md#errors-in-the-code) needs no `raises`:

```ruby
PORTS = {"web" => 80, "db" => 5432}

error NoPort < CodeError
  name : String
  message : String = "no port for #{name}"
end

def port(name : String) : Int?
  PORTS[name]
end

def port!(name : String) : Int
  port(name) ?? raise NoPort.new(name:)
end

port("ftp")                    # => nil
port!("web")                   # => 80
port!("ftp")                   # NoPort: no port for ftp
```

- Variables, parameters, fields, constants, macros, decorators and `rust def` cannot have `!` in their names, and there is no setter `x!=`.
- `f!=1` is always a comparison, `f != 1`.

The value after `??` must have the type of the left side: `count ?? "none"` is an error if `count` is `Int?`. For text write `count?.to_s ?? "none"`.

## Checking for `nil`

A value of a type with `?` cannot be used as an ordinary one. The error is found before the program starts:

```ruby
line : String? = nil
line.size  # error: `line` is `String?`, it can be `nil`
```

After a check the variable has the type without `?`. The check can be `if x`, `x != nil`, `x == nil` with an early exit, `return unless x`, `while x`, and the same with `!`, `&&` and `||`:

```ruby
def greet(name : String?) : String
  return "Hello, guest!" if name == nil
  "Hello, #{name}!"
end

greet("Anya")  # => "Hello, Anya!"
greet(nil)     # => "Hello, guest!"

def describe(number : Int?) : String
  in nil then "not a number"
  in n   then "number #{n}"
end

describe("42".to_i)   # => "number 42"
describe("abc".to_i)  # => "not a number"
```

A new value changes the type again: after `x = nil` a check is needed once more. If a variable is changed in a loop or in a lambda, a check made before does not work there.

A field may be changed after the check, so first put it into a variable: `city = user.city`, then `if city`.

A variable cannot get its type from `nil` alone, write it: `x : Int? = nil`. A condition cannot be `Bool?`, write `flag == true`.

## In a compiled program

[`dzyga build`](../cli.md#dzyga-build) compiles `T?` if `T` is `Int`, `Float`, `Bool`, `String`, a symbol, a range, an array, a `struct`, a class, an `enum` or a tuple that can be compiled itself. Everything on this page works with them as in `dzyga run`. A call with `raises` is `not supported yet`.

Two rare cases are `not supported yet` too:

- a method that changes the struct or takes arguments after a chain in parentheses: `(line?.at)?.move(1)`. Write `line?.at?.move(1)`;
- `p?.move(f())`, if computing the arguments can put another struct into `p`. Compute them before the call: `by = f()`, then `p?.move(by)`.
