# Built-in functions

[Reference](README.md)

**Functions:** [`puts`](#puts--nil) · [`gets`](#gets--string-raises-inputerror) · [`ARGS`](#args--arraystring) · [`exit`](#exitcode--0) · [`panic`](#panictext) · [`dbg`](#dbgx--x) · [`debugger`](#debugger) · [`Log`](#loginfotext-name-value--nil) · [`loop`](#loop-----break-value) · [`assert`](#assert-condition) · [`assert_raises`](#assert_raisestype------error) · [`marks`](#marksobject-type--arraytype) · [`Kernel`](#full-names-kernel)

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

### `gets → String? raises InputError`

Reads a line of input without the line break at the end. When the input has ended, `nil`.

```ruby
line = gets
while line
  puts "read: #{line}"
  line = gets
end
```

A line that is not UTF-8 text and a failure to read are an `InputError`, the reason is in its `message`. The rules are the same as for any function [with `raises`](../language/errors.md): catch the error or name it in `raises`.

```ruby
begin
  name = gets
  puts "Hello, #{name ?? "nobody"}"
rescue e : InputError
  puts "bad input: #{e.message}"
end
```

```text
Hello, nobody
```

- After a line that is not text the next `gets` reads the line after it. After a failure it tries to read again, so in a loop leave after a few errors.
- `gets rescue nil` cannot tell a wrong line from the end of input: a loop until `nil` stops there.
- An own error can have the parent `InputError`.

### `ARGS → Array(String)`

The arguments after the file name in `dzyga run file.dzg args`.

```ruby
limit = ARGS.first?.to_i ?? 10
limit  # => 10
```

### `exit(code = 0)`

Ends the program from any place, with code 0 if there is no argument. `finally` runs before the exit, then [`on_stop` of actors](../language/actors.md#the-end-on_stop), `rescue` does not catch it.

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

Raises [`PanicError`](../language/errors.md#panic). If nobody catches it, the program prints the text and the place in the file and stops with code 1.

```ruby
panic "this cannot happen"  # PanicError: this cannot happen
```

### `dbg(x) → x`

Prints the place, the expression and the value to the error stream, and then returns the value. So you can put it inside any expression.

```ruby
x = 5
y = dbg(x * 2) + 1
y  # => 11
```

This prints `a.dzg:2:5: x * 2 = 10`.

### `debugger`

Stops the program at this place and waits for your code, like the [console](../cli.md#dzyga-console). The code sees the same variables, fields and private methods as the line with `debugger`.

```ruby
def discount(price : Int) : Int
  percent = 15
  debugger if price > 100
  price - price * percent / 100
end

puts discount(200)
```

```
a.dzg:3: debugger if price > 100
debug 1> price * percent
=> 3000
debug 2> percent = 20
=> 20
debug 3> continue
160
```

- `continue` or Ctrl+D goes on to the next `debugger`, `exit` ends the program.
- Changes of variables, fields and objects stay. A variable keeps its type: `percent = "a"` is an error. New variables live until `continue`.
- An error in the typed code is printed, and the program stays where it is.
- The keys and the history are the same as in the [console](../cli.md#dzyga-console), and Tab knows the names at this place. Ctrl+C cancels what is typed. While code is running, it ends the program, and in the console it stops only the input.
- Under `dzyga run --watch` you type as in a simple terminal, without these keys.
- `return`, `break`, `next` and declarations do not work there. `call` of a [decorator](../language/decorators.md) is `not supported yet`.
- The place, the prompt and the values go to the error stream. If the input is empty, the program does not stop.
- In `dzyga test` a test that reaches `debugger` fails, `dzyga build` does not compile it.
- It is a separate command, not a value: `x = debugger` is an error, and a variable cannot have this name.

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
- In an [environment](../language/config.md#environments) other than `development` and `test` a record is one line of JSON: `{"level":"info","text":"paid","values":{"sum":100}}`. The error that stops the program is a record there too: `{"level":"error","text":"program stopped","values":{"error":"ZeroDivisionError: division by zero","at":"main.dzg:1:6"}}`. Values of `secret` settings are hidden in it.
- Values of a [`secret`](../language/config.md#secrets) are replaced with `[hidden]`.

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

In a test it fails the test, in an ordinary program it stops the program, and `rescue` does not catch it. Shows both sides of the comparison.

```ruby
assert 1 + 1 == 2
assert 1 + 1 == 3  # error: assert failed
```

### `assert_raises(Type, ...) { ... } → Error`

Checks that the block raised one of these errors, and returns it. Example: [Tests](../language/tests.md#assert_raises).

### `marks(object, Type) → Array(Type)`

All marks of this type that decorators put on the methods of the object. Example: [Marks](../language/decorators.md#marks).

## Full names: `Kernel`

Your own `puts` in a module or a class hides the built-in one there. `Kernel.puts` is always the built-in one.

```ruby
module Log
  def puts(text : String)
    Kernel.puts "[log] #{text}"
  end
end

Log.puts("a")
puts "b"
```

```text
[log] a
b
```

| Full name | The same as |
|---|---|
| `Kernel.puts` | [`puts`](#puts--nil) |
| `Kernel.gets` | [`gets`](#gets--string-raises-inputerror), also with `!` |
| `Kernel.exit` | [`exit`](#exitcode--0) |
| `Kernel.loop` | [`loop`](#loop-----break-value) |
| `Kernel.dbg` | [`dbg`](#dbgx--x) |
| `Kernel.marks` | [`marks`](#marksobject-type--arraytype) |

- Words of the language, such as `panic`, `raise`, `assert` and `debugger`, have no full name: `Kernel.raise` is an error.
- The name `Kernel` is taken: you cannot declare your own, extend it, replace its functions with `stub` or put it into a variable.
- Without `Kernel.` this `puts` would call itself and never end. If such a call is the first thing in the function, it is an error before the start.
- In a macro `Kernel.puts`, `Kernel.gets` and `Kernel.exit` work only inside `quote`, like the short names.
