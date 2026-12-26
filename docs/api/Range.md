# `Range`

[Reference](README.md)

A range of integers.

**Methods:** [`each`](#each--number----range) · [`include?`](#includex--bool) · [`map`](#map--number----array) · [`select`](#select--number----array) · [`size`](#size--int) · [`sum`](#sum--int) · [`to_a`](#to_a--arrayint)

`find`, `group_by`, `max` and other methods are in [`Enumerable`](Enumerable.md).

| Code | What it is |
|---|---|
| `1..5` | from 1 to 5 |
| `1...5` | from 1 to 4 |
| `1..` | from 1, with no end |
| `..5` | up to 5, with no beginning |

A range is used in `for`, in an [array slice](Array.md#operators), in an [`in` branch](../language/matching.md#patterns) and as an ordinary value:

```ruby
week = 1..7
week  # => 1..7
```

At the start of a line and after an operator, a range with no beginning needs parentheses: `(..5)`.

## Methods

A range with no beginning only has `include?`, the other methods raise `CallError`.

For a range with no end `size`, `sum`, `to_a`, `sort`, `max` and `min` raise `CallError`, while methods with a block go on until they are interrupted.

### `each { |number| ... } → Range`

Calls the block for every number.

```ruby
(1..).each { |n| break n if n * n > 50 }  # => 8
```

### `include?(x) → Bool`

Whether the number lies between the bounds. The number can also be a `Float`.

```ruby
(1..7).include?(7)     # => true
(1...7).include?(7)    # => false
(1...3).include?(2.5)  # => true
(..5).include?(-100)   # => true
```

### `map { |number| ... } → Array`

An array of the block's results.

```ruby
(1...4).map { |n| n * n }  # => [1, 4, 9]
```

### `select { |number| ... } → Array`

An array of the numbers for which the block returned neither `false` nor `nil`.

```ruby
(1..7).select { |n| n % 3 == 0 }  # => [3, 6]
```

### `size → Int`

How many numbers there are.

```ruby
(1..7).size  # => 7
(5..1).size  # => 0
```

### `sum → Int`

The sum of the numbers.

```ruby
(1..100).sum  # => 5050
```

### `to_a → Array(Int)`

An array of the numbers. More than 100,000,000 numbers do not fit in memory: the program stops, and `rescue` does not catch that.

```ruby
(1..3).to_a  # => [1, 2, 3]
```
