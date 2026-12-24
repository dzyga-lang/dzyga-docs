# `Int`

[Reference](README.md)

A signed integer, 64 bits: from `-9223372036854775808` to `9223372036854775807`. On overflow, `panic`.

**Methods:** [`abs`](#abs--int) · [`to_f`](#to_f--float)

## Operators

### `a + b, a - b, a * b → Int`

Addition, subtraction, multiplication. If the other side is a `Float`, the result is a `Float` too. On overflow, `panic`.

```ruby
2 + 3    # => 5
2 * 1.5  # => 3.0
```

### `a / b → Int`

Division, rounded down. Division by an integer zero is a `panic`.

```ruby
7 / 2   # => 3
-7 / 2  # => -4
1 / 0   # panic: zero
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

### `to_f → Float`

The same number as a `Float`.

```ruby
2.to_f  # => 2.0
```

A number from a string: [`String#to_i`](String.md#to_i--int).
