# Types in parentheses

A stack of numbers and a stack of strings have the same code. Write it once and leave the type open: `T` becomes a real type when the class is used.

## Classes

```ruby
class Stack(T)
  private items : Array(T) = []

  def push(item : T)
    items << item
  end

  def top : T?
    items.last
  end
end

numbers = Stack(Int).new
numbers.push(3)
puts numbers.top!              # 3

prices = Stack(Float).new
prices.push(1)
puts prices.top!               # 1.0

numbers.push("a")              # error: argument `item` of `push`: expected `Int`, but this is `String`
```

- The type is always written: `Stack.new` is an error, even if an argument tells what `T` is.
- The name starts with a capital letter, usually it is one letter. There can be several: `Pair(A, B)`.
- `Stack(Dog)` does not fit `Stack(Animal)`, as with arrays: someone could put a cat into it.
- An object does not remember its types, so `puts` does not show them.
- `T` is not visible in constants and nested classes. In `def self.` it is: `Stack(Int).load`.

A child gives a type to its parent, a real one or its own `T`:

```ruby
class Stack(T)
  items : Array(T) = []
end

class Names < Stack(String)
end

class Named(T) < Stack(T)
  title : String = ""
end

puts Names.new.items.size
puts Named(Int).new(title: "ages").title
```

Structs and `enum` have types in parentheses too:

```ruby
struct Pair(A, B)
  left : A
  right : B

  def swap : Pair(B, A)
    Pair(B, A).new(left: right, right: left)
  end
end

enum Option(T)
  none
  some(value : T)
end

pair = Pair(String, Int).new(left: "Anya", right: 30)
puts pair.swap                 # Pair(left: 30, right: "Anya")

def show(option : Option(Int)) : String
  in :none        then "nothing"
  in :some(value) then "value #{value + 1}"
end

puts show(:none)
puts show(Option(Int).some(4)) # value 5
```

## Functions

A function lists its open types after `forall`. Nobody writes them in a call, they are found by the arguments, then by the block, then by the place of the result:

```ruby
def second(items : Array(T)) : T? forall T
  items[1]
end

def convert(items : Array(T), &block : T -> U) : Array(U) forall T, U
  result : Array(U) = []
  try items.each { |item| result << (try block.call(item)) }
  result
end

def none : Array(T) forall T
  []
end

puts second([1, 2])                      # 2
puts convert([1, 2]) { |n| "n#{n}" }     # ["n1", "n2"]
names : Array(String) = none
puts names.size                          # 0

second([1, 2]) + 1                       # error: `Int?`
other = none                             # error: cannot tell what `T` is
```

If two arguments give different types, `T` is their common type: `Animal` for a dog and a cat, `Float` for `1.5` and `2`. An array never gets a wider type: with `Array(Dog)` the other argument must be a dog.

## A type as an argument

A parameter `Type(T)` takes a type, and `T` becomes this type. It is for functions where the other arguments do not tell what `T` is:

```ruby
class User
  include Json
  id : Int
end

def load(text : String, type : Type(T)) : T raises JsonError forall T
  try JSON.parse(text, type)
end

def pick(type : Type(T), a : T) : T forall T
  a
end

puts load!("{\"id\": 5}", User).id       # 5
puts load!("[1, 2]", Array(Int))         # [1, 2]
puts pick(Float, 1)                      # 1.0

pick(Int, "a")                           # error: `Int`
```

The type is stronger than the other arguments: in `pick(Int, "a")` the wrong one is `"a"`.

Inside the function the parameter is not a value. It can only be passed on: to another `Type(T)` and to [`JSON.parse`](../api/JSON.md). `T` can be written there too, also inside another type:

```ruby
def load_all(text : String, type : Type(T)) : Array(T) raises JsonError forall T
  try JSON.parse(text, Array(T))
end

puts load_all!("[1, 2]", Int)            # [1, 2]

def show(type : Type(T)) forall T
  puts type
end                                      # error: `type` is a type, not a value
```

- `Type(T)` is only the whole type of a parameter, and `T` is from the `forall` of the same function. It cannot be the type of a field or a result, and a method of an actor cannot take it.
- Such a parameter has no default value.
- A function of a [dynamic file](types.md#dynamic-files) cannot have it yet, but a dynamic file can call such functions.
- `dzyga build` does not compile it yet.

## What `T` can do

`T` can be any type, so only what every value has is allowed: assign, pass, return, put into a collection, print, compare with another `T` through `==`, `to_s` and `hash`.

```ruby
def show(value : T?) forall T
  puts value if value != nil
end

def largest(a : T, b : T) : T forall T
  if a > b then a else b end
end                            # error: `>` does not work with `T` and `T`

def hide(value : T?) forall T
  puts value if value
end                            # error: `T` can be any type, also `Bool`
```

If `T` is a key of `Hash` or a value of `Set`, the call is checked for it:

```ruby
def uniq(items : Array(T)) : Array(T) forall T
  seen : Set(T) = Set[]
  items.select do |item|
    is_new = !seen.include?(item)
    seen << item
    is_new
  end
end

puts uniq([1, 2, 1])           # [1, 2]
uniq([[1], [1]])               # error: `Array(Int)` cannot be a key of `Hash` or a value of `Set`
```

## Branches

A branch by a class has no types in parentheses, they come from the value:

```ruby
class Shape(T)
  size : T
end

class Box(T) < Shape(T)
  label : String = "box"
end

def show(shape : Shape(Int)) : String
  in b : Box then "#{b.label} #{b.size + 1}"
  in _       then "shape"
end

puts show(Box(Int).new(size: 1))         # box 2
```

## Limits

- [`dzyga build`](../cli.md#dzyga-build) compiles only a part of this page, see below.
- In a [dynamic file](types.md#dynamic-files) the types can be left out: `Stack.new` works there.

## In a compiled program

[`dzyga build`](../cli.md#dzyga-build) compiles functions and methods with `forall`, a `struct` and an `enum` with types in parentheses. Every set of types gets its own machine code, so `T` costs nothing at run time.

```ruby
struct Pair(A, B)
  left : A
  right : B
end

def first_of(a : T, b : T) : T forall T
  a
end

puts first_of(3, 5)                            # 3
puts first_of(1.5, 2.5)                        # 1.5
puts Pair(Int, Float).new(left: 1, right: 2.5) # Pair(left: 1, right: 2.5)
```

`T` can be `Int`, `Float`, `Bool`, a symbol, a range, a `struct`, an `enum` or a tuple that can be compiled itself, and `T?` of these. `not supported yet`:

- other types instead of `T`: `String`, `Array(Int)`, a class. The error shows the call or `new` that gives the type;
- a `class` with types in parentheses;
- methods from `extend Array`;
- a function that calls itself with a bigger type each time: `f(Box(T).new(value: x))` in `f`. Its code would never end.
