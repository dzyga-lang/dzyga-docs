# Ошибки

[Документация](../../README.md) · назад: [`nil`](nil.md) · дальше: [Тесты](tests.md)

Ошибок два вида:

- ожидаемые: `error`, `raise`, `raises` в сигнатуре. Их ловят;
- поломки: `panic`. Программа останавливается, `rescue` их не ловит.

## Объявить и бросить

```ruby
error NotFound
  id : Int
  message : String = "нет пользователя #{id}"
end

def find(id : Int) : String raises NotFound
  raise NotFound.new(id: id) if id > 2
  "user#{id}"
end

def title(id : Int) : String raises NotFound
  "Имя: #{try find(id)}"
end

try title(1)  # => "Имя: user1"
```

- `message` есть у каждой ошибки, по умолчанию это её имя.
- `raises` пишут в сигнатуре, ошибок может быть несколько: `raises NotFound, Invalid`.
- `try` передаёт ошибку тому, кто вызвал функцию.
- `raise Timeout` это то же, что `raise Timeout.new`, если у всех полей есть значения.
- `raises` и `try` пока не сверяются до запуска, это этап 2.

## Поймать

```ruby
error NotFound
  id : Int
end

error Timeout
end

def load(id : Int) : String raises NotFound, Timeout
  raise Timeout if id == 0
  raise NotFound.new(id: id) if id > 2
  "user#{id}"
end

def report(id : Int)
  puts try load(id)
rescue e : NotFound
  puts "нет #{e.id}"
rescue e : Error
  puts "ошибка: #{e.message}"
finally
  puts "готово"
end

report(1)
report(5)
report(0)

guest = load(5) rescue "гость"
puts guest
```

```text
user1
готово
нет 5
готово
ошибка: Timeout
готово
гость
```

- `rescue` проверяются сверху вниз. `Error` ловит любую ошибку, `rescue NotFound, Timeout` несколько.
- `finally` выполняется всегда, даже после `return` и `panic`.
- `rescue` и `finally` можно писать в `def` и в блоке `do ... end`, а в другом месте нужен `begin ... end`. `begin` возвращает значение.
- `x = load(5) rescue "гость"` подставляет значение вместо ошибки, `try` не нужен.

## Ошибка в блоке

Если ошибка выходит из блока, `try` нужен и внутри, и перед вызовом:

```ruby
error NotFound
end

def find(id : Int) : String raises NotFound
  raise NotFound if id > 2
  "user#{id}"
end

try [1, 2].map { |id| try find(id) }        # => ["user1", "user2"]
[1, 5].map { |id| find(id) rescue "гость" } # => ["user1", "гость"]
```

## `panic`

Останавливает программу с местом в файле и кодом 1. Для того, чего быть не должно.

```ruby
def half(n : Int) : Int
  panic "нужно чётное" if n % 2 == 1
  n / 2
end

half(4)  # => 2
half(3)  # panic: нужно чётное
```

`!` после имени превращает ошибку в `panic`: `find!(1)`, тогда `try` не нужен.
