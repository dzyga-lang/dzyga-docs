# `Int`

[Reference](README.md)

A signed integer, 64 bits: from `-9223372036854775808` to `9223372036854775807`. On overflow, `OverflowError`.

**Methods:** [`abs`](#abs--int) · [`minutes`](#minutes--duration) · [`seconds`](#seconds--duration) · [`to_f`](#to_f--float)

## Operators

### `a + b, a - b, a * b → Int`

Addition, subtraction, multiplication. If the other side is a `Float`, the result is a `Float` too. On overflow, `OverflowError`.

```ruby
2 + 3    # => 5
2 * 1.5  # => 3.0
```

### `a / b → Int`

Division, rounded down. Division by an integer zero is a `ZeroDivisionError`.

```ruby
7 / 2   # => 3
-7 / 2  # => -4
1 / 0   # ZeroDivisionError: division by zero
```

### `a % b → Int`

The remainder, with the sign of the divisor.

```ruby
7 % 2   # => 1
-7 % 3  # => 2
```

### `a +% b, a -% b, a *% b → Int`

The same as `+`, `-` and `*`, but without the overflow check: the extra bits are dropped.

```ruby
9223372036854775807 +% 1  # => -9223372036854775808
```

### `a & b, a | b, a ^ b, ~a → Int`

Bitwise "and", "or", "exclusive or" and "not". Both sides are `Int`. Unlike in C, `&` binds tighter than `==`.

```ruby
6 & 3       # => 2
6 | 3       # => 7
6 ^ 3       # => 5
~5          # => -6
6 & 2 == 2  # => true
```

### `a << n, a >> n → Int`

Shifts the bits to the left or to the right. `>>` keeps the sign. If the result of `<<` does not fit in an `Int`, `OverflowError`. If `n` is negative, `MathError`.

```ruby
1 << 10  # => 1024
-5 >> 1  # => -3
1 << 63  # OverflowError: `Int` overflow: 1 << 63
```

### `a == b → Bool`

Whether the numbers are equal. You can also compare with a `Float`.

```ruby
2 == 2.0  # => true
```

### `a < b, a <= b, a > b, a >= b → Bool`

Comparison, also with a `Float`.

```ruby
1 < 2.5  # => true
```

### `a <=> b → Int`

`-1` if `a` is less, `0` if they are equal, `1` if it is greater.

```ruby
1 <=> 2  # => -1
```

## Methods

### `abs → Int`

The number without its sign.

```ruby
-2.abs  # => 2
```

### `minutes → Duration`

The same as [`seconds`](#seconds--duration), 60 times longer.

```ruby
puts 2.minutes == 120.seconds  # => true
```

### `seconds → Duration`

A length of time. `Duration` is a struct with one field, `seconds : Int`. It can be compared:

```ruby
pause = 90.seconds
puts pause.seconds                          # => 90
puts pause == Duration.new(seconds: 90)     # => true
puts pause > 30.seconds                     # => true
```

It is needed for [`within`](../language/actors.md#how-long-the-caller-waits), [`every` and `after`](../language/actors.md#later-and-again-after-and-every) of an actor. Your own `seconds` and `minutes` in `extend Int` and your own type `Duration` are more important than these.

### `to_f → Float`

The same number as a `Float`.

```ruby
2.to_f  # => 2.0
```

A number from a string: [`String#to_i`](String.md#to_i--int).
