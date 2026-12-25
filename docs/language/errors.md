# Errors

[Documentation](../../README.md) · previous: [`nil`](nil.md) · next: [Tests](tests.md)

There are two kinds of errors:

- expected ones: `error`, `raise`, `raises` in the signature. You catch them;
- failures: `panic`. The program stops, `rescue` does not catch them. The only exception is a fall of [another actor](actors.md#when-an-actor-falls).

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
  "Name: #{try find(id)}"
end

try title(1)  # => "Name: user1"
```

- Every error has a `message`, by default it is the name of the error.
- `raises` goes in the signature and can list several errors: `raises NotFound, Invalid`.
- `try` passes the error to whoever called the function.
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
  "Name: #{try find(id)}"
end  # error: `find` can raise `NotFound`, but `title` does not say so
```

- A call that can raise needs `try` before it or `rescue` after it.
- A `try` with nothing to raise on its right is an error, and so is a `rescue` with nothing to catch.
- `raises Error` allows any error.
- `to_s`, `==`, `hash`, `<=>`, `[]=` and setters cannot have `raises`. No error can leave a `lazy` expression, a default value of a field or of a parameter: catch it there.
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

try check(30)                # => "age 30"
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
  puts try load(id)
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
- After `rescue e : NotFound, Timeout` you can read `message` and the fields that both errors have. `raise e` raises the same error again.
- `finally` always runs, even after `return` and `panic`.
- `rescue` and `finally` can be written in a `def` and in a `do ... end` block, anywhere else you need `begin ... end`. `begin` returns a value.
- `x = load(5) rescue "guest"` gives a value instead of the error, `try` is not needed.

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
  puts try load(url)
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
- The parent can be an error from a module or another file, [`JsonError`](../api/JSON.md) and [`InputError`](../api/functions.md#gets--string-raises-inputerror), but not `ActorDown` and `ActorTimeout`.

## An error in a block

If an error leaves a block, `try` is needed both inside it and before the call:

```ruby
error NotFound
end

def find(id : Int) : String raises NotFound
  raise NotFound if id > 2
  "user#{id}"
end

try [1, 2].map { |id| try find(id) }        # => ["user1", "user2"]
[1, 5].map { |id| find(id) rescue "guest" } # => ["user1", "guest"]
```

## `panic`

Stops the program, shows the place in the file and exits with code 1. It is for things that must never happen.

```ruby
def half(n : Int) : Int
  panic "an even number is needed" if n % 2 == 1
  n / 2
end

half(4)  # => 2
half(3)  # panic: an even number is needed
```

`!` after a name turns an error into a `panic`: `find!(1)`, then `try` is not needed.
