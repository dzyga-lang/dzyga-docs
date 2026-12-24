# `nil`

[Документация](../../README.md) · назад: [`enum` и ветки `in`](matching.md) · дальше: [Ошибки](errors.md)

`nil` бывает только в типах с `?`: в `String?` лежит строка или `nil`.

| Запись | Что делает |
|---|---|
| `x?.name` | если `x` это `nil`, пропускает всю цепочку и даёт `nil` |
| `x ?? y` | `y`, если `x` это `nil`. `false` остаётся |
| `x ??= y` | записывает `y`, если в `x` сейчас `nil` |
| `find!(1)` | значение, а если там `nil`, `panic` |

```ruby
class User
  name : String
  city : String? = nil
end

def find(id : Int) : User?
  id == 1 ? User.new(name: "Аня") : nil
end

find(1)?.name                  # => "Аня"
find(1)?.city ?? "не указан"   # => "не указан"
find(2)?.name                  # => nil

port : Int? = nil
port ??= 8080
port ??= 3000
port                           # => 8080

find!(1).name                  # => "Аня"
find!(2)                       # panic: find!
```

`!` работает у любой функции или метода, где результат бывает `nil`: `[3, 4].first!`, `"42".to_i!`. Объявить своё имя с `!` нельзя.

## Проверка

```ruby
def greet(name : String?) : String
  return "Привет, гость!" if name == nil
  "Привет, #{name}!"
end

greet("Аня")  # => "Привет, Аня!"
greet(nil)    # => "Привет, гость!"

def describe(number : Int?) : String
  in nil then "не число"
  in n   then "число #{n}"
end

describe("42".to_i)   # => "число 42"
describe("abc".to_i)  # => "не число"
```

Поле могут изменить после проверки, поэтому сначала его кладут в переменную: `city = user.city`, потом `if city`.
