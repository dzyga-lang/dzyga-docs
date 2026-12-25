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

Branches are checked from top to bottom, the first one that matches runs, and `case` returns its value. Together they must take [all the values](#all-the-values).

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

Patterns can be nested, and a condition goes after `if` or `unless`. A long branch starts on a new line, without `then`:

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

## All the values

A forgotten value is an error before the program starts, and the message shows an example of it:

```ruby
enum Status
  ok
  error
end

def icon(status : Status) : String
  in :ok then "+"
end                                   # error: `:error` has no branch, add `in :error` or `in _`

def size(n : Int) : String
  in ..0   then "none"
  in 1..99 then "some"
  in 101.. then "many"
end                                   # error: `100` has no branch, add `in 100` or `in _`
```

- Strings, symbols and `Float` need `in _` at the end, and so does a class: it can get a new subclass.
- A branch with a condition does not count, because the condition can be false.
- A branch that never runs gives a warning, the program starts.
- After `in nil` the value in the branches below is not `nil` any more.

## Conditions

A condition after `if` or `unless`, and everything it calls, must change nothing: no output, no writes to fields, no changes of somebody else's collection, no errors and no calls of lambdas.

```ruby
def check(n : Int) : Bool
  puts "checking #{n}"
  n > 1
end

case 5
  in n if check(n) then 1
  in _ then 2
end                                   # error: the condition of a branch must change nothing, but `check` prints
```

A function in a condition can fill an array that it created itself. If the check has to do more, put an ordinary `if` inside the branch.

In a [dynamic file](types.md#dynamic-files) none of this is checked, and a value without a branch is a `panic`.

## Not supported yet

A branch cannot take apart an array (`in [a, b]`) or a tuple (`in (a, b)`) yet.

## In a compiled program

[`dzyga build`](../cli.md#dzyga-build) compiles everything on this page if the values can be kept without a heap: numbers, `Bool`, symbols, ranges, structs, tuples, other `enum`s and `T?` of these. It works the same as in `dzyga run`.

```ruby
enum Shape
  circle(radius : Float)
  square(side : Float)
end

def area(shape : Shape) : Float
  in :circle(r) then 3.0 * r * r
  in :square(s) then s * s
end

puts area(Shape.circle(2.0))   # => 12.0
puts Shape.square(1.5)         # => square(side: 1.5)
```

`not supported yet`:

- an `enum` that contains itself, also through a struct, a tuple or `T?`: `node(left : Tree, right : Tree)`;
- strings, arrays, hashes and objects of classes in a variant or in a tuple, and a string or a class in a branch;
- `to_s` and `hash` of these values, and printing a struct with its own `to_s` inside them;
- `first, *rest = tuple`, unpacking an array;
- `to_a`, `each` and other methods of a range, except `size`, `sum` and `include?`, and a slice of an array by a range.

A value of an `enum` takes the place of the data of all its variants together.
