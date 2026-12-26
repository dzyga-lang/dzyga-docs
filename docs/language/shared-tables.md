# Shared tables

A shared table keeps values by key for the whole program. Every function and every [actor](actors.md) sees the same table: a cache, a list of sessions, a dictionary.

```ruby
class User
  writable name : String
  writable visits : Int = 0
end

shared Sessions : Table(String, User)

Sessions["k1"] = User.new(name: "Anya")
puts Sessions["k1"]?.name       # => Anya
puts Sessions["k2"] == nil      # => true
puts Sessions.size              # => 1
```

- It is declared directly in a file or in a module: `shared Name : Table(K, V)`. The name starts with a capital letter. From outside a module it is `Shop::Stock`.
- The table is empty when the program starts and lives until the end. An actor that wrote to it can fall, the data stays.
- There may be no such key, so a read gives `V?`.
- Every test starts with an empty table. In the console it lives between inputs.

## Only copies go in and out

The rules are the same as for [messages to actors](actors.md#only-copies-go-in-and-out). To change what is in the table, read it, change the copy and write it back:

```ruby
class User
  writable name : String
  writable visits : Int = 0
end

shared Sessions : Table(String, User)

def visit(key : String)
  user = Sessions[key]
  return if user == nil
  user.visits += 1
  Sessions[key] = user
end

user = User.new(name: "Anya")
Sessions["k1"] = user
user.name = "Boris"
puts Sessions["k1"]?.name       # => Anya
visit("k1")
puts Sessions["k1"]?.visits     # => 1
```

- A change right after a read would be lost, so it is an error: `Tags["a"] << "x"`.
- A reference to an actor stays a reference to the same actor.
- A lambda in a table is not supported yet.

## One key, one operation

A read, a write and `delete` of one key happen as a whole. Two operations do not: another actor can write in between. So there is no `+=` and no `??=`:

```ruby
shared Hits : Table(String, Int)

Hits["home"] += 1       # error: a shared table has no `+=`
```

## A new value from the old one: `update`

`update` reads a value, calls the block and writes what it gives. All of it is one operation, so many actors can count by the same key and nothing is lost:

```ruby
shared Hits : Table(String, Int)

puts Hits.update("home") { |old| (old ?? 0) + 1 }    # => 1
puts Hits.update("home") { |old| (old ?? 0) + 1 }    # => 2
```

- `old` is a copy of the value, or `nil` if there is no such key. Its type here is `Int?`.
- The block runs once and gives the new value. `update` returns it.
- If the block ends with an error, `break` or `return`, nothing is written and the error goes on. `next 5` gives the new value. If the block can raise an error, write `try` or `rescue`, as with `map`.
- In a `Table(String, String?)` the block can give `nil`: the key stays and its value is `nil`. Only `delete` removes a key.

Everyone else waits for the table until the block ends. So the block cannot use shared tables, even this one, call or start other actors, wait for them, publish events or call `gets`. The functions that it calls cannot either:

```ruby
shared Hits : Table(String, Int)
shared Prices : Table(String, Int)

Hits.update("a") { |old| Prices["a"] ?? 0 }    # error: it uses shared table `Prices`

price = Prices["a"] ?? 0
Hits.update("a") { |old| price }
```

- Usually this is an error before the program starts. In a lambda from a variable, in a passed `&block` and in a dynamic file it is a `CallError`.
- Fields and methods of the actor whose method calls `update` can be used.
- [The time of a call](actors.md#how-long-the-caller-waits) does not stop the block: `ActorTimeout` comes when the value is written. So a block must be short, and an endless loop in it stops only together with the program.

## Methods

| Method | What it gives |
|---|---|
| `Hits[key]` | a copy of the value or `nil` |
| `Hits[key] = value` | writes a copy |
| `Hits.update(key) { \|old\| ... }` | writes what the block gives, returns it |
| `Hits.key?(key)` | whether there is such a key |
| `Hits.delete(key)` | removes the key, gives its value or `nil` |
| `Hits.keys`, `Hits.values` | new arrays with copies, in the order of adding |
| `Hits.size`, `Hits.empty?` | the number of keys, whether there are none |

There are no other methods. To go over a table, take its keys. The table can be changed on the way:

```ruby
shared Hits : Table(String, Int)

Hits["home"] = 3
Hits["about"] = 0
for page in Hits.keys
  Hits.delete(page) if Hits[page] == 0
end
puts Hits.keys          # => ["home"]
```

## The table is not a value

Its name can only be followed by `[ ]` or a method. It cannot be put into a variable, passed or printed:

```ruby
shared Hits : Table(String, Int)

puts Hits               # error: `Hits` is a shared table, not a value
```

`Table` is written only in this declaration, the type of an ordinary table is [`Hash`](../api/Hash.md).

## Keys

A key can be the same as in a `Hash`. An object needs its own `==` and `hash`: the table has a copy, and without them the copy is not equal to the object. An actor can be a key as it is.

## What is not there yet

There is no limit of size and no time after which a key goes away. `dzyga build` does not compile shared tables.
