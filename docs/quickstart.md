# Dzyga in 20 minutes

First [install](install.md) `dzyga`. You can type code right in the console:

```bash
dzyga console
```

```
dzyga 1> 1 + 2
=> 3
```

To leave: `exit` or Ctrl+D. Longer pieces are easier to write in a file and run with `dzyga run --watch file.dzg`: every change goes into the running program, or the program runs again.

In the examples `# =>` shows the value, or what `puts` prints.

## Variables and strings

The type of a variable is inferred.

```ruby
name = "Dzyga"
spins = 3
speed : Float = 1.5

puts "#{name}: #{spins}, speed #{speed}"  # => Dzyga: 3, speed 1.5
```

## Functions

Types of arguments and results are required. The result is the last expression.

```ruby
def add(a : Int, b : Int) : Int
  a + b
end

add(2, 3)        # => 5
add(a: 2, b: 3)  # => 5
```

## Conditions and loops

```ruby
for n in 1..3
  puts n % 2 == 0 ? "#{n} even" : "#{n} odd"
end
```

```text
1 odd
2 even
3 odd
```

## Collections and blocks

```ruby
numbers = [5, 2, 8, 1]

numbers.map { |n| n * 10 }     # => [50, 20, 80, 10]
numbers.select { |n| n > 1 }   # => [5, 2, 8]
numbers.sort                   # => [1, 2, 5, 8]

ages = {"Anya" => 30, "Boris" => 25}
ages["Anya"]  # => 30
ages["Vera"]  # => nil
```

## Classes

Fields are declared with a type, and `new` is created for you. Inside the class a field is written without `@`.

```ruby
class Counter
  name : String
  count : Int = 0

  def increment(by : Int = 1)
    count += by
  end
end

clicks = Counter.new(name: "Clicks")
clicks.increment
clicks.increment(by: 4)
puts clicks  # => Counter(name: "Clicks", count: 5)
```

## Variants and branches

```ruby
enum Payment
  pending
  paid(sum : Int)
end

def text(payment : Payment) : String
  in :pending   then "waiting for payment"
  in :paid(sum) then "received #{sum}"
end

text(:pending)          # => "waiting for payment"
text(Payment.paid(70))  # => "received 70"
```

## `nil`

`nil` is only possible where the type has a `?`.

```ruby
def find(id : Int) : String?
  id == 1 ? "Anya" : nil
end

find(1) ?? "guest"  # => "Anya"
find(2) ?? "guest"  # => "guest"
find(2)?.size       # => nil
```

## Errors

`raises` in the signature shows what can go wrong. An error goes to the caller by itself, `rescue` catches it.

```ruby
error NotFound
  id : Int
end

def load(id : Int) : String raises NotFound
  raise NotFound.new(id: id) if id > 2
  "user#{id}"
end

begin
  puts load(1)
  puts load(7)
rescue e : NotFound
  puts "not found: #{e.id}"
end
```

```text
user1
not found: 7
```

## Tests

Tests are written next to the code and run with `dzyga test file.dzg`.

```ruby
def double(n : Int) : Int
  n * 2
end

test "doubles" do
  assert double(4) == 8
end
```

## What next

- the language: [basics](language/basics.md), [types](language/types.md), [functions](language/functions.md), [classes](language/objects.md), [mixins](language/mixins.md), [extensions](language/extensions.md), [decorators](language/decorators.md), [macros](language/macros.md), [branches](language/matching.md), [types in parentheses](language/generics.md), [`nil`](language/nil.md), [errors](language/errors.md), [actors](language/actors.md), [shared tables](language/shared-tables.md), [settings](language/config.md), [contracts](language/contracts.md), [tests](language/tests.md), [projects](language/project.md), [spins](language/spins.md), [functions in Rust](language/rust.md)
- [type reference](api/README.md)
- [the `dzyga` command](cli.md)
