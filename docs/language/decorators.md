# Decorators

A decorator wraps a function or a method: it runs something before and after it, repeats it or skips it. `@name` goes on a line above `def`:

```ruby
decorator logged
  around do |call|
    puts "-> #{call.name}"
    result = call.run
    puts "<- #{call.name}"
    result
  end
end

@logged
def add(a : Int, b : Int) : Int
  a + b
end

puts add(1, 2)
```

```text
-> add
<- add
3
```

Every call goes through the decorator, `super` and `add!(1, 2)` too. Calls look the same as without it. There can be several decorators, the lowest one is the closest to the method.

A decorator directly in a file is visible in the whole project. A [decorator in a module](#decorators-in-a-module) has a full name, `@Web.logged`.

## What `call` can do

| | |
|---|---|
| `call.run` | runs the method with its arguments and gives its result, any number of times |
| `call.name` | the name of the method, a `String` |
| `call.args` | values of all the parameters except `&block`, an `Array(Dynamic)` |

`call` cannot be saved, passed to a function or used in a lambda.

The last expression of `around` is the result of the call. `return` works too, from a loop as well:

```ruby
error NoConnection
end

decorator retry(times : Int)
  around do |call|
    attempt = 1
    while true
      begin
        return call.run
      rescue e : Error
        raise e if attempt >= times
        attempt += 1
      end
    end
  end
end

class Station
  failures : Int

  @retry(times: 3)
  def temperature : Int raises NoConnection
    if failures > 0
      failures -= 1
      raise NoConnection.new
    end
    21
  end
end

puts Station.new(failures: 2).temperature   # => 21
```

An argument in `@retry(times: 3)` is a literal, a constant or a collection of them.

## What is checked

`around` must fit the method under it: the result has the type of the method, and errors are in its `raises`. If not, the error is on the line with `@`:

```ruby
decorator wrapped
  around do |call|
    "[#{call.run}]"
  end
end

@wrapped
def count : Int
  1
end                            # error: `@wrapped` cannot be here
```

`@retry` above a method without `raises` is an error too: there is nothing to catch.

## Fields

A decorator can remember something between calls. Each object has its own fields, and so does each line with `@`:

```ruby
decorator counted
  count : Int = 0

  around do |call|
    count += 1
    puts "#{call.name}: #{count}"
    call.run
  end
end

class Page
  @counted
  def open
  end
end

page = Page.new
page.open
page.open
Page.new.open
```

```text
open: 1
open: 2
open: 1
```

The fields live in an object of a class, so such a decorator cannot stand above a function, `def self.` or a method of a struct. They are not seen in `puts page` and `==`.

## Decorators in a module

A decorator in a module is written with its full name. It works in any file, also for a decorator of a [spin](spins.md). `use Web` directly in a file makes the short names of the module's decorators and [macros](macros.md#macros-in-a-module) visible in this file:

```ruby
module Web
  decorator logged
    around do |call|
      log(call.name)
      call.run
    end
  end

  def log(text : String)
    puts "web: #{text}"
  end
end

use Web

@logged
def hello
  puts "hello"
end

@Web.logged
def bye
  puts "bye"
end

hello
bye
```

```text
web: hello
hello
web: bye
bye
```

- Inside of the module, its types and nested modules `@logged` needs no `use`.
- Your own decorator goes first: `@logged` from the modules around or from a file of the project hides the one from `use`. A method, a function or a macro `logged` does not matter.
- If two modules after `use` have a decorator with one name, `@get` is an error. Write `@Web.get`.
- Names in `around`, in fields and in default values are the names of the module: `log` is always `Web.log`, whatever the program has. Arguments like `LIMIT` in `@Web.retry(LIMIT)` are the names of the place with `@`.
- `internal decorator` is only for the spin itself, see [`internal`](spins.md#only-for-the-spin-itself-internal).

## `@memoized`

A ready decorator: the result is remembered for each list of arguments and lives as long as the object.

```ruby
class Prices
  base : Int

  @memoized
  def price_in(currency : String) : Int
    puts "computing #{currency}"
    base * currency.size
  end
end

prices = Prices.new(base: 10)
puts prices.price_in("UAH")
puts prices.price_in("UAH")
```

```text
computing UAH
30
30
```

- `nil` and `false` are remembered, an error is not: the next call runs the method again.
- A change of a field does not reset anything.
- Arguments are compared like keys of `Hash`, so an array cannot be a parameter.
- It is only allowed on a method of a class with a type of the result, without `&block` and `*rest`.

For one value without arguments there is [`lazy`](objects.md#fields).

## Not yet

`decorator` in a class or a mixin. `dzyga build` does not compile fields of a decorator, `call.args` and `@memoized`.
