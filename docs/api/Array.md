# `Array`

[Reference](README.md)

An array: elements in order, counted from zero. The type is written as `Array(Int)`. An array is passed by reference, an empty one needs a type.

**Methods:** [`each`](#each--element----array) · [`empty?`](#empty--bool) · [`first`](#first--t) · [`include?`](#includex--bool) · [`join`](#joinseparator--string) · [`last`](#last--t) · [`map`](#map--element----array) · [`max`](#max--t) · [`min`](#min--t) · [`select`](#select--element----array) · [`size`](#size--int) · [`sort`](#sort--array) · [`sort_in_place`](#sort_in_place--array) · [`sum`](#sum--number)

`find`, `reduce`, `group_by`, `sort_by` and other methods are in [`Enumerable`](Enumerable.md).

```ruby
numbers = [5, 2, 8]
empty : Array(Int) = []
empty  # => []
```

All elements have one type, so `[1, "a"]` is an error. For values of different types write [`Array(Dynamic)`](../language/types.md#dynamic) and name the type with `.as` when you take an element:

```ruby
mixed : Array(Dynamic) = [1, "a"]
mixed[0].as(Int) + 1  # => 2
mixed[1].as(Int)      # TypeError: expected Int, got String "a"
```

If the program has to find out what each element is, make an [`enum`](../language/matching.md#enum) with a variant for every type.

## Operators

### `items[i] → T`

The element with this index. If there is no such element or the index is negative, `IndexError`.

```ruby
items = [5, 2, 8]
items[0]   # => 5
items[9]   # IndexError: there is no element with index 9
items[-1]  # IndexError: there is no element with index -1
```

### `items[from..to] → Array`

A slice, a new array. The end can be past the last element, the start cannot.

```ruby
items = [5, 2, 8, 1]
items[1..2]   # => [2, 8]
items[2..]    # => [8, 1]
items[..1]    # => [5, 2]
items[3..10]  # => [1]
```

### `items[i] = x`

Replaces an element that already exists. The array does not grow.

```ruby
items = [1, 2]
items[0] = 5
items         # => [5, 2]
items[2] = 1  # IndexError: there is no element with index 2
```

### `items << x → Array`

Adds an element to the end and returns the same array.

```ruby
items = [1]
items << 2 << 3  # => [1, 2, 3]
```

### `a == b → Bool`

Whether all elements are equal.

```ruby
[1, 2] == [1, 2]  # => true
```

## Unpacking

`*rest` takes everything the other names did not. It can be at the end, at the beginning or in the middle, but only once. `*_` skips the values.

```ruby
first, *rest = [1, 2, 3]
first  # => 1
rest   # => [2, 3]

*start, last = [1, 2, 3]
start  # => [1, 2]
```

If there are too few elements for the names without `*`, it is a `TypeError`. Without `*` an array is not unpacked at all.

`*` inside `[ ]` and `Set[ ]` inserts the elements of an array, `Set`, range or tuple:

```ruby
items = [1, 2]
[0, *items, *8..9]  # => [0, 1, 2, 8, 9]
```

## Methods

### `each { |element| ... } → Array`

Calls the block for every element and returns the same array. The size of the array cannot be changed during the iteration.

```ruby
[1, 2].each { |n| puts n }
```

```text
1
2
```

### `empty? → Bool`

`true` if there are no elements.

```ruby
[1].empty?  # => false
```

### `first → T?`

The first element, `nil` for an empty array.

```ruby
[3, 4].first   # => 3
[3, 4].first!  # => 3
```

`first!` gives `T` and raises `EmptyError` for an empty array.

`first(n)` gives an array of [the first `n` elements](Enumerable.md#firstn--array).

### `include?(x) → Bool`

Whether there is an element equal to `x`.

```ruby
[1, 2].include?(2)  # => true
```

### `join(separator) → String`

One string out of all the elements, with `separator` between them. The elements look the same as in `#{}`. Without an argument there is nothing between them.

```ruby
["a", "b"].join(", ")  # => "a, b"
[1, 25].join           # => "125"
```

An array inside the array is a `TypeError`.

### `last → T?`

The last element, `nil` for an empty array.

```ruby
[3, 4].last   # => 4
[3, 4].last!  # => 4
```

`last!` gives `T` and raises `EmptyError` for an empty array.

### `map { |element| ... } → Array`

A new array of the block's results.

```ruby
[1, 2].map { |n| n * 10 }  # => [10, 20]
["Anya"].map(&:size)       # => [4]
```

### `max → T?`

The largest element by `<`, `nil` for an empty array. The first one if several are equal. Works with the same elements as `sort`.

```ruby
[3, 1, 2].max   # => 3
[3, 1, 2].max!  # => 3
```

`max!` gives `T` and raises `EmptyError` for an empty array.

### `min → T?`

The smallest element, `nil` for an empty array.

```ruby
["b", "a"].min   # => "a"
["b", "a"].min!  # => "a"
```

`min!` gives `T` and raises `EmptyError` for an empty array.

### `select { |element| ... } → Array`

A new array of the elements for which the block returned neither `false` nor `nil`.

```ruby
[5, 2, 8].select { |n| n > 2 }  # => [5, 8]
```

### `size → Int`

The number of elements.

```ruby
[5, 2, 8].size  # => 3
```

### `sort → Array`

A new array in ascending order. It sorts numbers, strings, and objects and structs with [their own `<=>`](../language/objects.md#order). Equal elements keep their places.

```ruby
[3, 1, 2].sort  # => [1, 2, 3]
```

### `sort_in_place → Array`

Sorts the array itself and returns it. If `<=>` fails, the array stays as it was.

```ruby
items = [3, 1, 2]
items.sort_in_place
items  # => [1, 2, 3]
```

### `sum → number`

The sum of the numbers, 0 for an empty array.

```ruby
[1, 2, 3].sum  # => 6
[1.5, 2.0].sum # => 3.5
```
