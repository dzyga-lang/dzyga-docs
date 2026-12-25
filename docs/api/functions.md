# Built-in functions

[Reference](README.md)

**Functions:** [`puts`](#puts--nil) · [`gets`](#gets--string) · [`ARGS`](#args--arraystring) · [`exit`](#exitcode--0) · [`panic`](#panictext) · [`dbg`](#dbgx--x) · [`Log`](#loginfotext-name-value--nil) · [`loop`](#loop-----break-value) · [`assert`](#assert-condition) · [`assert_raises`](#assert_raisestype------error)

### `puts(...) → nil`

Prints every argument on a new line, or an empty line if there are no arguments.

```ruby
puts "a", 1
puts [nil, "a"]
```

```text
a
1
[nil, "a"]
```

### `gets → String?`

Reads a line of input without the line break at the end. When the input has ended, `nil`.

```ruby
line = gets
while line
  puts "read: #{line}"
  line = gets
end
```

### `ARGS → Array(String)`

The arguments after the file name in `dzyga run file.dzg args`.

```ruby
limit = ARGS.first?.to_i ?? 10
limit  # => 10
```

### `exit(code = 0)`

Ends the program from any place, with code 0 if there is no argument. `finally` runs before the exit, `rescue` does not catch it.

```ruby
begin
  exit
finally
  puts "end"
end
puts "we never get here"
```

```text
end
```

### `panic(text)`

Stops the program, prints the text and the place in the file, the exit code is 1. It cannot be caught.

```ruby
panic "this cannot happen"  # panic: this cannot happen
```

### `dbg(x) → x`

Prints the place, the expression and the value to the error stream, and then returns the value. So you can put it inside any expression.

```ruby
x = 5
y = dbg(x * 2) + 1
y  # => 11
```

This prints `a.dzg:2:5: x * 2 = 10`.

### `Log.info(text, name: value) → nil`

Writes one line to the error stream: the level, the text and the values with their names.

```ruby
Log.info("paid", sum: 100, by: "Anya")
Log.warn("no money")
```

This prints `[info] paid sum=100 by="Anya"` and `[warn] no money`.

- Levels: `Log.debug`, `Log.info`, `Log.warn` and `Log.error`. All of them are printed.
- Values look like in `dbg`. A line break is written as `\n`, so a record is always one line.
- In a test the record goes to its report.
- `Log` is only a name with these methods, it cannot be put into a variable. Your own class or module `Log` hides it.

### `loop { ... } → break value`

Repeats the block until it is interrupted by `break` or `return`. Returns the value of `break`.

```ruby
n = 0
found = loop do
  n += 1
  break n if n * n > 50
end
found  # => 8
```

### `assert condition`

In a test it fails the test, in an ordinary program it is a `panic`. Shows both sides of the comparison.

```ruby
assert 1 + 1 == 2
assert 1 + 1 == 3  # panic: assert
```

### `assert_raises(Type, ...) { ... } → Error`

Checks that the block raised one of these errors, and returns it. Example: [Tests](../language/tests.md#assert_raises).
