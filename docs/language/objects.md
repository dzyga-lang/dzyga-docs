# Classes, structs and modules

[Documentation](../../README.md) · previous: [Functions, blocks and lambdas](functions.md) · next: [`enum` and `in` branches](matching.md)

## Classes

```ruby
class Counter
  name : String
  count : Int = 0

  def increment(by : Int = 1)
    count += by
  end

  def to_s : String
    "#{name}: #{count}"
  end
end

clicks = Counter.new(name: "Clicks")
same = clicks
same.increment(by: 5)
puts clicks  # => Clicks: 5
```

- `new` is created for you, the fields are passed by name. A field without a default value is required.
- An object is passed by reference: `clicks` and `same` are one counter.
- Without its own `to_s` an object is printed as `Counter(name: "Clicks", count: 5)`.
- A field can be called `to_s` too, but only a `String`: `to_s : Int` is an error before the start.

## Fields

| Code | Read from outside | Change from outside |
|---|---|---|
| `name : String` | yes | no |
| `writable name : String` | yes | yes |
| `private name : String` | no | no |
| `lazy total : Int = sum` | yes | no |

```ruby
class User
  name : String
  writable theme : String = "light"
  email : String

  def email=(value : String)
    email = value.strip.downcase
  end

  def rename(name : String)
    self.name = name
  end
end

user = User.new(name: "Anya", email: " Anya@Example.com ")
user.theme = "dark"
user.rename("Anna")
user.name           # => "Anna"
user.email          # => "anya@example.com"
user.name = "Olya"  # error: field `name`
```

- A getter is `def email : String`, a setter is `def email=(value : String)`. `new` also writes through the setter.
- If a parameter has the same name as a field, the field is written with `self`.

`lazy` is computed on the first read and remembered:

```ruby
class Report
  prices : Array(Int)
  lazy total : Int = prices.sum
end

Report.new(prices: [10, 20]).total  # => 30
```

## `private`

```ruby
class Account
  owner : String

  def show : String
    "#{owner}: #{state}"
  end

  private

  balance : Int = 100

  def state : String
    balance > 0 ? "has money" : "empty"
  end
end

Account.new(owner: "Anya").show  # => "Anya: has money"
```

Everything below `private` is visible only inside the class, not even in a subclass. You can also hide a single thing: `private def state : String`.

## Class methods

```ruby
class User
  name : String

  def self.guest : User
    new(name: "guest")
  end
end

User.guest.name  # => "guest"
```

## Your own `new`

When an object is made not from its fields, write `def self.new`. `super(...)` in it creates the object and takes the fields by name:

```ruby
class User
  name : String
  private hash : String

  def self.new(name : String, password : String) : User
    super(name: name, hash: "#{name}:#{password.size}")
  end

  def password?(value : String) : Bool
    hash == "#{name}:#{value.size}"
  end
end

class Admin < User
  level : Int = 1
end

User.new("Anya", password: "secret").password?("secret")   # => true
Admin.new("Boss", password: "root", level: 5).level        # => 5
```

