# Lambda

[Reference](README.md)

A function as a value. How to write and pass one: [Functions, blocks and lambdas](../language/functions.md#lambdas).

| Type | What it is |
|---|---|
| `Int -> Int` | one argument |
| `(Int, Int) -> Int` | two arguments |
| `String -> nil` | returns nothing |

```ruby
double = ->(x : Int) { x * 2 }
puts double  # => <lambda>
```

A lambda is equal only to itself.

## Methods

### `call(...) → result`

Calls the lambda.

```ruby
double = ->(x : Int) { x * 2 }
double.call(5)  # => 10
```

A lambda sees the variables around it and can change them:

```ruby
total = 0
add = ->(x : Int) { total += x }
add.call(3)
add.call(4)
total  # => 7
```
