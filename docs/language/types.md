# Types

Types are checked before the program starts. If something is wrong, all the errors are shown and nothing is run:

```ruby
x : Int = 1.5      # error: expected `Int`, but this is `Float`
```

The check works in `dzyga run`, `dzyga test`, `dzyga console` and `dzyga build`. [`dzyga check`](../cli.md#dzyga-check) does only the check.

## What is checked

```ruby
count = 1
count = "one"      # error: `count` is `Int`, but the new value is `String`
```

- A variable keeps the type of its first value or the one you wrote.
- Arguments, results and fields must have the type from the declaration. A function nobody calls is checked too.
- Operators and methods must exist for the type: `1 + true` and `"a".round` are errors.
- A condition must be `Bool`. There is no "truthy" value: `if 0` is an error.
- A name of a type must exist: for `Strng` the error suggests `String`.
- A function with `?` at the end of its name returns `Bool`.

```ruby
def adult?(age : Int) : Bool
  age >= 18
end
adult?(20)  # => true
```

A whole number written right in the code becomes a `Float` where a `Float` is needed. A variable does not, write `.to_f`:

```ruby
half : Float = 1
n = 3
half = n           # error: `half` is `Float`, but the new value is `Int`
```

## Your own types

Names of classes, structs, `enum` and errors are types too. Fields, methods and arguments are looked up in the type on the left of the dot:

```ruby
class Animal
  name : String
end
class Dog < Animal
  def bark
    puts "Woof"
  end
end
class Cat < Animal
end

dog = Dog.new(name: "Rex")
pet : Animal = dog  # a subclass fits where its parent is written
puts dog.nmae       # error: `Dog` has no method `nmae`, maybe you meant `name`
pet.bark            # error: `Animal` has no method `bark`, only `Dog` has `bark`
dog.name = "Bob"    # error: field `name` of class `Dog` cannot be changed from outside
Dog.new(name: 5)    # error: field `name`: expected `String`, but this is `Int`
```

Branches have one type, and it must be the type of one of them. `Dog` and `Cat` do not turn into `Animal` by themselves, write the type:

```ruby
class Animal
end
class Dog < Animal
end
class Cat < Animal
end

x = if 1 < 2 then Dog.new else Cat.new end  # error: branches have different types: `Dog` and `Cat`
pet : Animal = if 1 < 2 then Dog.new else Cat.new end
```

A symbol becomes a variant only right in the code. A variable keeps the type `Symbol`:

```ruby
enum Status
  open
  closed
end
class Order
  writable status : Status = :open
end

order = Order.new
order.status = :closed
s = :open
order.status = s  # error: write the type of the variable: `name : Status = ...`
```

A change that would be lost is an error too: a field of a struct that a function returned, or of a struct in a constant.

Values that can be `nil` are checked too, see [`nil`](nil.md#checking-for-nil).

## A second name: `type Rows = ...`

`type` gives a long type a short name. It is the same type, so the full type and the name fit in place of each other. For a type that cannot be mixed up with another one write [`struct OrderId(Int)`](objects.md#one-value-inside-struct-orderidint).

```ruby
struct Row
  price : Int
end

type Rows = Hash(String, Array(Row))
type Pairs(T) = Array((T, T))
type Rule = Row -> Bool

def total(rows : Rows) : Int
  rows.values.flat_map { |list| list }.map(&:price).sum
end

menu : Hash(String, Array(Row)) = {"tea" => [Row.new(price: 30)]}
puts total(menu)  # 30
total(5)          # error: expected `Rows`, that is `Hash(String, Array(Row))`, but this is `Int`
```

- `type` stands in a file, a module, a class, a struct or an actor. From outside it is `Shop::Rows`, `internal type` hides it from other packages.
- The name of a class works in the code too: after `type Member = Shop::User` there are `Member.new(name: "Anya")` and `in m : Member`. A type can be passed on: `JSON.parse(text, Rows)`.
- A name cannot be inside itself: `type Tree = Array(Tree)` is an error, `struct Tree(Array(Tree))` works.
- There is no `type Id = Int | String`, use an [`enum`](matching.md#enum).
- `type` is still an ordinary name in other places: `type = 5`, `type : String`.

## Collections

All elements of an array have one type: `Array(Int)`. `Set(Int)` is the same, `Hash(String, Int)` has a type for keys and a type for values, and a tuple `(String, Int)` has one for each part. An empty collection needs a written type:

```ruby
class Animal
end
class Dog < Animal
end
class Cat < Animal
end

ages : Hash(String, Int) = {}
ages["Anya"] = 30
ages[5]                            # error: `[]` looks for `String` in `Hash(String, Int)`, found `Int`
list = []                          # error: the type of `[]` is not known here
mixed = [1, "a"]                   # error: elements of an array must have the same type
pets = [Dog.new, Cat.new]          # error: elements of an array must have the same type
all : Array(Animal) = [Dog.new, Cat.new]
```

- For values of different types write the type: `mixed : Array(Dynamic) = [1, "a"]`, see [`Dynamic`](#dynamic). If the program has to find out what each element is, use an [`enum`](matching.md#enum).
- `ages[key]`, `first`, `last` and `delete` of a `Hash` can give `nil`, so write `(ages["Anya"] ?? 0) + 1`.
- `Array(Dog)` does not fit where `Array(Animal)` is needed: somebody could add a `Cat` to it.
- Whole numbers and symbols written in the code follow the type of the elements: after `prices : Array(Float) = [1]` there is `1.0` in the array.
- `sort`, `max` and `min` work with numbers, strings and types that have [their own `<=>`](objects.md#order), `sum` only with numbers.

## Blocks and lambdas

The type of a block or a lambda is written as `Int -> Int`, `(Int, String) -> Bool` or `() -> nil`. A block takes the types of its parameters from the function or the method it is given to, and its last line must fit the result. If the result is `nil`, any value is allowed.

```ruby
class User
  name : String
end
def repeat(start : Int, &block : Int -> Int) : Int
  block.call(start)
end

users = [User.new(name: "Anya")]
repeat(1) { |x| "a" }              # error: expected `Int`, but this is `String`
users.map { |u| u.nmae }           # error: `User` has no method `nmae`
users.map(&:nmae)                  # error: `User` has no method `nmae`
double = ->(x) { x * 2 }           # error: parameter `x` has no type
half = ->(x : Float) { x / 2 }
half.call("a")                     # error: expected `Float`, but this is `String`
x = [1, 2].each { |n| break n }    # error: branches have different types: `Array(Int)` and `Int`
```

- `&block` needs a type too: `&block : Int -> nil`.
- A parameter of a lambda needs a type only if nothing around says it: `apply_twice(5, ->(x) { x + 1 })` is fine when the parameter is `change : Int -> Int`.
- `select` needs `Bool` or a value that can be `nil`.
- `each` returns the collection itself, so a value after `break` must have the same type. This does not apply to `loop`, to `(1..).each` and to a call whose value nobody uses.
- `let` in tests has the type of its value, and a `let` in an inner group must fit the outer one.

## Types in parentheses

`Stack(Int)`, `Pair(String, Int)` and functions with `forall` have [a page of their own](generics.md).

## Branches

Patterns must fit the type of the value, and the branches together must take all its values. [`enum` and `in` branches](matching.md#all-the-values) has the rules.

```ruby
n = 5
case n
  in "a" then 1
  in _ then 2
end                                # error: the branch has `String`, but the value here is `Int`
```

## Borrowed arrays

A parameter with `borrow` only reads an array of the caller, with `borrow mut` it also changes the array. Neither can keep it:

```ruby
def add(items : borrow Array(Int))
  items << 5
end                                # error: `items` is borrowed only for reading

def save(items : borrow Array(Int))
  saved = items
end                                # error: `items` is borrowed, it cannot be saved

def copy(from : borrow Array(Int), to : borrow mut Array(Int))
  from.each { |n| to << n }
end

a = [1, 2]
copy(a, a)                         # error: this call uses `a` twice and changes it
```

- Two elements of one array count as the same array: `copy(rows[0], rows[1])` is an error. `copy(box.items, box.others)` is fine.
- `borrow` protects the array and the structs in it. An object of a class, a hash or an array inside it can be changed.
- A block can use a borrowed array, a lambda cannot: it can live longer than the call.
- The block of a call cannot use an array that this call changes: `fill(a) { a.size }` is an error.
- Two names of one array are found when the call runs: after `b = a` the call `copy(a, b)` raises [`BorrowError`](errors.md#errors-in-the-code), and `copy` does not start. It is the same for a `Hash` and a `Set`.
- Only parameters with `borrow` are compared. A parameter without `borrow`, an array in a field of another argument, `self` in `extend Array` and a variable that a block uses are not. A slice is a new array.

### Structs, hashes and sets

A `struct`, a `Hash` and a `Set` can be borrowed by the same rules. A borrowed struct is not a copy, so `borrow mut` changes it where it lies: in a variable, a field or an array of the caller:

```ruby
struct Point
  x : Int = 0
end

def move_right(point : borrow mut Point, by : Int)
  point.x += by
end

points = [Point.new, Point.new]
move_right(points[1], 5)
puts points                        # => [Point(x: 0), Point(x: 5)]
move_right(Point.new, 5)           # error: it is a copy, the change would be lost
```

- `borrow mut` needs a struct that can change. The result of a function, a constant and a field that is closed for others are errors. `borrow` takes any struct.
- `other = point` is an error for a borrowed struct. To keep a copy, write `other = point.with`. A field can be read as usual: `from = line.from`.
- A struct and what it lies in count as one value: `join(line, line.from)` and `swap(points[0], points[1])` are errors if one of them is changed. `swap(line.from, line.to)` is fine.
- A parameter without `borrow` gets a copy of a struct, so `add(point, point)` is fine if only the first one is `borrow mut`.
- An object of a class and an `enum` cannot be borrowed yet, and neither can `Int`, `String` and other simple types.
- For now `dzyga build` compiles `borrow` only with arrays.

## Dynamic files

A file whose first line is `# dynamic` is not checked. There a wrong type is a `TypeError` when the program gets to it, and parameters need no types:

```ruby
# dynamic
def double(x)
  puts x * 2
end
double(2)
double("a")
```

```text
4
aa
```

- The mark works for its own file, the other files of the project are checked as usual.
- If the first line starts with `#!`, the mark goes on the second line.
- `borrow` in a dynamic file is an error: nobody can check it there.
- Errors in names are still found before the program starts.

### Dynamic

`Dynamic` is the type of a value that the check knows nothing about. Any value fits a place with this type. It can be printed, put into a string or an array, compared with `nil` and passed further. For anything else say the type with `.as`:

```ruby
def next_number(value : Dynamic) : Int
  value.as(Int) + 1
end

puts next_number(1)                # => 2
next_number("a")                   # TypeError: expected Int, got String "a"
```

```ruby
def next_number(value : Dynamic) : Int
  value + 1
end                                # error: tell its type first
```

- `.as` gives the same value, nothing is converted: an `Int` is not a `Float` here.
- A child fits its parent, `nil` fits `T?`.
- `.as` on a value with a known type is an error.

### Calling a dynamic file

If the project has `lib/math.dzg`:

```
# dynamic
def add(a, b) : Int
  a + b
end
```

then an ordinary file uses it like this:

```
sum = add(1, 2).as(Int)
puts sum + 1                       # 4
puts add(1, 2)                     # 3
```

- Everything that comes from there is `Dynamic`, even if a type is written: results of functions, fields, constants. `User.new` still gives a `User`.
- Any error can come from a call, so a function needs `raises Error` or `rescue` for it. `to_s`, `==`, `<=>`, `hash` and setters need none, an error in them becomes a `PanicError`.
- When a dynamic file calls ordinary code, passes it a block or changes its fields, the values are checked at that moment. A wrong one is a `TypeError` with the name of the parameter: ``argument `n` of `half`: expected Int, got String "a"``.
- If a class from a dynamic file inherits an ordinary one, the results of its methods are checked against the parent.
- `dzyga build` cannot compile code from dynamic files yet.

### Calling a method by name

In a dynamic file `send` calls a method whose name is a symbol or a string, and `respond_to?` tells whether there is one:

```ruby
# dynamic
for name in [:upcase, :size, :nope]
  puts "dzyga".send(name) if "dzyga".respond_to?(name)
end
```

```text
DZYGA
5
```

- The other arguments and the block go to the method: `calc.send(:add, 1, b: 5)`. A field can be read too.
- A name can have `!`: `send(:to_i!)` works as `to_i!`.
- `private` methods stay closed: only `self.send(:secret)` inside the class can call them.
- Operators and setters are not found by name.
- In an ordinary file both are errors, but a class can have its own method `send`.

### Collections from a dynamic file

An array, a `Hash` and a `Set` remember the type of their elements. If an ordinary file gives `Array(Int)` to a dynamic one, `items << "a"` is a `TypeError` there. A collection made in a dynamic file takes everything, its type is `Array(Dynamic)`, and it does not fit `Array(Int)`. Convert it with `.to`:

```ruby
items : Array(Dynamic) = [1, 2]
puts items.to(Array(Int)).sum      # => 3
mixed : Array(Dynamic) = [1, "a"]
mixed.to(Array(Int))               # TypeError: element 1: expected Int, got String "a"
```

- `.to` checks every element and makes a copy, also of the arrays inside. `.as` only looks at the type that the array remembers, so it is fast for any size.
- An integer does not become a `Float`: `prices << 3` in a dynamic file is a `TypeError` if `prices` is `Array(Float)`.
- Your own types with parameters work the same way: `Stack(Int).new` in a dynamic file fits `Stack(Int)`, `Stack.new` does not. `.to` does not convert them.
