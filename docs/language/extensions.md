# Extensions

`extend` adds methods to a type that is already there: a built-in type, a class, a struct or an `enum`.

```ruby
extend Int
  def double : Int
    self * 2
  end
end

extend String
  def shout : String
    "#{self}!"
  end
end

puts 5.double                  # => 10
puts "hi".shout.shout          # => hi!!
puts [1, 2].map(&:double)      # => [2, 4]
"a".double                     # error: `String` has no method `double`
```

`self` is the value. Children of a class get the methods too.

## What is visible inside

Other methods of the same `extend`, and open fields and methods of your own type:

```ruby
class User
  name : String
  writable theme : String = "light"
  private token : String = "secret"
end

extend User
  def label : String
    "<#{name}>"
  end

  def dark
    self.theme = "dark"
  end
end

extend User
  def key : String
    token
  end
end                            # error: `token` is a `private` field of class `User`
```

- Methods of a built-in type are called through `self`: `self.size`.
- An extension is code from outside: it does not see `private` names and writes only to `writable` fields.
- A struct in `self` is a copy, so its fields cannot be changed.
- An extension has only `def`, `include` and a `private` line: no fields, no `def self.`, no operators.

## Collections

`T` is the type of an element in `extend Array` and `extend Set`, `K` and `V` are the types of a key and a value in `extend Hash`:

```ruby
extend Array
  def second : T
    self[1]
  end
end

puts [5, 7].second + 1         # => 8
```

A type of your own with [types in parentheses](generics.md) keeps its names: in `extend Box` for `class Box(T)` there is `T`.

## Other files

Methods of an extension are visible only in its file. To use them in other files of the project, give the extension a name with `as` and write `use` in each file that needs it:

```ruby
# lib/time.dzg
extend Int as TimeUnits
  def weeks : Int
    self * 7
  end
end

# main.dzg
use TimeUnits

puts 5.weeks                   # => 35
```

One name can belong to extensions of several types, then `use` takes them all. `use` with the name of a module takes [its macros](macros.md#macros-in-a-module) and [decorators](decorators.md#decorators-in-a-module). Without `use` the call is an error, and it tells what to write.

An extension cannot replace anything: a method that the type, its parent or its child already has is an error, and so are two visible extensions with the same method.

## A mixin for another type

`include` inside `extend` adds a [mixin](mixins.md). The type fits everywhere the mixin is needed, in the whole project and without `use`:

```ruby
mixin Described
  abstract def describe : String

  def hello : String
    "this is #{describe}"
  end
end

extend Bool
  include Described

  def describe : String
    if self then "yes" else "no" end
  end
end

def show(item : Described)
  puts item.hello
end

show(true)                     # this is yes
```

The mixin must have no fields, no `private` methods, no `==` and no `hash`.

A struct or a class can get [`Comparable`](objects.md#order) this way, together with `<=>`. This is the only case when an operator can be in `extend`.

## Not yet

`Comparable`, `Enumerable` and operators for built-in types and `enum`, `extend` inside a module, `extend Array(Int)` for only some arrays. In the console `include` works only for a type from the same input or a built-in one.
