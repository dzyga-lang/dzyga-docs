# `enum` and `in` branches

[Documentation](../../README.md) · previous: [Classes, structs and modules](objects.md) · next: [`nil`](nil.md)

## `enum`

A variant can have data.

```ruby
enum Payment
  pending
  paid(sum : Int)
  failed(reason : String)
end

waiting : Payment = :pending
puts waiting                              # => pending
puts Payment.paid(100)                    # => paid(sum: 100)
Payment.paid(100) == Payment.paid(100)    # => true
```

Where the type is written as an `enum`, a variant without data can be written as a symbol: `:pending`. An `in` branch takes the data out.

## `case`

```ruby
enum Payment
  pending
  paid(sum : Int)
end

def next_step(payment : Payment, total : Int) : String
  case payment
    in :pending                  then "waiting for payment"
    in :paid(sum) if sum < total then "#{total - sum} short"
    in :paid(_)                  then "shipping"
  end
end

next_step(:pending, 100)          # => "waiting for payment"
next_step(Payment.paid(70), 100)  # => "30 short"
next_step(Payment.paid(100), 100) # => "shipping"
```

Branches are checked from top to bottom, the first one that matches runs, and `case` returns its value. If none matches, it is a `panic` for now. With type checking it will be an error before the program runs.

## Branches right in a `def`

One pattern per parameter:

```ruby
def fib(n : Int) : Int
  in 0 | 1 then n
  in _     then fib(n - 1) + fib(n - 2)
end

fib(10)  # => 55
```

## Patterns

| Pattern | Matches |
|---|---|
| `_` | anything |
| `x` | anything, puts the value into `x` |
| `0`, `"network"`, `:ok`, `nil` | the same value |
| `1 \| 2` | any of the patterns |
| `3..9`, `10..`, `..0` | a number in the range |
| `:paid(sum)` | the variant, puts its data into `sum` |
| `Point(x: 0, y:)` | the field `x` is 0, `y` goes into a variable |
| `d : Dog` | an object of class `Dog` or its subclass |

Patterns can be nested, and a condition goes after `if`. A long branch starts on a new line, without `then`:

```ruby
struct Point
  x : Int
  y : Int
end

def place(point : Point) : String
  in Point(x: 0, y: 0) then "center"
  in Point(x: 0, y:)
    side = y > 0 ? "above" : "below"
    "on the axis, #{side}"
  in _ then "off the axes"
end

place(Point.new(x: 0, y: 5))  # => "on the axis, above"
place(Point.new(x: 3, y: 5))  # => "off the axes"
```

A branch cannot take apart an array (`in [a, b]`) or a tuple (`in (a, b)`) yet.
