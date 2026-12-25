# `nil`

[Documentation](../../README.md) · previous: [`enum` and `in` branches](matching.md) · next: [Errors](errors.md)

`nil` is only possible in types with `?`: a `String?` holds a string or `nil`.

| Code | What it does |
|---|---|
| `x?.name` | if `x` is `nil`, skips the whole chain and gives `nil` |
| `x ?? y` | `y` if `x` is `nil`. `false` stays |
| `x ??= y` | writes `y` if `x` is `nil` now |
| `find!(1)` | the value, or a `panic` if it is `nil` |

```ruby
class User
  name : String
  city : String? = nil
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

find!(1).name                  # => "Anya"
find!(2)                       # panic: find!
```

`!` works with any function or method whose result can be `nil`: `[3, 4].first!`, `"42".to_i!`. You cannot declare your own name with `!`.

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

[`dzyga build`](../cli.md#dzyga-build) compiles `T?` if `T` is `Int`, `Float`, `Bool` or a `struct` without types in parentheses. Everything on this page works with them as in `dzyga run`, except `in nil` and other branches with `in`. `String?`, `User?` of a class, `Array(Int)?` and `!` after a call with `raises` are `not supported yet`, and so are methods that give `T?` for an array: `first`, `last`.

Two rare cases are `not supported yet` too:

- a method that changes the struct or takes arguments after a chain in parentheses: `(line?.at)?.move(1)`. Write `line?.at?.move(1)`;
- `p?.move(f())`, if computing the arguments can put another struct into `p`. Compute them before the call: `by = f()`, then `p?.move(by)`.
