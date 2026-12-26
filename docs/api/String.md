# `String`

[Reference](README.md)

A Unicode string. How to write one: [Basics](../language/basics.md#strings). Methods do not change the string, they return a new one.

**Methods:** [`chars`](#chars--arraystring) · [`downcase`](#downcase--string) · [`empty?`](#empty--bool) · [`end_with?`](#end_withpart--bool) · [`gsub`](#gsubfrom-to--string) · [`include?`](#includepart--bool) · [`index`](#indexpart--int) · [`lines`](#lines--arraystring) · [`ljust`](#ljustwidth-fill-----string) · [`rjust`](#rjustwidth-fill-----string) · [`size`](#size--int) · [`split`](#splitseparator--arraystring) · [`start_with?`](#start_withpart--bool) · [`strip`](#strip--string) · [`sub`](#subfrom-to--string) · [`to_f`](#to_f--float) · [`to_i`](#to_i--int) · [`upcase`](#upcase--string)

## Operators

There is no `+` operator, strings are joined with `#{}`:

```ruby
first = "a"
"#{first}b"  # => "ab"
```

### `text * count → String`

The string repeated `count` times. The number goes second: `3 * "-"` is a `TypeError`, and so is a fractional number. A negative number is a `CallError`.

```ruby
"-" * 5   # => "-----"
"ab" * 0  # => ""
```

### `text[i] → String`

The character with this index, counted from zero. There is no type for a single character. If there is no such character or the index is negative, `IndexError`.

```ruby
"café"[3]  # => "é"
"abc"[3]   # IndexError: there is no character with index 3
"abc"[-1]  # IndexError: there is no character with index -1
```

### `text[from..to] → String`

A part of the string. The end can be past the last character, the start cannot. A string cannot be changed: `text[0] = "b"` is a `TypeError`.

```ruby
"hello"[1..3]  # => "ell"
"hello"[3..]   # => "lo"
"hello"[..1]   # => "he"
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

### `chars → Array(String)`

Every character as a separate string.

```ruby
"abc".chars  # => ["a", "b", "c"]
```

### `downcase → String`

All letters become lowercase, not only Latin ones.

```ruby
"Anya ΩΜΕΓΑ".downcase  # => "anya ωμεγα"
```

### `empty? → Bool`

`true` if there are no characters. A space is a character.

```ruby
"".empty?   # => true
" ".empty?  # => false
```

### `end_with?(part) → Bool`

Whether the string ends with `part`.

```ruby
"report.csv".end_with?(".csv")  # => true
```

### `gsub(from, to) → String`

Replaces every `from` with `to`. Both are ordinary text, there are no special characters.

```ruby
"a-b-c".gsub("-", "+")  # => "a+b+c"
```

### `include?(part) → Bool`

Whether `part` is in the string. Letter case matters.

```ruby
"report.csv".include?("ort")  # => true
"abc".include?("B")          # => false
```

### `index(part) → Int?`

The index of the character where `part` starts for the first time, or `nil`.

```ruby
"key=a=b".index("=")  # => 3
"abc".index("x")      # => nil
```

### `lines → Array(String)`

The lines of a text without line breaks. The last line break gives no extra line.

```ruby
"a\n\nb\n".lines  # => ["a", "", "b"]
```

### `ljust(width, fill = " ") → String`

Adds `fill` on the right until the string has `width` characters. A longer string stays as it is.

```ruby
"ab".ljust(5, ".")  # => "ab..."
"abc".ljust(2)      # => "abc"
```

### `rjust(width, fill = " ") → String`

The same as `ljust`, but on the left.

```ruby
"7".rjust(3, "0")  # => "007"
```

### `size → Int`

The number of Unicode characters, not bytes.

```ruby
"café".size  # => 4
```

### `split(separator) → Array(String)`

The parts between the separators. Empty parts at the end are dropped. Without an argument it splits by spaces, tabs and line breaks.

```ruby
"a,,b,".split(",")  # => ["a", "", "b"]
"  a \t b\n".split  # => ["a", "b"]
```

### `start_with?(part) → Bool`

Whether the string starts with `part`.

```ruby
"report.csv".start_with?("rep")  # => true
```

### `strip → String`

Without spaces, tabs and line breaks at both ends.

```ruby
"  a b\n".strip  # => "a b"
```

### `sub(from, to) → String`

Replaces only the first `from` with `to`.

```ruby
"a-b-c".sub("-", "+")  # => "a+b-c"
```

### `to_f → Float?`

A number with a fractional part, or `nil` if the string is not a number.

```ruby
"1.5".to_f   # => 1.5
".5".to_f    # => nil
"1.5".to_f!  # => 1.5
```

`to_f!` gives `Float` and raises `ParseError` if the string is not a number.

### `to_i → Int?`

An integer, or `nil` if the whole string is not an integer. Spaces and `_` also give `nil`.

```ruby
"42".to_i     # => 42
"-5".to_i     # => -5
"42abc".to_i  # => nil
" 42 ".to_i   # => nil
"42".to_i!    # => 42
```

`to_i!` gives `Int` and raises `ParseError` if the string is not an integer.

### `upcase → String`

All letters become uppercase, not only Latin ones.

```ruby
"Anya été".upcase  # => "ANYA ÉTÉ"
```
