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
- Data that many actors need can lie in a [shared table](shared-tables.md).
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

A `panic` in an actor is a [fall](#when-an-actor-falls). `exit` in an actor stops the whole program.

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

## When an actor falls

A `panic` in a method makes the actor fall. The one who waits for the answer can catch that with `rescue`, and then the actor starts again from its first state:

```ruby
actor Calc
  count : Int = 0

  def div(n : Int) : Int
    self.count += 1
    10 / n
  end

  def count : Int
    count
  end
end

calc = Calc.spawn
calc.div(5)
puts calc.count                 # => 1
puts (calc.div(0) rescue -1)    # => -1
puts calc.count                 # => 0

text = begin
  calc.div(0).to_s
rescue e : ActorDown
  e.message
end
puts text                       # => Calc is down: division by zero
```

- The error is `ActorDown`, it has only `message`. `rescue ActorDown`, `rescue Error` and `rescue` at the end of a line catch it.
- The `rescue` must be in the same function as the call. Blocks belong to the function, lambdas do not.
- Without a `rescue` the one who waits falls too. If it is the program, the program stops.
- `rescue` does not catch a `panic` of the caller itself: in an argument, in its own method, in a broken `requires`.
- A call of an actor needs no `try` because of a fall. To pass the fall on as an error, write `raises ActorDown` or `raises Error`, then `try` is needed:

```ruby
actor Calc
  def div(n : Int) : Int
    10 / n
  end
end

def half(calc : Calc) : Int raises ActorDown
  try calc.div(0)
end

puts (half(Calc.spawn) rescue 7)    # => 7
```

Every fall is written to the [log](../api/functions.md#loginfotext-name-value--nil), even a caught one: `[error] actor down name="Calc" error="division by zero" at="main.dzg:3:5"`.

## Starting again

The actor gets its fields again: a copy of what was in `spawn` and default values, which are computed anew. Old references lead to the same actor. It starts after `finally` and before the first command of `rescue`.

`on_start` runs after `spawn` and each time the actor starts again:

```ruby
actor Greeter
  name : String

  def on_start
    puts "#{name} is ready"
  end

  def fail : Int
    1 / 0
  end
end

greeter = Greeter.spawn(name: "Anya")
greeter.fail rescue 0
```

```text
Anya is ready
Anya is ready
```

- `on_start` has no parameters, no result and no `raises`, and only the language calls it. An error that nobody caught in it makes the actor fall.
- If an actor falls while `spawn` is running, `spawn` gives `ActorDown`, and there is no second attempt.

### The owner

The owner of an actor is the actor whose code called `spawn`. For the code of a file, a test and the console it is the program. When the owner falls, all its actors stop for good, and if it starts again, it can create new ones in `on_start`. A call of a stopped actor is an `ActorDown` with the text `Cart has stopped`, without a `rescue` it is a `panic`.

### The limit

An actor starts again three times in 5 seconds at most. After the fourth fall it stops for good, and its owner falls, even if each fall was caught. If the owner is the program, the program stops:

```ruby
actor Calc
  def div(n : Int) : Int
    10 / n
  end
end

calc = Calc.spawn
(1..3).each { |n| calc.div(0) rescue 0 }
calc.div(0) rescue 0    # panic: `Calc` has fallen 4 times in 5 seconds
```

## One for the whole program

`single actor` is an actor that the whole program shares: a counter, a cache, a connection. Nobody calls `spawn`, the language starts it itself, and everybody calls it by its name:

```ruby
single actor Metrics
  counts : Hash(String, Int) = {}

  def increment(name : String) : Int
    counts[name] = (counts[name] ?? 0) + 1
  end

  def [](name : String) : Int
    counts[name] ?? 0
  end
end

def login(name : String)
  Metrics.increment("login")
  puts "hello, #{name}"
end

login("Anya")
login("Petro")
puts Metrics["login"]    # => 2
```

- It is declared directly in a file or in a module. Every field needs a default value or `lazy`. `def self.` is an error: `Metrics.name` already calls a method of the actor.
- The name is a reference to the actor: it can be passed, `log(Metrics)`, and kept, `m = Metrics`. The fields are closed, as in any actor.
- If it needs only values by key, a [shared table](shared-tables.md) is enough.

### When it starts

It starts in the place where it is declared, once, even if nobody calls it. If it is called earlier, it starts at that call. Actors from other files of the project start before the first command:

```ruby
puts "first"

single actor Cache
  def on_start
    puts "cache is ready"
  end
end

puts "second"
```

```text
first
cache is ready
second
```

In tests and in the console of a project nobody runs the files, so it starts at the first call. Every test gets its own actor, nothing is left from the previous one. In the console it lives between inputs.

### When it falls

After a fall it starts again, as any actor. Its owner is the program, no matter who called it first, so after the fourth fall in 5 seconds the program stops.

If it cannot start the first time, the program stops at once, and `rescue` does not catch this:

```ruby
single actor Rates
  usd : Int = 0

  def on_start
    usd = 1 / usd
  end

  def usd : Int
    usd
  end
end    # panic: division by zero
```

### `main actor`

`main actor Ui` works the same way, but a program can have only one. It is meant for the interface, which has to work in the main thread. For now it runs in the same thread as all the other actors, and this is not the main thread of the process.

## What is not there yet

For now the caller always waits, so actors do not work at the same time. [`parallel_map`](../api/Enumerable.md#parallel_maplimit-n--element----array) runs its blocks one after another too. There is no `async`, no timeouts, no `supervisor` with its own limit. `on_stop` and `include` in an actor, `extend` and `factory` for it and `stub` of its methods answer `not supported yet`, and `dzyga build` does not compile actors.
