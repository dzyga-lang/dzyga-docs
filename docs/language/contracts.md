# Contracts

A contract is a condition written next to the code it is about. `requires` checks what the caller passes, `ensures` checks what the method has done, and `invariant` checks that the object is fine.

```ruby
class Cart
  items : Array(Int) = []
  limit : Int = 3
  invariant items.size <= limit

  def add(price : Int) : Int
    requires price > 0
    ensures items.size == old(items.size) + 1

    items << price
    items.sum
  end
end

cart = Cart.new
puts cart.add(5)        # => 5
puts cart.add(7)        # => 12
cart.add(0)             # RequiresError: contract of `Cart.add` is broken: `requires price > 0`
```

| | When it is checked | Who is wrong |
|---|---|---|
| `requires` | before the method | the caller, `RequiresError` points at the call |
| `ensures` | after the method, if it did not end with an error | the method, `EnsuresError` points at the condition |
| `invariant` | after `new` and after every public method, after an error from `raises` too | the class, `InvariantError` points at the condition |

A broken contract is a mistake in the code. `rescue ContractError` catches all three, but the object stays as the method has left it, so it is better to fix the code. What happens in real life, like a lack of money, is an error from [`raises`](errors.md).

## `requires` and `ensures`

They go first in a `def`, each on its own line, in any order. They work in functions, methods, `def self.` and [extensions](extensions.md), and stand outside [decorators](decorators.md): a call with a broken `requires` does not get to them.

`ensures` has two words of its own:

- `result` is the result of the method.
- `old(x)` is the value of `x` before the method.

```ruby
class Account
  balance : Int = 0

  def withdraw(sum : Int) : Int
    requires sum > 0
    ensures balance == old(balance) - sum
    ensures result == balance

    self.balance -= sum + 1
    balance
  end
end

Account.new(balance: 10).withdraw(3)      # EnsuresError: contract of `Account.withdraw` is broken: `ensures balance == old(balance) - sum`
```

`old` does not take what the method can change: an array, a `Hash`, a `Set`, an object. Take a value from it:

```ruby
def push(items : Array(Int))
  ensures old(items) != items
  items << 1
end      # error: `old` cannot keep `Array(Int)`
```

`old(items.size)` is fine. A parameter in `ensures` is what was passed, even if the method has given its name another value.

`requires x != nil` does not make `x : Int?` an `Int` in the body. Write the type `Int` instead.

## `invariant`

It is written in the body of a class or an [actor](actors.md). Private methods and calls of the object to itself are not checked, so a method can break the condition for a while:

```ruby
class Range2
  from : Int
  to : Int
  invariant from <= to

  def move(n : Int)
    self.from += n
    self.to += n
  end

  def cut(n : Int)
    self.to -= n
  end
end

range = Range2.new(from: 1, to: 5)
range.move(10)
Range2.new(from: 2, to: 1)      # InvariantError: contract of `Range2` is broken: `invariant from <= to`
range.cut(9)                    # InvariantError: contract of `Range2` is broken after `Range2.cut`: `invariant from <= to`
```

- A write to a `writable` field from outside and an object from `JSON.parse` are checked too.
- `order.items << x` changes the array past the methods of the object: `invariant` sees it only after the next call.
- A subclass keeps the invariants of its parent. The `requires` and `ensures` of a method it overrides are not kept, but `super` checks them.
- A `struct` with fields, an `error`, a `mixin` and an `extend` cannot have an `invariant`. A [struct of one value](objects.md#one-value-inside-struct-orderidint) can.

## In an actor

`invariant` is checked after `spawn` and after every message. If a message breaks `requires`, only the caller stops: the method has not started, so the actor is alive and its data is the same. After a broken `ensures` or `invariant` the actor [falls](actors.md#when-an-actor-falls).

```ruby
actor Counter
  count : Int = 0
  invariant count >= 0

  def add(n : Int) : Int
    requires n != 0

    self.count += n
    count
  end
end

counter = Counter.spawn
puts counter.add(2)      # => 2
counter.add(0)           # RequiresError: contract of `Counter.add` is broken: `requires n != 0`
```

## What a condition can do

A condition is a `Bool`. It changes nothing, prints nothing, reads no input and raises no errors, and neither do the methods it calls. This is checked before the start:

```ruby
def check(n : Int) : Bool
  puts n
  n > 0
end

def half(n : Int) : Int
  requires check(n)
  n / 2
end      # error: `requires` must change nothing
```

If a call in a condition can raise an error, catch it there: `requires valid?(text) rescue false`.

## Random tests

[`dzyga test`](../cli.md#dzyga-test) calls every function with `ensures` and every public method of a class with `invariant` with random arguments. A broken contract is a failed test, and the report shows the simplest call that breaks it:

```ruby
def discount(sum : Int) : Int
  requires sum >= 0
  ensures result <= sum

  sum > 100 ? sum - 10 : 5
end

test "discount of a big sum" do
  assert discount(200) == 190
end
```

```text
✗ contract discount
✓ discount of a big sum

Failed:

1. contract discount (a.dzg:1)
broken by: discount(0)
a.dzg:3:3: EnsuresError: contract of `discount` is broken: `ensures result <= sum`
  ensures result <= sum
  ^^^^^^^^^^^^^^^^^^^^^

Tests: 2, failed: 1
```

- A function gets up to 100 calls. Arguments that do not fit `requires` are replaced, and so are those that stop the code with another error, like a division by zero.
- `rescue` does not hide a method that breaks its own `ensures` or `invariant`: the test still fails. A broken `requires` that the function catches is not a failure.
- The arguments are the same every time, so a test does not fail by chance. `dzyga test --seed 7` takes others, the same ones for every 7.
- Objects are made with `new`, `T` is `Int`. Every call starts with new constants and empty shared tables. `before` and `after` of `test_setup` do not run.
- A call has a limit of steps, so an endless loop does not stop the other tests.
- Contracts of the spins you use are checked in their own folders, not in your project.

Some functions cannot be called like this, and the report says why: `- contract save: not checked, it prints`. These are functions that print, write to the log, read input, call `exit` or use an actor, methods of actors, functions that take a block or a lambda, and those for which almost no arguments fit. Such a line is not a failure. A method without its own `ensures` gets no line.

## In a compiled program

[`dzyga build`](../cli.md#dzyga-build) compiles `requires` and `ensures` of functions and methods and `invariant` of classes. A broken contract stops the compiled program with the same text and place as in `dzyga run`. In a condition it understands the same as in other code, with blocks too: `requires items.all? { |i| i > 0 }`. There is no `rescue` yet.

`dzyga build` does not compile actors yet.

### Only `requires`

```bash
dzyga build --only-requires file.dzg
```

This program checks `requires`, but not `ensures` and `invariant`. Their conditions and `old(...)` are not computed at all, so they cost nothing. The option works for the whole program, and only `dzyga build` has it.

- A mistake that `ensures` or `invariant` would find goes unnoticed: the program goes on with a wrong result.
- A mistake in the condition itself, like a wrong name or type, is still an error of the build.
- Code in `ensures` that `dzyga build` cannot compile yet is not in the way.

## What is not there yet

`requires` cannot be turned off, and `dzyga run` and `dzyga test` always check everything. A [`stub`](tests.md) in a test replaces the method together with its contracts.
