# `Float`

[Reference](README.md)

A number with a fractional part, 64 bits. Digits are needed on both sides of the point: `0.5`, `2.0`. An integer in the code becomes a `Float` by itself where this type is written.

**Methods:** [`abs`](#abs--float) · [`floor`](#floor--int) · [`round`](#round--int) · [`to_i`](#to_i--int)

```ruby
speed : Float = 3
speed    # => 3.0
7 / 2.0  # => 3.5
```

The operators are the same as for [`Int`](Int.md#operators), except `+%`, `-%` and `*%`.

## Methods

`floor`, `round` and `to_i` raise `OverflowError` if the result does not fit in an `Int`.

### `abs → Float`

The number without its sign.

```ruby
-2.5.abs  # => 2.5
```

### `floor → Int`

Rounds down.

```ruby
2.7.floor   # => 2
-2.5.floor  # => -3
```

### `round → Int`

Rounds to the nearest integer, halves go away from zero.

```ruby
2.5.round   # => 3
-2.5.round  # => -3
```

### `to_i → Int`

Drops the fractional part.

```ruby
2.7.to_i   # => 2
-2.5.to_i  # => -2
```
