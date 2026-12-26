# Errors

[Documentation](../../README.md) · previous: [`nil`](nil.md) · next: [Tests](tests.md)

There are two kinds of errors, and `rescue` catches both:

- expected ones: your own `error`, `raise`, `raises` in the signature. The compiler checks that nobody forgets them;
- [errors in the code](#errors-in-the-code): a division by zero, a wrong index, `panic`. They have names too, but nobody has to write them in `raises`.

If nobody catches an error, the program stops, shows its name and place, and exits with code 1.

## Declare and raise

```ruby
error NotFound
  id : Int
  message : String = "no user #{id}"
end

def find(id : Int) : String raises NotFound
  raise NotFound.new(id: id) if id > 2
  "user#{id}"
end

def title(id : Int) : String raises NotFound
  "Name: #{find(id)}"
end

title(1)  # => "Name: user1"
```

- Every error has a `message`, by default it is the name of the error.
- `raises` goes in the signature and can list several errors: `raises NotFound, Invalid`.
- An error of a call goes by itself to whoever called the function, nothing is written at the call.
- `raise Timeout` is the same as `raise Timeout.new` if all fields have values.
- Commands of a file, tests and the console need no `raises`: an error that nobody caught stops the program.

All this is checked before the start:

```ruby
error NotFound
end

def find(id : Int) : String raises NotFound
  raise NotFound if id > 2
  "user#{id}"
end

def title(id : Int) : String
  "Name: #{find(id)}"
end  # error: `find` can raise `NotFound`, but `title` does not say so
```

- A function catches every error of its calls with `rescue` or names it in `raises`.
- A `rescue NotFound` over code that cannot raise it is an error. `rescue Error` and names of errors in the code can be anywhere.
- `raises Error` allows any error.
- `to_s`, `==`, `hash`, `<=>`, `[]=` and setters cannot have `raises`. No error from `raises` can leave a `lazy` expression, a default value of a field or of a parameter: catch it there.
- A method of a subclass cannot raise more than the method of its parent.
- The type of a lambda has `raises` too: `load : Int -> String raises NotFound`.

`raise` can also go after `??`, `||`, `&&` and in `?:`:

```ruby
error Invalid
end

def check(age : Int) : String raises Invalid
  age > 0 || raise Invalid
  age < 150 ? "age #{age}" : raise Invalid
end

check(30)                # => "age 30"
check(200) rescue "invalid"  # => "invalid"
```

## Catch

```ruby
error NotFound
  id : Int
end

error Timeout
end

def load(id : Int) : String raises NotFound, Timeout
  raise Timeout if id == 0
  raise NotFound.new(id: id) if id > 2
  "user#{id}"
end

def report(id : Int)
  puts load(id)
rescue e : NotFound
  puts "no #{e.id}"
rescue e : Error
  puts "error: #{e.message}"
finally
  puts "done"
end

report(1)
report(5)
report(0)

guest = load(5) rescue "guest"
puts guest
```

```text
user1
done
no 5
done
error: Timeout
done
guest
```

- `rescue` branches are checked from top to bottom. `Error` catches any error, `rescue NotFound, Timeout` catches several, a parent catches [the whole group](#groups-of-errors).
- After `rescue e : NotFound, Timeout` you can read `message` and the fields that both errors have. `raise e` raises the same error again and needs the same `raises` as the call it came from.
- `finally` always runs, even after `return` and errors in the code.
- `rescue` and `finally` can be written in a `def` and in a `do ... end` block, anywhere else you need `begin ... end`. `begin` returns a value.
- `x = load(5) rescue "guest"` gives a value instead of the error.

## Groups of errors

An error can have a parent, it is written after `<`, like the parent of a class. `end` is always there, even if the error has no fields of its own:

```ruby
error HttpError
  url : String
  message : String = "no answer from #{url}"
end

error BadCertificate < HttpError
end

error Timeout < HttpError
  seconds : Int
  message : String = "#{url}: #{seconds} seconds"
end

def load(url : String) : String raises HttpError
  raise Timeout.new(url: url, seconds: 5) if url == "/slow"
  raise BadCertificate.new(url: url) if url == "/old"
  "page"
end

def show(url : String)
  puts load(url)
rescue e : Timeout
  puts "waited #{e.seconds} seconds"
rescue e : HttpError
  puts "failed: #{e.message}"
end

show("/home")
show("/slow")
show("/old")
```

```text
page
waited 5 seconds
failed: no answer from /old
```

- `rescue HttpError` and `assert_raises(HttpError)` catch its heirs too, `raises HttpError` allows them, and an heir can be given where the type is `HttpError`.
- An heir has the fields of its parent, they come first. In `rescue e : HttpError` only the fields of `HttpError` are visible.
- `message` can be written again. It gets its value last and sees all the fields, so no other field can read it.
- A `rescue` of an heir goes above the one of its parent. Below it, or in one list with it, is an error: the parent has already caught everything.
- `Error` is above all errors: `error Timeout < Error` is the same as without a parent.
- The parent can be an error from a module or another file, [`JsonError`](../api/JSON.md) and [`InputError`](../api/functions.md#gets--string-raises-inputerror), any [error in the code](#errors-in-the-code), but not `ActorError`, `ActorDown` and `ActorTimeout`.

## An error in a block

An error that leaves a block ends the call with this block too and goes further:

```ruby
error NotFound
end

def find(id : Int) : String raises NotFound
  raise NotFound if id > 2
  "user#{id}"
end

[1, 2].map { |id| find(id) }        # => ["user1", "user2"]
[1, 5].map { |id| find(id) rescue "guest" } # => ["user1", "guest"]
```

## Errors in the code

```ruby
def percent(part : Int, all : Int) : Int
  part * 100 / all
rescue ZeroDivisionError
  0
end

puts percent(1, 4), percent(1, 0)

items = [1, 2]
puts (items[5] rescue 0)

begin
  puts items[5]
rescue e : CodeError
  puts e.message
end
```

```text
25
0
0
there is no element with index 5, the array size is 2
```

| Error | When |
|---|---|
| `CodeError` | the parent of all the errors below |
| `IndexError` | an index or a slice is out of bounds |
| `MathError` | the parent of the next two, and a shift by a negative number |
| `ZeroDivisionError` | `/` and `%` by zero |
| `OverflowError` | a number does not fit in `Int` or `Float` |
| `CallError` | a wrong number of arguments or a wrong value of an argument, a call that the block of `update` cannot make, the parent of the next two |
| `NoMethodError` | there is no such method, function or field, or it is closed |
| `TypeError` | a value has another type, also in `.as` and `.to` |
| `ContractError` | the parent of the errors of [contracts](contracts.md) |
| `RequiresError`, `EnsuresError`, `InvariantError` | a broken `requires`, `ensures`, `invariant` |
| `ChangedWhileReadError` | an array, a `Hash` or a `Set` is changed while a loop goes over it |
| `ReadOnlyError` | a field of an error or of another value that cannot be changed is written |
| `BorrowError` | one array, `Hash` or `Set` is given to a call twice, and the call changes it: [`borrow mut`](types.md#borrowed-arrays) |
| `EmptyError` | `first!`, `last!`, `min!`, `max!` of an empty collection |
| `ParseError` | `to_i!` and `to_f!` of a text that is not a number, a variable in `ENV[...]` that is not UTF-8 text |
| `PanicError` | `panic "text"` |
| `MatchError` | `case` or `def` has no branch for the value |
| `RecursionError` | more than 10,000 calls inside each other, or data nested too deep |
| `NoValueError` | a constant or a field is read before it has a value |
| `DeadlockError` | an actor waits for itself, or its queue is full and nobody can empty it |

`ActorDown` and `ActorTimeout` have the parent `ActorError`, they are about [another actor](actors.md#when-an-actor-falls).

- They need no `raises`. `raises CodeError` is allowed, but it changes nothing: the caller does not have to catch or name them either.
- Your own error can have such a parent, then it needs no `raises` either:

```ruby
error BadState < CodeError
  id : Int
  message : String = "no state #{id}"
end

def open(id : Int) : Int
  raise BadState.new(id: id) if id > 2
  id
end

open(1)                     # => 1
(open(5) rescue 0)          # => 0
open(5)                     # BadState: no state 5
```

- `rescue Error` also hides mistakes in the code, so it is better to name the errors you expect.
- After an error objects stay as the code has left them: nothing is taken back.
- `rescue` does not catch `exit`, Ctrl+C, a lack of memory, failed `assert`, `should` and `assert_raises`, and an actor that has fallen [too many times](actors.md#the-limit). A failed check inside an actor fails the test too, the caller does not get `ActorDown`.
- A program can have its own `error ParseError`. The language still raises the other one, `rescue CodeError` catches it.

## `panic`

Raises `PanicError`. It is for things that must never happen.

```ruby
def half(n : Int) : Int
  panic "an even number is needed" if n % 2 == 1
  n / 2
end

half(4)  # => 2
half(3)  # PanicError: an even number is needed
```

It also turns `nil` or an error from `raises` into a mistake in the code. `raises` is not needed then, `rescue NotFound` does not catch it any more, `rescue PanicError` does:

```ruby
port = "80".to_i ?? panic("the port is not a number")
port  # => 80

error NotFound
end

def load(id : Int) : String raises NotFound
  raise NotFound if id > 1
  "Anya"
end

def name : String
  load(1) rescue panic("no user 1")
end

name  # => "Anya"
```