- It replaces the ready `new`: `User.new(name: "Anya", hash: "x")` is an error before the start.
- There is no object before `super`, so fields and methods cannot be used there. To work with the object after it, write `user = super(...)` and end with `user`.
- `super` is written once, right in the body: not in an `if`, a block or `begin`. `return` is not allowed.
- `new` can have `raises`, then the errors of `Page.new(1)` are caught or named like those of any call.
- A subclass takes the parameters of the parent's `new` and its own fields by name. It can have its own `new` with any parameters, `super(...)` in it takes the same as the ready one would.
- [`invariant`](contracts.md#invariant) is checked when the whole `new` has finished.
- A `struct`, an `error` and an actor cannot have their own `new`. `factory`, `JSON.parse`, and `private`, decorators, `&block`, `*rest` and `forall` at `new` are not supported yet.

## Inheritance

```ruby
class Animal
  name : String

  def voice : String
    "..."
  end
end

class Dog < Animal
  tricks : Int = 0

  def voice : String
    "woof#{super}"
  end
end

Dog.new(name: "Rex", tricks: 3).voice  # => "woof..."
```

`super` without parentheses calls the parent's method with the same arguments, `super(...)` with other ones.

### A more precise result

A method of an heir has the same parameters as in the parent. Its result can be more precise: anything that the parent's method could return.

```ruby
class Animal
  name : String

  def copy : Animal
    Animal.new(name: name)
  end
end

class Dog < Animal
  def copy : Dog
    Dog.new(name: name)
  end

  def bark : String
    "woof"
  end
end

rex = Dog.new(name: "Rex")
rex.copy.bark        # => "woof"
pet : Animal = rex
pet.copy             # => Dog(name: "Rex")
pet.copy.bark        # error: `Animal` has no method `bark`
```

- `Dog` fits instead of `Animal` or `Animal?`, `nil` instead of `Animal?`, any type instead of `Dynamic`, `(Dog, Int)` instead of `(Animal, Int?)`.
- `Int` does not fit instead of `Float`, and `Array(Dog)` instead of `Array(Animal)`.
- `super` has the type from the parent: in `Dog` it is an `Animal`.
- The same goes for operators, `def self.` and a getter for a field of the parent. A setter keeps the type of the field.

### A field with its own type in every class

An heir cannot change the type of a field: methods of the parent can write any `Animal` into it. If all classes are your own, take the type as a parameter:

```ruby
class Animal
  name : String
end

class Dog < Animal
  def bark : String
    "woof"
  end
end

class Owner(T)
  pet : T
end

class DogOwner < Owner(Dog)
  def call : String
    "#{pet.name}: #{pet.bark}"
  end
end

DogOwner.new(pet: Dog.new(name: "Rex")).call  # => "Rex: woof"
```

If classes with different pets have to be in one array, put [`abstract def pet : Animal` in a mixin](mixins.md#a-more-precise-type).

## Structs

A `struct` is declared like a class, but it is copied when assigned or passed, and compared by its fields.

```ruby
struct Point
  x : Int
  y : Int

  def +(other : Point) : Point
    Point.new(x: x + other.x, y: y + other.y)
  end
end

start = Point.new(x: 1, y: 2)
moved = start
moved.x = 10
start          # => Point(x: 1, y: 2)
start + moved  # => Point(x: 11, y: 4)

start.with(x: 5)                  # => Point(x: 5, y: 2)
start == Point.new(x: 1, y: 2)    # => true
```

`with` returns a copy where only the named fields are different.

### One value inside: `struct OrderId(Int)`

`struct OrderId(Int)` is a type of its own with one `Int` inside. The numbers of an order and of a user cannot be mixed up any more:

```ruby
struct OrderId(Int)
struct UserId(Int)

def link(id : OrderId) : String
  "/orders/#{id}"
end

id = OrderId.new(5)
puts id             # 5
puts [id]           # [OrderId(5)]
puts link(id)       # /orders/5
puts id.value + 1   # 6
```

```ruby
struct OrderId(Int)
struct UserId(Int)
def link(id : OrderId) : String
  "/orders/#{id}"
end

link(5)              # error: expected `OrderId`, but this is `Int`, write `OrderId.new(...)`
link(UserId.new(5))  # error: expected `OrderId`, but this is `UserId`
OrderId.new(5) + 1   # error: `+` does not work with `OrderId` and `Int`
```

- The value is `value`. It never changes: make a new one with `OrderId.new(6)`.
- `==`, `hash` and a key of a `Hash` work at once. Nothing else is taken from the type inside: `+`, `<=>` and methods are written in the body if they make sense.
- In JSON it is just the value, `5`, and `include Json` is not needed.
- In a branch: `in OrderId(0) then ...`, `in OrderId(n) then ...`.
- Any type can be inside: `struct Tags(Array(String))`, `struct Owner(UserId)`, `struct Nick(String?)`.
- After `dzyga build` it costs the same as the value itself.

A body with a deeper indent is for methods, `include` and `invariant`. There are no other fields in it:

```ruby
struct Email(String)
  invariant value.include?("@")

  def domain : String
    value.split("@")[1]
  end

  def self.parse(text : String) : Email
    new(text.strip)
  end
end

puts Email.parse(" anya@example.com ").domain  # example.com
```

`Email.new("anya")` is an [`InvariantError`](contracts.md), and so is such a text from `JSON.parse`. One name in parentheses can also be a [type parameter](generics.md): in `struct Box(T)` with a field `item : T` it is.

## Your own operators

In a `class` or `struct` you can define `+`, `-`, `*`, `/`, `%`, `==`, `<=>`, `[]`, `[]=` and `<<`. `!=` comes from `==`, and `<`, `<=`, `>`, `>=` come from `<=>`. Together with `==` you also have to write `hash`.

```ruby
struct Version
  major : Int

  def <=>(other : Version) : Int
    major <=> other.major
  end
end

Version.new(major: 1) < Version.new(major: 2)  # => true
```

### Order

`<=>` returns a number: less than zero if the object goes before the other one, zero if they are equal. `sort`, `max` and `min` of an array use it too.

`include Comparable` is a ready [mixin](mixins.md) that makes `<=>` obligatory and gives a common name to everything that has an order. `Int`, `Float` and `String` have it from the start:

```ruby
struct Price
  include Comparable
  cents : Int

  def <=>(other : Price) : Int
    cents <=> other.cents
  end

  def to_s : String
    "#{cents / 100} UAH"
  end
end

def larger(a : Comparable, b : Comparable) : Comparable
  a > b ? a : b
end

prices = [Price.new(cents: 700), Price.new(cents: 200)]
puts prices.sort                    # [2 UAH, 7 UAH]
puts prices.max!                    # 7 UAH
puts larger(prices[0], prices[1])   # 7 UAH
puts larger("a", "b")               # b
```

Values of different types cannot be compared: `larger(prices[0], 5)` is a `TypeError`. The name `Comparable` is not taken, a program can have its own.

## Modules

A `module` groups functions, constants and types. In a module you write just `def`, without `self`.

```ruby
module Shop
  CURRENCY = "UAH"

  def format(price : Int) : String
    "#{price} #{CURRENCY}"
  end

  class Item
    name : String
    price : Int

    def to_s : String
      "#{name}: #{format(price)}"
    end
  end
end

Shop::CURRENCY                               # => "UAH"
Shop.format(50)                              # => "50 UAH"
puts Shop::Item.new(name: "Tea", price: 120) # => Tea: 120 UAH
```

Constants and types are taken with `::`, functions with a dot. A name is looked up from the inside out, so both `format` and `CURRENCY` are visible inside `Item`. A module cannot be mixed into a class: there are [mixins](mixins.md) for that.

### From the top: `::Http`

A name nearby hides the same name at the top of the program. `::` in front skips the names nearby:

```ruby
module Http
  def get : String
    "http"
  end
end

module Billing
  module Http
    LIMIT = 5
  end

  def load : String
    ::Http.get
  end
end

Billing.load # => "http"
```

Without `::` this is an error, and it offers `::Http`. The same works everywhere a name can be written: `::Http::Client.new`, `x : ::Http::Client`, `class Mine < ::Http::Client`, `include ::Http::Named`, `rescue e : ::Http::Timeout`.
