# Functions, blocks and lambdas

[Documentation](../../README.md) · previous: [Basics](basics.md) · next: [Classes, structs and modules](objects.md)

## Functions

Types of arguments and results are required. If a function returns nothing, the result type is left out.

```ruby
def greet(name : String, greeting : String = "Hello") : String
  "#{greeting}, #{name}!"
end

greet("Anya")                        # => "Hello, Anya!"
greet("Boris", greeting: "Welcome")  # => "Welcome, Boris!"

name = "Vera"
greet(name:)                         # => "Hello, Vera!"
```

- The result is the last expression or `return`.
- Any argument can be passed by name. `name:` is the same as `name: name`.
- A function can be called above the place where it is declared.

## Any number of arguments

```ruby
def log(level : Symbol, *parts : String, mark : String = "-") : String
  "#{mark} #{level}: #{parts.size}"
end

log(:info, "start", "port 80")   # => "- info: 2"

items = ["two", "three"]
log(:warn, "one", *items, mark: "*")  # => "* warn: 3"
```

Inside the function `parts` is an `Array(String)`. A parameter after it is passed by name. `*items` in a call spreads an array, a `Set`, a range or a tuple.

## Blocks

```ruby
[1, 2, 3].map { |n| n * 2 }  # => [2, 4, 6]

[1, 2].each do |n|
  puts n
end

["Anya", "Boris"].map(&:size)  # => [4, 5]
```

- A block sees the variables around it and can change them.
- `next` ends one call of the block, `break` ends the whole iteration, `return` leaves the function around it. `break` and `next` can have a value.
- `&:size` is the same as `{ |s| s.size }`.

Your own function with a block. `Int -> Int` is the type of the block. `try` before `block.call` is required, because the block can raise an error:

```ruby
def repeat(times : Int, start : Int, &block : Int -> Int) : Int
  value = start
  for _ in 1..times
    value = try block.call(value)
  end
  value
end

repeat(3, 1) { |x| x * 2 }  # => 8
```

A block cannot be saved in a variable, lambdas are for that.

## Lambdas

```ruby
double = ->(x : Int) { x * 2 }
double.call(5)          # => 10
[1, 2].map(&double)     # => [2, 4]

def adder(n : Int) : (Int -> Int)
  ->(x : Int) { x + n }
end

adder(10).call(5)       # => 15

def combine(a : Int, b : Int, how : (Int, Int) -> Int) : Int
  how.call(a, b)
end

combine(3, 4, ->(a, b) { a * b })  # => 12
```

- A lambda is an ordinary value: you can return it, put it in an array, pass it on.
- If the type is known from the signature, the parameters are written without it.
- `return` only leaves the lambda.
- On several lines: `->(x : Int) do ... end` or `{ ... }`.

More: [lambda](../api/Lambda.md).

## In a compiled program

[`dzyga build`](../cli.md#dzyga-build) compiles functions and methods of a `struct` with `&block`, `loop`, `break`, `next`, `return` from a block, and these methods of arrays and ranges: `each`, `map`, `select`, `reject`, `find`, `any?`, `all?`, `none?`, `count`, `include?`, `first`, `to_a`, `flat_map`, `reduce`, `sum`, `each_with_index`, `each_slice`, `sort`, `sort_by`, `max`, `min`, `max_by`, `min_by`. They work the same as in `dzyga run`.

```ruby
prices = [12, 5, 30]
cheap = prices.select { |price| price < 20 }.map { |price| price * 0.9 }
puts cheap.size                       # 2

prices.each do |price|
  next if price == 5
  puts price                          # 12, then 30
end
```

The code of the block goes right into the place of the call, so `each` is as fast as `for`.

`not supported yet`:

- lambdas, also as a block: `map(&double)`;
- `partition`, `group_by` and `parallel_map`;
- `map` that gives strings, arrays or `nil`;
- a second name for an array from a block: `kept = part` inside `each_slice`;
- `rescue` in a block and a block that raises an error;
- a function that calls itself with a block. Its code would never end;
- very many calls with blocks inside each other: the code would be too big.
