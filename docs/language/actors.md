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
- A call from outside is a message: the caller waits for the answer. To go on without waiting, use [`async`](#not-waiting-async). Named arguments, default values, `raises` and `rescue` work as with a class.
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
- A lambda or a `Future` in a message is not supported yet and is a `TypeError`.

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
  store.take(10)
rescue error : NotEnough
  puts "only #{error.left} left"
end
puts store.take(1)
```

```text
only 3 left
2
```

An error that nobody caught in an actor is a [fall](#when-an-actor-falls). `exit` in an actor stops the whole program.

If an actor waits for an answer of another one, and that one calls the first actor back, nobody would ever answer. The program stops at this call at once:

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

Ping.spawn.start(Pong.spawn)      # ActorDown: Ping is down: actor `Ping` is busy
```

## Not waiting: `async`

`acc.async.name(...)` sends the message and goes on at once. It gives a `Future`, and `await` waits for the answer:

```ruby
error NotFound
end

actor Users
  names : Array(String) = ["Anya", "Oleh"]

  def find(id : Int) : String raises NotFound
    names[id] ?? raise NotFound
  end

  def add(name : String)
    puts "added #{name}"
    names << name
  end
end

users = Users.spawn

first = users.async.find(0)
second = users.async.find(1)
puts first.await         # => Anya
puts second.await        # => Oleh

users.async.add("Ira")       # nobody needs the answer
puts "sent"                  # => sent
puts users.find(2)
```

```text
Anya
Oleh
sent
added Ira
Ira
```

- Arguments are copied when the message is sent.
- An actor takes its messages one by one, in the order they were sent. An ordinary call goes after them.
- `await` can be called again, it gives the same answer.
- An actor can send a message to itself: `self.async.step` runs after the current one.
- An actor cannot have its own method, field or constant `async`.

### Errors

Everything that can go wrong comes to `await`: errors from `raises`, a broken `requires`, a [fall](#when-an-actor-falls) of the actor. So `rescue` stands there and not at `async`:

```ruby
actor Calc
  def div(n : Int) : Int
    10 / n
  end
end

calc = Calc.spawn
answer = calc.async.div(0)
puts (answer.await rescue -1)    # => -1
```

If nobody calls `await`, the error goes to the log, and the sender works on: `[error] async failed name="Account.withdraw" error="NotEnoughMoney" at="main.dzg:3:5"`. If the actor falls, there is only the usual record `actor down`. It starts again and takes the next messages.

### The type

The type is `Future(T)`, where `T` is what the method gives. It does not say which errors there can be, so with a written type `await` can raise any error:

```ruby
actor Counter
  n : Int = 0

  def add(by : Int) : Int
    self.n += by
  end
end

def sum(answers : Array(Future(Int))) : Int raises Error
  answers.map { |answer| answer.await }.sum
end

counter = Counter.spawn
puts sum([counter.async.add(1), counter.async.add(1)])    # => 3
```

### The queue

- The queue of an actor holds 1000 messages. If it is full, the sender waits, with `async` too.
- When the code of a file ends, the program waits until the actors have taken all messages, and then [they stop](#the-end-on_stop). So does each part of a test and each input of the console. After an error that nobody caught or `exit` it does not wait.
- Before `gets` in the code of a file the messages that were sent are done too.

For now everything runs in one thread. An actor takes its messages when somebody needs it: at `await`, at an ordinary call, when the queue is full and at the end. So `async` does not make a program faster yet.

## How long the caller waits

A call of an actor waits for the answer for 5 seconds, and the time in the queue counts. After that the caller gets an `ActorTimeout`. `within` says another time:

```ruby
actor Report
  def build : Int
    42
  end
end

report = Report.spawn
puts report.within(30.seconds).build                  # => 42
puts report.within(30.seconds).async.build.await      # => 42
```

A `rescue` around the call catches it the same way as a [fall](#when-an-actor-falls). `ActorError` is the parent of both errors:

```ruby
shared Trays : Table(String, Int)

actor Printer
  printed : Int = 0

  def print(pages : Int) : Int
    while (Trays["paper"] ?? 0) < pages
    end
    self.printed += pages
  end

  def printed : Int
    printed
  end
end

printer = Printer.spawn
text = begin
  printer.within(1.seconds).print(50).to_s
rescue e : ActorTimeout
  e.message
end
puts text                    # => Printer did not answer in 1 second

Trays["paper"] = 100
puts printer.printed         # => 50
```

- The actor does not fall. It goes on with the message from the same place when somebody needs it again, and the next messages wait for that. So here `printed` is already 50.
- `rescue ActorDown` does not catch `ActorTimeout`, and the other way round. `rescue Error` and `rescue` at the end of a line catch both. To pass it on, write `raises ActorTimeout` or `raises Error`.
- With `async` the time goes from `await`. An answer that is ready always comes. After an `ActorTimeout` you can call `await` again.
- If the queue is full for all this time, the message is not sent, and its `await` gives `ActorTimeout`.
- `spawn` has no limit. While an actor is starting inside the call, or `finally` runs after an error, the caller waits for the end of that.
- `gets` and other long operations of the language end first, and only then the caller gets the error.
- The end of a program does not wait for an actor that has not answered in time. Its messages go to the log: `[error] async failed name="Printer.print" error="the program has ended before the answer"`.
- `within` takes a [`Duration`](../api/Int.md#seconds--duration) of at least a second. An actor cannot have its own `within`.

## The end: `on_stop`

The language calls `on_stop` of each actor when the program stops. It is the place to save the state:

```ruby
shared Saved : Table(String, Int)

actor Counter
  value : Int = 0

  def add(n : Int)
    self.value += n
  end

  def on_stop
    Saved["counter"] = value
    puts "saved #{value}"
  end
end

counter = Counter.spawn
counter.async.add(2)
puts "end"
```

```text
end
saved 2
```

- It runs at the end of the program, after `exit`, SIGTERM and Ctrl+C. After an error that nobody caught it does not run: the state may be wrong.
- The actor that has started last stops first. So an actor that yours has called in `on_start` still answers in `on_stop`. A call of an actor that has already stopped gives `ActorDown`.
- An actor that was interrupted in the middle of a message, by `exit` or by [the end of the waiting time](#how-long-the-caller-waits), has no `on_stop`. The log says so: `[error] actor not stopped name="Counter" error="its message has not ended"`.
- An error in `on_stop` is only a record in the log, the others still stop. `exit 4` in it changes the exit code.
- `on_stop` takes nothing, gives nothing and has no `raises`. Your code cannot call it.
- In a test it runs after the `after` of `test_setup`, if the test has passed. In the console it runs at the end of the console.

After SIGTERM and Ctrl+C the message that is being processed ends first. Then the code of the file stops there, its `finally` runs, the messages that are already sent are processed, and all `on_stop` run. A message that an actor sends to itself after the signal is not taken, and [timers](#later-and-again-after-and-every) do not fire. The exit code is 143 after SIGTERM and 130 after Ctrl+C. The second signal ends the program at once. A program without actors always ends at once, and so does one under `dzyga run --watch`.

All this can take 30 seconds. If it is not enough, the program ends with code 1, and the log has a record about each message and each `on_stop` that did not end.

## When an actor falls

An error in the code that leaves a method, like a division by zero, makes the actor fall. The one who waits for the answer can catch that with `rescue`, and then the actor starts again from its first state:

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

- The error is `ActorDown`, it has only `message`. `rescue ActorDown`, `rescue ActorError`, `rescue Error` and `rescue` at the end of a line catch it, also in a function above.
- An actor that catches the error itself does not fall.
- Without a `rescue` the one who waits falls too. If it is the program, the program stops.
- An error of the caller itself is not a fall and keeps its name: in an argument, in its own method, in a broken `requires`.
- A fall does not have to be named in `raises`. To pass it on as an error, write `raises ActorDown` or `raises Error`:

```ruby
actor Calc
  def div(n : Int) : Int
    10 / n
  end
end

def half(calc : Calc) : Int raises ActorDown
  calc.div(0)
end

puts (half(Calc.spawn) rescue 7)    # => 7
```

Every fall is written to the [log](../api/functions.md#loginfotext-name-value--nil), even a caught one: `[error] actor down name="Calc" error="division by zero" at="main.dzg:3:5"`. To send it somewhere, write [`on_error`](errors.md#errors-that-nobody-caught-on_error).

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

The owner of an actor is the actor whose code called `spawn`. For the code of a file, a test and the console it is the program, and also for an actor from [`Root.spawn`](#rootspawn). When the owner falls, all its actors stop for good, and if it starts again, it can create new ones in `on_start`. A call of a stopped actor is an `ActorDown` with the text `Cart has stopped`, without a `rescue` it stops the caller.

### The limit

An actor starts again three times in 5 seconds at most. After the fourth fall it stops for good, and its owner falls, even if each fall was caught. No `rescue` on the way catches this. If the owner is the program, the program stops:

```ruby
actor Calc
  def div(n : Int) : Int
    10 / n
  end
end

calc = Calc.spawn
(1..3).each { |n| calc.div(0) rescue 0 }
calc.div(0) rescue 0    # ActorError: `Calc` has fallen 4 times in 5 seconds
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

After a fall it starts again, as any actor. Its owner is the program, no matter who called it first, so after the fourth fall in 5 seconds the program stops. [`supervisor Root`](#rules-for-falls-supervisor) changes this limit.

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
end    # ZeroDivisionError: division by zero
```

### `main actor`

`main actor Ui` works the same way, but a program can have only one. It is meant for the interface, which has to work in the main thread. For now it runs in the same thread as all the other actors, and this is not the main thread of the process.

## One for each key: `key`

`key user_id : Int` gives every actor a key. `Wallet.at(5)` is always the same actor, the first `at` starts it:

```ruby
shared Balances : Table(Int, Int)

actor Wallet
  key user_id : Int
  idle_stop 10.minutes

  balance : Int = 0

  def on_start
    self.balance = Balances[user_id] ?? 0
  end

  def add(n : Int) : Int
    self.balance += n
  end

  def on_stop
    Balances[user_id] = balance
  end
end

Wallet.at(5).add(10)
Wallet.at(6).add(1)
puts Wallet.at(5).add(20)    # => 30
```

- The key is an `Int` or a `String`. Methods read it as a field and cannot change it. The other fields need default values: `at` gives only the key.
- `spawn` and `new` of such an actor, `Root.spawn(Wallet)`, `child Wallet` and `pool Wallet` are errors.
- `at` waits for `on_start`. The owner is `Root`, so the fall of the one who was the first to call `at` does not stop the actor.
- After a fall it starts again with the same key. [Over the limit](#the-limit) only it stops: its calls give `ActorDown` until the next `at` starts it again.
- Each test has its own actors.

### `idle_stop`

`idle_stop 10.minutes` stops an actor that nobody has called for that long. `on_stop` runs, and the state is gone. The next `at` or a call by an old reference starts the actor again with the same key, so save what you need in `on_stop` and read it in `on_start`.

- Write a number with `seconds` or `minutes`. Without `idle_stop` the actor lives until the end of the program.
- The time goes from the end of the last message or `at`. A busy actor does not stop. Its own `every` and `after` do not count: they are gone when it stops and begin again when it starts.
- The actors that it has started stop together with it, and it does not stop while one of them is busy.
- The program does not wait for `idle_stop` at its end: `on_stop` runs anyway.
- The time is checked when the code of a file calls an actor, takes one with `at`, calls `gets` or waits for a timer. Code of an actor checks only the actor that it calls. So `on_stop` may run later than the time says.

## Rules for falls: `supervisor`

`supervisor Root` says which actors the program needs and what happens when they fall. It stands directly in a file, and a program has only one:

```ruby
single actor Prices
  usd : Int = 40

  def on_start
    puts "prices are ready"
  end

  def usd : Int
    usd
  end
end

single actor Shop
  sold : Int = 0

  def on_start
    puts "the shop is open"
  end

  def sell(count : Int) : Int
    self.sold += count
    sold * Prices.usd
  end

  def average(people : Int) : Int
    sold / people
  end
end

supervisor Root
  restart :rest
  limit 3, within: 5.seconds

  child Prices
  child Shop
end

puts Shop.sell(2)
puts (Shop.average(0) rescue 0)
puts Shop.sell(1)
```

```text
prices are ready
the shop is open
80
the shop is open
0
40
```

- `child Metrics` is for a `single actor` or a `main actor`. It starts on the line of the supervisor and not on its own, in the order of the lines. If the supervisor is in another file of the project, its actors start before the first command.
- An actor that was called earlier starts at that call. In tests and in the console of a project only the one that is needed starts.
- If one of them cannot start the first time, the program stops.

### Who starts again: `restart`

| Line | Who starts again after a fall |
|---|---|
| `restart :one` | only the fallen actor. The same without this line |
| `restart :all` | all actors from `child` and `pool` |
| `restart :rest` | the fallen one and those on the lines below it |

The others stop at once, together with the actors they own, and start again when the fall is caught, in the order of the lines. Their state is new too. They have not fallen, so the log says nothing about them and `limit` does not count this. If one of them was waiting for the answer of the fallen actor, it falls too, and a `rescue` inside it does not help.

Actors that are not written in `child` and `pool` are not touched.

### How many times: `limit`

`limit 1, within: 60.seconds` allows one new start in 60 seconds. Without this line it is three in 5 seconds. When an actor falls more often, the program stops, even if each fall was caught. `limit 0, within: 5.seconds` stops it at the first fall.

It works for `child`, for each actor of a `pool`, for every `single actor` and for `Root.spawn`. Actors that your code starts with `Account.spawn` keep three in 5 seconds.

### Several equal actors: `pool`

`pool Mailer, size: 4` keeps four actors `Mailer`, and a call by the name goes to a free one:

```ruby
actor Mailer
  sent : Int = 0

  def send : Int
    self.sent += 1
  end
end

supervisor Root
  pool Mailer, size: 2
end

letters = (1..4).map { |i| Mailer.async.send }
puts letters.map { |letter| letter.await }    # => [1, 1, 2, 2]
```

- An actor is free if it has not fallen and is not in the middle of a message. The one with the shortest queue answers. If all of them wait for this very call, it is a `DeadlockError`, like a call of a busy actor.
- Each one has its own state. **For now everything runs in one thread, so a `pool` does not make a program faster.** It helps when one of its actors is busy or has fallen. Do not rely on which one answers: this will change with threads.
- It is an ordinary `actor` where every field has a default value or `lazy`, without `def self.`.
- `m = Mailer` is an error, because the name is not one actor. `Mailer.spawn` starts one more that is not in the pool.

### Its own `on_error`

[`on_error`](errors.md#errors-that-nobody-caught-on_error) in a file gets all errors that nobody caught. `on_error Billing do` in `supervisor Root` takes the errors of one actor to another place, and then the common one does not get them:

```ruby
single actor Metrics
  def average(sum : Int, count : Int) : Int
    sum / count
  end
end

single actor Billing
  def pay(sum : Int, parts : Int) : Int
    sum / parts
  end
end

on_error do |e, place, actor|
  puts "common: #{actor ?? "-"}"
end

supervisor Root
  child Metrics
  child Billing

  on_error Billing do |e|
    puts "call somebody: #{e.message}"
  end
end

Metrics.average(10, 0) rescue 0
Billing.pay(10, 0) rescue 0
```

```text
common: Metrics
call somebody: division by zero
```

- Parameters, the body and the rules are the same. If you need both places, write a function and call it from both blocks.
- Any actor of the program can stand there, not only one from `child`, no matter who started it. An actor has only one such block.
- Without a common `on_error` the other errors go only to the log.

### `Root.spawn`

`Root.spawn(Account, balance: 100)` is the same as `Account.spawn(balance: 100)`, but the actor does not stop together with the one who started it. It works without a `supervisor` in the program too:

```ruby
actor Cart
  count : Int = 0

  def add : Int
    self.count += 1
  end
end

actor Shop
  def cart : Cart
    Root.spawn(Cart)
  end

  def fail : Int
    1 / 0
  end
end

shop = Shop.spawn
cart = shop.cart
cart.add
shop.fail rescue 0
puts cart.add    # => 2
```

If it falls too many times, only this actor stops, and the program works on. The last record in the log says `will not start again`.

If the program has its own `class Root` or `module Root`, `Root.spawn` is its method.

## Later and again: `after` and `every`

`every` in the body of an actor runs its code again and again, `after` runs it once:

```ruby
actor Pinger
  count : Int = 0

  every 1.seconds do
    self.count += 1
    puts "ping #{count}"
    exit if count == 2
  end

  def remind(text : String)
    after 1.seconds do
      puts text
    end
  end
end

pinger = Pinger.spawn
pinger.remind("tea")
puts "end of the code"
```

```text
end of the code
ping 1
tea
ping 2
```

- **The program works while a living actor has `every` or an `after` that has not run yet.** To end it, call `exit` or press Ctrl+C: [actors still stop in order](#the-end-on_stop).
- The time is a [`Duration`](../api/Int.md#seconds--duration): `5.seconds`, `1.minutes` or your own field. For `every` it is more than zero. `after 0.seconds` runs right after the current message.
- `every` stands only in the body, `after` in the body and in methods. In a method it sees the variables of the method. It cannot be cancelled.
- The time of the timers in the body goes from the end of `on_start`, and `every` runs for the first time after its time, not at once.
- It is an ordinary message, so it never interrupts another one, nor the code of the file. While that code is busy, a timer waits: it runs before the next call of its actor, before `gets` or at the end of the code. While the program waits in `gets`, timers do not run.
- If an `every` is late, the missed turns are skipped, and it runs once.
- `return` ends only this turn. An error that nobody caught makes the actor fall.
- After a fall the timers are gone. When the actor starts again, those from the body start from the beginning, and an `after` from a method does not come back.
- A test and an input of the console do not wait for timers. Put the code of a timer in a method, then a test can call it.
- An actor cannot have its own method or field `after`.

## Events: `on` and `Events.publish`

`Events.publish` sends an object to every actor that has `on` with its type. The one who publishes does not know who listens:

```ruby
struct RateChanged
  rate : Int
end

actor Wallet
  owner : String
  dollars : Int

  on RateChanged do |event|
    puts "#{owner}: #{dollars * event.rate}"
  end
end

Wallet.spawn(owner: "Anna", dollars: 10)
Wallet.spawn(owner: "Ivan", dollars: 5)
Events.publish(RateChanged.new(rate: 40))
puts "sent"
```

```text
sent
Anna: 400
Ivan: 200
```

- An event is an object of your class or struct. `on Changed` also gets objects of the children of `Changed`.
- It works like [`async`](#not-waiting-async) for every actor, in the order they have started: nobody waits, and each one gets its own copy.
- Only the actors that are running now get it. If there are none, nothing happens.
- After a fall the events that are already in the queue stay there.
- The parameter can be left out: `on RateChanged do`.
- Your own `Events` is more important than this one.

## What is not there yet

For now actors do not work at the same time: everything runs in one thread. [`parallel_map`](../api/Enumerable.md#parallel_maplimit-n--element----array) runs its blocks one after another too. A `supervisor` can only be `Root`. `include` in an actor, `extend` and `factory` for it and `stub` of its methods answer `not supported yet`, and `dzyga build` does not compile actors.
