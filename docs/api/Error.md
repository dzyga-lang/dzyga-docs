# `Error`

[Reference](README.md)

The common type for all errors declared with `error`. How to raise and catch them: [Errors](../language/errors.md).

```ruby
error Invalid
  field : String
end

e = Invalid.new(field: "name")
e.field  # => "name"
puts e   # => Invalid
```

`rescue e : Error` catches any error. Errors can have [a common parent](../language/errors.md#groups-of-errors): `error Timeout < HttpError`. `puts` prints the `message`. The fields of an error cannot be changed after it is created.

## Fields

### `message : String`

The text of the error. By default it is the full name of the error, your own value is set in the declaration or in `new`.

```ruby
error Timeout
end

error NotFound
  id : Int
  message : String = "no user #{id}"
end

Timeout.new.message                # => "Timeout"
Timeout.new(message: "oh").message # => "oh"
NotFound.new(id: 7).message        # => "no user 7"
```
