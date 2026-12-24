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

## Checking for `nil`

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

A field may be changed after the check, so first put it into a variable: `city = user.city`, then `if city`.
