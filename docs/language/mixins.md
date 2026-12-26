# Mixins

A class has one parent, and a struct has none. A `mixin` is for code that several types need: fields and methods that a type takes with `include`.

```ruby
mixin Tagged
  tags : Array(String) = []

  def tag(name : String)
    tags << name
  end

  def tagged?(name : String) : Bool
    tags.include?(name)
  end
end

class Room
  include Tagged
  name : String
end

room = Room.new(name: "kitchen")
room.tag("warm")
puts room.tagged?("warm")      # true
puts room.tags                 # ["warm"]
```

- `include` stands in the body of a class, a struct or another mixin. A type can have several, each one once.
- A mixin has only fields, methods and `include`. Constants, `def self.` and nested types are not allowed in it.
- The fields go into `new` like the fields of a parent: first the parent, then the mixins in the order of `include`, then the own ones.
- A field is read by its name and written through `self`: `self.count = 0` or `count += 1`.
- The same field in two mixins is an error.

## What a mixin needs from a type

A mixin sees only its own names, the names of the mixins it includes and the functions around it. If it needs a method from the type, it asks for it with `abstract def`:

```ruby
mixin Shape
  abstract def area : Int

  def bigger?(other : Shape) : Bool
    area > other.area
  end
end

struct Square
  include Shape
  side : Int

  def area : Int
    side * side
  end
end

class Room
  include Shape
  area : Int
end

puts Room.new(area: 20).bigger?(Square.new(side: 3))    # true
```

A field works too, as `area` in `Room`. A type without the method does not start:

```ruby
mixin Shape
  abstract def area : Int
end

struct Line
  include Shape
  length : Int
end                            # error: struct `Line` has no method that mixin `Shape` needs: `def area : Int`
```

### A more precise type

The method or the field of the type can be more precise than `abstract def`. The mixin sees an `Animal`, and everybody who has a `DogOwner` sees a `Dog`:

```ruby
class Animal
  name : String
end

class Dog < Animal
  def bark : String
    "woof"
  end
end

mixin HasPet
  abstract def pet : Animal

  def about : String
    "with #{pet.name}"
  end
end

class Owner
  include HasPet
  pet : Animal
end

class DogOwner
  include HasPet
  pet : Dog
end

dog_owner = DogOwner.new(pet: Dog.new(name: "Rex"))
puts dog_owner.pet.bark        # woof

owners : Array(HasPet) = [Owner.new(pet: Animal.new(name: "Tom")), dog_owner]
puts owners.map(&:about)       # ["with Tom", "with Rex"]
```

What is more precise: [Objects](objects.md#a-more-precise-result). With `abstract def pet=(value : Animal)` the field has to be exactly an `Animal`.

## Which method is called

First the type itself, then its mixins from the last `include` to the first, then the parent. `super` goes the same way:

```ruby
class Base
  def hello : String
    "base"
  end
end

mixin Polite
  def hello : String
    "dear #{super}"
  end
end

class User < Base
  include Polite

  def hello : String
    "#{super}!"
  end
end

puts User.new.hello            # dear base!
```

A method that replaces another one must have the same parameters and the same or a [more precise](objects.md#a-more-precise-result) result, as in a child class. If `super` in a mixin is not precise enough for its method, the error is at `include`. `private` in a mixin closes a method from everybody else, the type with the mixin included.

## A mixin as a type

The name of a mixin can be the type of a parameter, a field or an element. Any type with this mixin fits there:

```ruby
mixin Shape
  abstract def area : Int
end

struct Square
  include Shape
  area : Int
end

class Room
  include Shape
  area : Int
end

def total(shapes : Array(Shape)) : Int
  shapes.map(&:area).sum
end

def about(shape : Shape) : String
  in room : Room then "a room"
  in other : Shape then "something of #{other.area}"
end

puts total([Square.new(area: 4), Room.new(area: 20)])   # 24
puts about(Square.new(area: 4))                         # something of 4
total([5])                     # error: expected `Shape`, but this is `Int`
```

A type from another place gets a mixin through [`extend`](extensions.md#a-mixin-for-another-type).

Anybody can add one more type with `Shape`, so the branches need `in _` or a branch with the mixin itself.

A mixin can also have `to_s`, `==` with `hash` and other operators. Its `==` is called when both sides have the mixin.

## Not yet

A mixin has no types in parentheses, `mixin Cache(T)`. Only the ready [`Enumerable(T)`](../api/Enumerable.md) has them: with `each` a type gets `map`, `find`, `group_by` and more. `dzyga build` does not compile types with mixins.
