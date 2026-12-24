# `String`

[Reference](README.md)

A Unicode string. How to write one: [Basics](../language/basics.md#strings). Methods do not change the string, they return a new one.

**Methods:** [`downcase`](#downcase--string) · [`size`](#size--int) · [`strip`](#strip--string) · [`to_f`](#to_f--float) · [`to_i`](#to_i--int)

## Operators

There is no `+` operator, strings are joined with `#{}`:

```ruby
first = "a"
"#{first}b"  # => "ab"
```

### `a == b → Bool`

Whether the text is the same.

```ruby
"a" == "a"  # => true
```

### `a < b, a <= b, a > b, a >= b → Bool`

Compares by character codes.

```ruby
"a" < "b"  # => true
```

### `a <=> b → Int`

`-1`, `0` or `1`, in the same order as `<`.

```ruby
"b" <=> "a"  # => 1
```

## Methods

### `downcase → String`

All letters become lowercase, not only Latin ones.

```ruby
"Anya ΩΜΕΓΑ".downcase  # => "anya ωμεγα"
```

### `size → Int`

The number of Unicode characters, not bytes.

```ruby
"café".size  # => 4
```

### `strip → String`

Without spaces, tabs and line breaks at both ends.

```ruby
"  a b\n".strip  # => "a b"
```

### `to_f → Float?`

A number with a fractional part, or `nil` if the string is not a number.

```ruby
"1.5".to_f  # => 1.5
".5".to_f   # => nil
```

### `to_i → Int?`

An integer, or `nil` if the whole string is not an integer. Spaces and `_` also give `nil`.

```ruby
"42".to_i     # => 42
"-5".to_i     # => -5
"42abc".to_i  # => nil
" 42 ".to_i   # => nil
"42".to_i!    # => 42
```
