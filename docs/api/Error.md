# `Error`

[Справочник](README.md)

Общий тип для всех ошибок, которые объявили через `error`. Как бросать и ловить: [Ошибки](../language/errors.md).

```ruby
error Invalid
  field : String
end

e = Invalid.new(field: "name")
e.field  # => "name"
puts e   # => Invalid
```

`rescue e : Error` ловит любую ошибку. `puts` печатает `message`. Поля ошибки после создания менять нельзя.

## Поля

### `message : String`

Текст ошибки. По умолчанию это её полное имя, своё значение задают в объявлении или в `new`.

```ruby
error Timeout
end

error NotFound
  id : Int
  message : String = "нет пользователя #{id}"
end

Timeout.new.message                # => "Timeout"
Timeout.new(message: "ой").message # => "ой"
NotFound.new(id: 7).message        # => "нет пользователя 7"
```
