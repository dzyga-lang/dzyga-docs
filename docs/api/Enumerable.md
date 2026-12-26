# `Enumerable`

[Reference](README.md)

Methods of everything that goes over its elements. [`Array`](Array.md), [`Set`](Set.md) and [`Range`](Range.md) have them from the start, and an [own type](#own-types) gets them with `include Enumerable(T)`. [`Hash`](Hash.md) does not have them: its `each` gives two values.

**Methods:** [`all?`](#all--element----bool) · [`any?`](#any--element----bool) · [`count`](#count--element----int) · [`each_slice`](#each_slicen--part----self) · [`each_with_index`](#each_with_index--element-index----self) · [`find`](#find--element----t) · [`first`](#first--t) · [`flat_map`](#flat_map--element----array) · [`group_by`](#group_by--element----hash) · [`include?`](#includex--bool) · [`map`](#map--element----array) · [`max`](#max--t) · [`max_by`](#max_by--element----t) · [`min`](#min--t) · [`min_by`](#min_by--element----t) · [`none?`](#none--element----bool) · [`parallel_map`](#parallel_maplimit-n--element----array) · [`partition`](#partition--element----array-array) · [`reduce`](#reducestart--result-element----result) · [`reject`](#reject--element----array) · [`select`](#select--element----array) · [`sort`](#sort--array) · [`sort_by`](#sort_by--element----array) · [`sum`](#sum--number) · [`to_a`](#to_a--array)

A method that collects elements gives an array, for a `Set` too. A block can use `next`, `break` and `return`, and instead of a block there can be `&:name`. Only [`parallel_map`](#parallel_maplimit-n--element----array) has stricter rules for its block. An error of the block ends the whole call and goes further.

## Own types

The type needs an open `each` that passes elements to its block one by one. The type of an element is written in parentheses:

```ruby
struct Song
  title : String
  minutes : Int
end

class Playlist
  include Enumerable(Song)
  private songs : Array(Song) = []

  def <<(song : Song) : Playlist
    songs << song
    self
  end

  def each(&block : Song -> nil)
    songs.each { |song| block.call(song) }
  end
end

list = Playlist.new
list << Song.new(title: "Rain", minutes: 3)
list << Song.new(title: "Road", minutes: 7)

puts list.map(&:title)
puts list.max_by(&:minutes)?.title
long, short = list.partition { |song| song.minutes > 3 }
puts long.size, short.size
```

```text
["Rain", "Road"]
Road
1
1
```

- A type can have its own method with one of these names. It must take the same number of arguments and a block if the ready one does, and give a result of the same kind. `super` in it calls the ready one.
- A field cannot have the name of one of these methods.
- If `each` has `raises`, all the methods raise the same errors.

```ruby
class Bag
  include Enumerable(Int)
end                        # error: `def each(&block : Int -> nil)`
```

`Enumerable` can also be the type of a parameter. An array, a `Set`, a range and any type with the mixin fit there, and the elements are [`Dynamic`](../language/types.md#dynamic):

```ruby
def big?(items : Enumerable) : Bool
  items.count { |_| true } > 2
end

big?([1, 2, 3])  # => true
big?(1..2)       # => false
```

`dzyga build` compiles these methods for arrays and ranges, except `partition`, `group_by` and `parallel_map`, see [Blocks in a compiled program](../language/functions.md#in-a-compiled-program). It does not compile a type with the mixin or a parameter of the type `Enumerable` yet.

## Methods

### `all? { |element| ... } → Bool`

Whether the block says "yes" for every element. `true` if there are none.

```ruby
[1, 2].all? { |n| n > 1 }  # => false
```

### `any? { |element| ... } → Bool`

Whether the block says "yes" for at least one element. Stops at the first one.

```ruby
[1, 2].any? { |n| n > 1 }  # => true
```

### `count { |element| ... } → Int`

For how many elements the block says "yes".

```ruby
[1, 2, 3, 4].count { |n| n > 1 }  # => 3
```

### `each_slice(n) { |part| ... } → self`

Calls the block with arrays of `n` elements. The last one can be shorter. `n` less than 1 is a `CallError`.

```ruby
(1..5).each_slice(2) { |part| puts part }
```

```text
[1, 2]
[3, 4]
[5]
```

### `each_with_index { |element, index| ... } → self`

Calls the block with every element and its number, starting from 0.

```ruby
["a", "b"].each_with_index { |text, i| puts "#{i} #{text}" }
```

```text
0 a
1 b
```

### `find { |element| ... } → T?`

The first element for which the block says "yes", `nil` if there is none.

```ruby
[1, 2, 3, 4].find { |n| n > 2 }  # => 3
(1..).find { |n| n * n > 50 }    # => 8
```

### `first → T?`

The first element, `nil` if there are none.

```ruby
Set[5, 6].first   # => 5
Set[5, 6].first!  # => 5
```

`first!` gives `T` and raises `EmptyError` if there are none. A `Hash` has no such method.

### `first(n) → Array`

The first `n` elements, or all of them if there are fewer. A negative `n` is a `CallError`.

```ruby
[5, 2, 8].first(2)  # => [5, 2]
(5..).first(2)      # => [5, 6]
[5].first(3)        # => [5]
```

### `flat_map { |element| ... } → Array`

Joins the arrays from the block into one.

```ruby
[1, 2].flat_map { |n| [n, n * 10] }  # => [1, 10, 2, 20]
```

### `group_by { |element| ... } → Hash`

A `Hash`: the key is the answer of the block, the value is an array of the elements with this answer. The answer must fit as a [key](Hash.md#keys).

```ruby
["ab", "c", "de"].group_by(&:size)  # => {2 => ["ab", "de"], 1 => ["c"]}
```

### `include?(x) → Bool`

Whether there is an element equal to `x`.

```ruby
[1, 2].include?(2)  # => true
```

### `map { |element| ... } → Array`

An array of the block's results.

```ruby
Set[3, 1].map { |n| n * 2 }  # => [6, 2]
```

### `max → T?`

The largest element by `<`, `nil` if there are none. The first one if several are equal. Works with the same elements as `sort`.

```ruby
[3, 1, 2].max  # => 3
(1..4).max!    # => 4
```

`max!` gives `T` and raises `EmptyError` if there are none. A `Hash` has no such method.

### `max_by { |element| ... } → T?`

The element with the largest answer of the block.

```ruby
["ccc", "a", "bb"].max_by(&:size)  # => "ccc"
```

### `min → T?`

The smallest element, `nil` if there are none.

```ruby
["b", "a"].min  # => "a"
(1..4).min!     # => 1
```

`min!` gives `T` and raises `EmptyError` if there are none. A `Hash` has no such method.

### `min_by { |element| ... } → T?`

The element with the smallest answer of the block.

```ruby
["ccc", "a", "bb"].min_by(&:size)  # => "a"
```

### `none? { |element| ... } → Bool`

Whether the block does not say "yes" for any element.

```ruby
[1, 2].none? { |n| n > 2 }  # => true
```

### `parallel_map(limit: n) { |element| ... } → Array`

An array of the block's results in the order of the elements, like `map`. It is made to work with several elements at once, no more than `limit`. `limit` is obligatory, less than 1 is a `CallError`.

**For now the blocks run one after another, so it is not faster than `map`.** The rules below already work, and a program will not have to change when real parallel work appears. Do not rely on the order in which different elements print something or call actors: only the order of the results is promised.

```ruby
error NotFound
  url : String
end

PAGES = {"/" => "Welcome", "/about" => "About us"}

def download(url : String) : String raises NotFound
  PAGES[url] ?? raise NotFound.new(url: url)
end

urls = ["/about", "/"]
(urls.parallel_map(limit: 10) { |url| download(url) })                # => ["About us", "Welcome"]
["/", "/shop"].parallel_map(limit: 10) { |url| download(url) rescue "none" }  # => ["Welcome", "none"]
```

The first error stops everything: new blocks do not start, the ready results are lost, and the error goes further from the call.

Every call of the block gets its own copies of the element and of everything outside that it reads. Changes stay in the copy:

```ruby
rows = [[3, 1], [2]]
sizes = rows.parallel_map(limit: 2) do |row|
  row << 0
  row.size
end
sizes  # => [3, 2]
rows   # => [[3, 1], [2]]
```

- The block cannot change an outer variable, with `<<` and `[]=` too. Return a value and put the results together after the call.
- `break` and `return` do not work in the block. `next` ends the work with one element.
- Copies take time. If the block needs one field of a large object, put it into a variable before the call.
- An [actor](../language/actors.md) is not copied: all the blocks call the same one. In a method of an actor the block cannot use `self`, fields and own methods, so put a field into a variable first. The actor takes no messages until the blocks end.
- `&f` with a lambda works by the same rules, but they are checked when the program gets to the call, and a broken one is a `CallError`. The same is true for a [dynamic file](../language/types.md#dynamic).
- A range without an end is a `CallError`.

```ruby
total = 0
[1, 2].parallel_map(limit: 2) { |n| total += n }  # error: it cannot change `total` outside of it
```

```ruby
[1, 2].parallel_map(limit: 2) { |n| n * 2 }.sum  # => 6
```

### `partition { |element| ... } → (Array, Array)`

Two arrays: the elements for which the block says "yes", and the rest.

```ruby
big, small = [5, 1, 8].partition { |n| n > 3 }
big    # => [5, 8]
small  # => [1]
```

### `reduce(start) { |result, element| ... } → result`

Goes over the elements with a result: the block gets the previous one and gives the next one. The value to start with is obligatory.

```ruby
[1, 2, 3].reduce(10) { |sum, n| sum + n }  # => 16
```

### `reject { |element| ... } → Array`

The elements for which the block does not say "yes".

```ruby
[1, 2, 3, 4].reject { |n| n > 2 }  # => [1, 2]
```

### `select { |element| ... } → Array`

The elements for which the block says "yes".

```ruby
Set[3, 1].select { |n| n > 1 }  # => [3]
```

### `sort → Array`

The elements in ascending order. It sorts numbers, strings, and objects and structs with [their own `<=>`](../language/objects.md#order). Equal elements keep their places.

```ruby
Set[3, 1].sort  # => [1, 3]
```

### `sort_by { |element| ... } → Array`

The elements in the order of the block's answers. The block is called once for every element.

```ruby
["ccc", "a", "bb"].sort_by(&:size)  # => ["a", "bb", "ccc"]
```

### `sum → number`

The sum of the numbers, 0 if there are none.

```ruby
Set[1.5, 2.0].sum  # => 3.5
```

### `to_a → Array`

A new array of the elements.

```ruby
Set[3, 1].to_a  # => [3, 1]
```
