# Dzyga для тех, кто знает Ruby

Синтаксис похож, но это другой язык. Здесь то, на чём рубист споткнётся первым.

## Главное

- Типы полей, аргументов и результата обязательны: `def add(a : Int, b : Int) : Int`.
- `nil` бывает только в типах с `?`: `String?`.
- Ошибки видны в сигнатуре (`raises NotFound`) и в месте вызова (`try load(1)`).
- Поля без `@`. Снаружи поле только читают, запись открывает `writable`.
- `new` создаётся сам и принимает поля по имени, `initialize` не нужен.
- Любой аргумент функции можно передать по имени.
- `struct` копируется, `class` передаётся по ссылке.
- Объявленные классы нельзя открыть и дописать.

## Что писать вместо привычного

| Ruby | Dzyga |
|---|---|
| `'текст'` | `"текст"` |
| `"a" + b` | `"a#{b}"` |
| `a; b` | каждая команда на своей строке |
| `@name` | `name`, а если так же назван параметр, `self.name` |
| `attr_accessor :name` | `writable name : String` |
| `attr_reader :name` | `name : String` |
| `x \|\|= 1` | `x ??= 1` |
| `user&.name` | `user?.name`, при `nil` пропускается вся цепочка |
| `and`, `or`, `not` | `&&`, `\|\|`, `!` |
| `unless x` | `if !x` |
| `until x` | `while !x` |
| `case x when 1, 2` | `case x` и `in 1 \| 2` |
| `else` в `case` | `in _` |
| `yield x` | `try block.call(x)` и `&block : Int -> Int` в сигнатуре |
| `-> { 5 }`, `-> x { x }` | `->() { 5 }`, `->(x : Int) { x }` |
| `lambda.(1)`, `lambda[1]` | `lambda.call(1)` |
| `raise "текст"` | `panic "текст"` или своя `error` |
| `class NotFound < StandardError` | `error NotFound` |
| `rescue NotFound => e` | `rescue e : NotFound` |
| `ensure` | `finally` |
| `{a: 1}` | `{"a" => 1}` или `struct` |
| `%w[a b]` | `["a", "b"]` |
| `<<~TEXT` | `"""` |
| `a, b = 1, 2` | `a, b = (1, 2)` |
| `def self.f` в модуле | `def f` |
| `items[-1]` | `items.last` |
| `items[1, 2]` | `items[1..2]` |
| `items.sort!` | `items.sort_in_place` |
| `ARGV` | `ARGS` |

## Похоже, но работает иначе

`!` в конце вызова не значит «меняет сам объект». Он превращает `nil` или ошибку в `panic`:

```ruby
"42".to_i!   # => 42
"abc".to_i   # => nil
"abc".to_i!  # panic: to_i!
```

`to_i` не угадывает число из начала строки:

```ruby
"42abc".to_i  # => nil
```

Массив не растёт от записи за конец, а чтение за концом это `panic`:

```ruby
items = [1, 2]
items[5] = 1  # panic: 5
```

У `&&` и `||` результат всегда `Bool`, для значения по умолчанию есть `??`:

```ruby
name : String? = "Аня"
name && name.size  # => true
name ?? "гость"    # => "Аня"
```

## Что совпадает

Интерполяция `#{}`, `if` в конце строки, `?:`, блоки `{ }` и `do ... end`, `&:name`, `*args`, диапазоны `1..5` и `1...5`, `private` отдельной строкой, `super`, операторы через `def +(other)`.

Регулярных выражений, `include`, `require`, `method_missing`, `send` и `eval` сейчас нет.
