# `JSON`

[Reference](README.md)

Turns values into JSON and reads them back into the type you name.

**Methods:** [`to_json`](#to_json--string) · [`JSON.parse`](#jsonparsetext-type--type-raises-jsonerror)

## Which types have JSON

`Int`, `Float`, `Bool`, `String`, an `enum` without data, a class or a struct with `include Json`, a [struct of one value](../language/objects.md#one-value-inside-struct-orderidint) like `struct OrderId(Int)`, `Array` and `Hash(String, ...)` of them, and any of these with `?`.

`include Json` checks the fields before the program starts:

```ruby
class Order
  include Json
  id : Int
  tags : Set(String)
end   # error: field `tags` of class `Order`: there is no JSON for `Set(String)`
```

`private` and `lazy` fields do not get into JSON, so they can have any type. A subclass has JSON too, together with its own fields. `include Json` inside `extend` is not supported yet, and a type with `include Json` cannot have its own `to_json`.

## `to_json → String`

Text without extra spaces. Fields go in the order they are declared, `nil` is `null`, a variant of an `enum` is its name:

```ruby
enum Status
  draft
  paid
end

struct Order
  include Json
  id : Int
  total : Float
  status : Status = :draft
  note : String? = nil
  private key : String = "x"
end

puts Order.new(id: 1, total: 2).to_json
puts ["a", "b"].to_json, "say \"hi\"".to_json
```

```text
{"id":1,"total":2.0,"status":"draft","note":null}
["a","b"]
"say \"hi\""
```

The value of the field is written, a [getter](../language/objects.md) is not called.

`[1..2].to_json` is an error before the start: a range has no JSON. In a dynamic file it is a `NoMethodError`. A variant with data, `NaN`, infinity and an object that contains itself stop the program everywhere, `rescue` can catch that.

## `JSON.parse(text, type) → type raises JsonError`

Reads the whole text into this type. A text that does not fit is a `JsonError`, and its message has the path to the wrong place:

```ruby
struct Order
  include Json
  id : Int
  size : Int = 5
  note : String?
end

def read(text : String)
  puts JSON.parse(text, Array(Order))
rescue e : JsonError
  puts e.message
end

read("[{\"id\": 1, \"note\": null}]")
read("[{\"id\": \"x\", \"note\": null}]")
read("[{\"id\": 1}]")
read("[1, 2")
```

```text
[Order(id: 1, size: 5, note: nil)]
[0].id: expected Int, got a string
[0].note: expected String?, got nothing: there is no such key
line 1, column 6: expected `,` or `]`, the text ends here
```

The type can be any one that has JSON:

```ruby
puts JSON.parse("[1, 2]", Array(Int))                    # => [1, 2]
puts JSON.parse("{\"a\": true}", Hash(String, Bool))     # => {"a" => true}
puts JSON.parse("2", Float)                              # => 2.0
JSON.parse("2.5", Int)                                   # JsonError: expected Int, got a fractional number
```

The type can come from a parameter [`Type(T)`](../language/generics.md#a-type-as-an-argument), so a function of your own can read any type:

```ruby
def load(text : String, type : Type(T)) : T raises JsonError forall T
  JSON.parse(text, type)
end

puts load("[1, 2]", Array(Int))                          # => [1, 2]
load("[]", Set(Int))                                     # error: there is no JSON for `Set(Int)`
```

- an object is created as with `new`, with setters and default values, but only after the whole text has been checked
- a field without a key takes its default value. Without one it is an error, for `note : String?` too
- `null` fits only a type with `?`
- extra keys and keys of `private` fields are skipped, and of two equal keys the last one is taken
- a `private` field without a default value cannot be read, so such a type is an error before the start
- values nested deeper than 1000 are an error, in both directions
