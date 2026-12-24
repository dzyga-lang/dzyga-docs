# Tuple

[Reference](README.md)

Several values together, their types can be different. The type is written as `(String, Int)`. A tuple has no methods of its own and no indexes, it is unpacked into names.

```ruby
def stats(items : Array(Int)) : (Int, Int)
  (items.size, items.sum)
end

stats([1, 2, 3])  # => (3, 6)

count, sum = stats([4, 5])
count  # => 2
sum    # => 9
```

`_` skips a value:

```ruby
_, name = (1, "Anya")
name  # => "Anya"
```

In a block and in `for` a tuple is unpacked in parentheses:

```ruby
pairs = [("Anya", 30), ("Boris", 25)]
pairs.each { |(name, age)| puts "#{name}: #{age}" }

for (name, _) in pairs
  puts name
end
```

```text
Anya: 30
Boris: 25
Anya
Boris
```

Tuples are equal if all their values are equal:

```ruby
(1, "a") == (1, "a")  # => true
```

A tuple can be spread over arguments: `add(*pair)`. `first, *rest = t` puts the rest into an [array](Array.md#unpacking).
