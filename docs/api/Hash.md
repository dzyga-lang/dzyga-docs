# `Hash`

[Reference](README.md)

Values by key. The type is written as `Hash(String, Int)`. The keys stay in the order they were added. It is passed by reference, an empty one needs a type.

**Methods:** [`delete`](#deletekey--v) · [`each`](#each--key-value----hash) · [`empty?`](#empty--bool) · [`key?`](#keykey--bool) · [`keys`](#keys--arrayk) · [`size`](#size--int) · [`values`](#values--arrayv)

```ruby
ages = {"Anya" => 30, "Boris" => 25}
counts : Hash(String, Int) = {}
counts  # => {}
```

After `puts` a curly brace would open a block, so write `puts({"a" => 1})`.

## Operators

### `ages[key] → V?`

The value, or `nil` if there is no such key.

```ruby
ages = {"Anya" => 30}
ages["Anya"]       # => 30
ages["Vera"]       # => nil
ages["Vera"] ?? 0  # => 0
```

### `ages[key] = x`

Writes a value. A new key becomes the last one, an old key stays in its place.

```ruby
counts : Hash(String, Int) = {}
for word in ["yes", "no", "yes"]
  counts[word] = (counts[word] ?? 0) + 1
end
counts  # => {"yes" => 2, "no" => 1}
```

### `ages[key] ??= x`

Writes a value only if there is `nil`.

```ruby
ages = {"Anya" => 30}
ages["Anya"] ??= 1
ages["Vera"] ??= 41
ages  # => {"Anya" => 30, "Vera" => 41}
```

### `a == b → Bool`

Whether the keys and values are the same.

```ruby
{"a" => 1} == {"a" => 1}  # => true
```

## Keys

A key can be a number, a string, a symbol, a `Bool`, `nil`, a range, a tuple, an `enum` variant, a struct, an error or an object of a class. An array, a `Hash`, a `Set` and a lambda cannot, not even inside a tuple or a struct.

```ruby
points = {(0, 1) => "house"}
points[(0, 1)]  # => "house"

bad = {[1] => "a"}  # error: `Array(Int)` cannot be a key of `Hash` or a value of `Set`
```

If your own type has `==`, `def hash : Int` is written together with it.

A field can be called `hash` and have any type, keys do not look at it. It is read only where the type of the object has it. Through the parent, a mixin or `T` it is the built-in `hash`:

```ruby
class Page
end

class Saved < Page
  hash : String = "a1b2"
end

saved = Saved.new
page : Page = saved
puts saved.hash          # => a1b2
number : Int = page.hash  # the built-in one
```

## Methods

### `delete(key) → V?`

Removes the key and returns its value, or `nil` if there is no such key.

```ruby
ages = {"Anya" => 30}
ages.delete("Anya")  # => 30
ages.delete("Anya")  # => nil
```

### `each { |key, value| ... } → Hash`

Calls the block for every pair. The same with a loop: `for name, age in ages`. The size cannot be changed during the iteration.

```ruby
{"Anya" => 30, "Boris" => 25}.each { |name, age| puts "#{name}: #{age}" }
```

```text
Anya: 30
Boris: 25
```

### `empty? → Bool`

`true` if there are no keys.

```ruby
{"a" => 1}.empty?  # => false
```

### `key?(key) → Bool`

Whether the key is there, even if it holds `nil`.

```ruby
{"a" => 1}.key?("a")  # => true
```

### `keys → Array(K)`

A new array of the keys.

```ruby
{"a" => 1, "b" => 2}.keys  # => ["a", "b"]
```

### `size → Int`

The number of keys.

```ruby
{"a" => 1, "b" => 2}.size  # => 2
```

### `values → Array(V)`

A new array of the values.

```ruby
{"a" => 1, "b" => 2}.values  # => [1, 2]
```
