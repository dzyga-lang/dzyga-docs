# Actors

An `actor` looks like a class, but its data belongs only to it. Nobody reads or changes its fields from outside. Everybody calls its methods, and it does one call at a time, from the start to the end.

```ruby
actor Counter
  name : String
  count : Int = 0

  def add(n : Int) : Int
    self.count += n
    count
  end
end

visits = Counter.spawn(name: "visits")
visits.add(2)
puts visits.add(3)      # => 5
puts visits             # => Counter
```

- `Counter.spawn(...)` starts an actor and gives a reference to it. The fields are written as in `new` of a class. An actor has no `new`.
- A call from outside is a message: the caller waits for the answer. Named arguments, default values, `raises` and `try` work as with a class.
- Its own methods call each other as usual: `add(1)` or `self.add(1)` inside the actor is not a message.
- There can be `private`, `lazy`, constants, `def self.`, nested types and [decorators](decorators.md). There is no inheritance and no `writable`.

## Fields are closed

If somebody needs a field, write a method for it. This holds for another actor of the same type too:

```ruby
actor Account
  balance : Int = 0
  owner : String = "Anya"

  def balance : Int
    balance
  end
end

account = Account.spawn(balance: 100)
puts account.balance       # => 100
account.owner              # error: `owner` is a field of actor `Account`
```

## Only copies go in and out

Arguments, answers and errors are copied together with everything inside them. A change on one side is not seen on the other:

```ruby
actor Basket
  items : Array(String) = []

  def add(item : String)
    items << item
  end

  def items : Array(String)
    items
  end
end

basket = Basket.spawn
basket.add("tea")
seen = basket.items
seen << "salt"
puts seen               # => ["tea", "salt"]
puts basket.items       # => ["tea"]
```

- A reference to an actor stays a reference to the same actor: it can be passed, returned and kept in a field.
- If one array is in a message twice, it is one array in the copy too.
- A method of an actor cannot take a block or `borrow`: neither can be copied. Blocks inside its methods work as usual.
- A lambda in a message is not supported yet and stops the program with a `panic`.

## Errors

An error from `raises` goes to the caller, and the actor works on:

```ruby
error NotEnough
  left : Int
end

actor Store
  tea : Int = 3

  def take(n : Int) : Int raises NotEnough
    raise NotEnough.new(left: tea) if n > tea
    self.tea -= n
  end
end

store = Store.spawn
begin
  try store.take(10)
rescue error : NotEnough
  puts "only #{error.left} left"
end
puts try store.take(1)
```

```text
only 3 left
2
```

A `panic` in an actor stops the whole program for now, and so does `exit`.

If an actor waits for an answer of another one, and that one calls the first actor back, nobody would ever answer. The program stops at this call:

```ruby
actor Ping
  def start(other : Pong)
    other.reply(self)
  end

  def done
  end
end

actor Pong
  def reply(other : Ping)
    other.done
  end
end

Ping.spawn.start(Pong.spawn)      # panic: actor `Ping` is busy
```

## What is not there yet

For now the caller always waits, so actors do not work at the same time. There is no `async`, no timeouts, no restart after a `panic`, no `single actor` and `main actor`. `include` in an actor, `extend` and `factory` for it answer `not supported yet`, and `dzyga build` does not compile actors.
