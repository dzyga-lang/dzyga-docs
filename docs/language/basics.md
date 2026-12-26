# Basics

[Documentation](../../README.md) · next: [Functions, blocks and lambdas](functions.md)

In the examples `# =>` shows the value, or what `puts` prints, `# ZeroDivisionError:` or another name shows that the program stops with [this error](errors.md#errors-in-the-code), and `# error:` that it is rejected before it runs.

## Variables and constants

```ruby
spins = 3            # the type Int is inferred
speed : Float = 1.5  # or we write it ourselves
spins += 1

LIMIT = 10           # a constant, starts with a capital letter
```

A variable cannot change its type: `spins = "three"` is an error, and the program does not start. More: [Types](types.md).

Names are written in Latin letters. Text after `#` is a comment.

## Numbers

`Int` is a 64-bit integer, `Float` is a number with a fractional part.

```ruby
7 / 2      # => 3
-7 / 2     # => -4
7 % 2      # => 1
7 / 2.0    # => 3.5
1_000_000  # => 1000000
0xFF       # => 255
0b1010     # => 10
0o17       # => 15
```

A number cannot start with an extra zero: `010` is an error.

On overflow and on division of an integer by zero the program stops. The operators `+%`, `-%` and `*%` wrap around:

```ruby
max = 9223372036854775807
max +% 1  # => -9223372036854775808
max + 1   # OverflowError: `Int` overflow
```

Methods and bitwise operators: [`Int`](../api/Int.md), [`Float`](../api/Float.md).

## Strings

Only in double quotes. `#{}` inserts a value, `+` does not join strings. `\n`, `\r`, `\t`, `\"`, `\\` and `\#` work.

```ruby
name = "Anya"
"Hello, #{name}!"  # => "Hello, Anya!"
```

Long text is written in `"""`, the common indentation is removed:

```ruby
text = """
  First line
    second
  """
puts text
```

Methods: [`String`](../api/String.md).

## Symbols and logic

```ruby
:ok == :ok     # => true
!true          # => false
1 < 2 && 2 < 3 # => true
```

Only `false` and `nil` are falsy. The result of `&&` and `||` is always `Bool`.

## Conditions

```ruby
def size(n : Int) : String
  if n > 10
    "many"
  elsif n > 3
    "some"
  else
    "few"
  end
end

size(5)  # => "some"

n = 5
text = if n > 3 then "more" else "less" end
text                     # => "more"
n > 3 ? "more" : "less"  # => "more"
puts "five" if n == 5    # => five
```

`unless` is the same as `if` with `!` around the whole condition:

```ruby
ready = false
busy = false
puts "wait" unless ready        # => wait

text = unless ready || busy
  "start"
else
  "later"
end
text                            # => "start"

unless ready then 1 else 2 end  # => 1
```

It can have `else`, but not `elsif`: write `if !(...)` for that.

`if` and `unless` return a value. Without `else`, it is `nil` when the body does not run. Spaces are needed around `?` and `:`.

## Loops

```ruby
for n in 1..3        # 1, 2, 3
  puts n
end

for n in 1...3       # 1, 2
  puts n
end

left = 3
while left > 0
  left -= 1
end

count = 0
loop do
  count += 1
  next if count == 2
  break if count > 3
end
```

`for` goes over a range, an array, a `Set` or a `Hash`: `for name, age in ages`. `break` leaves the loop, `next` starts the next pass.

## Output and input

```ruby
puts "Hello"       # => Hello
puts ["a", nil]    # => ["a", nil]
```

Reading a line, arguments, `dbg` and the rest: [built-in functions](../api/functions.md).
