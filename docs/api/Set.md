# `Set`

[Reference](README.md)

Keeps every value once, in the order they were added. The type is written as `Set(Int)`. It is passed by reference. It can hold the same things as a [`Hash` key](Hash.md#keys).

**Methods:** [`delete`](#deletex--bool) · [`each`](#each--value----set) · [`empty?`](#empty--bool) · [`include?`](#includex--bool) · [`size`](#size--int)

`map`, `select`, `sort` and other methods are in [`Enumerable`](Enumerable.md). They give an array.

```ruby
ids = Set[1, 2, 2]
ids << 3
ids << 1
ids  # => Set[1, 2, 3]

seen : Set(Int) = Set[]
seen  # => Set[]
```

## Operators

### `ids << x → Set`

Adds a value and returns the same `Set`. If the value is already there, nothing changes.

```ruby
ids = Set[1]
ids << 2 << 1  # => Set[1, 2]
```

### `a == b → Bool`

Whether the values are the same.

```ruby
Set[1, 2] == Set[1, 2]  # => true
```

## Methods

### `delete(x) → Bool`

Removes a value. `true` if it was there.

```ruby
ids = Set[1, 2]
ids.delete(2)  # => true
ids.delete(2)  # => false
```

### `each { |value| ... } → Set`

Calls the block for every value. The same with a loop: `for id in ids`.

```ruby
Set[3, 1].each { |id| puts id }
```

```text
3
1
```

### `empty? → Bool`

`true` if there are no values.

```ruby
Set[1].empty?  # => false
```

### `include?(x) → Bool`

Whether there is such a value.

```ruby
Set[1, 2].include?(2)  # => true
```

### `size → Int`

The number of values.

```ruby
Set[1, 2, 2].size  # => 2
```
