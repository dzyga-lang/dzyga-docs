# Классы, структуры и модули

[Документация](../../README.md) · назад: [Функции, блоки и лямбды](functions.md) · дальше: [`enum` и ветки `in`](matching.md)

## Классы

```ruby
class Counter
  name : String
  count : Int = 0

  def increment(by : Int = 1)
    count += by
  end

  def to_s : String
    "#{name}: #{count}"
  end
end

clicks = Counter.new(name: "Клики")
same = clicks
same.increment(by: 5)
puts clicks  # => Клики: 5
```

- `new` создаётся сам, поля передают по имени. Поле без значения по умолчанию обязательно.
- Объект передаётся по ссылке: `clicks` и `same` это один счётчик.
- Без своего `to_s` объект выводится как `Counter(name: "Клики", count: 5)`.

## Поля

| Запись | Читать снаружи | Менять снаружи |
|---|---|---|
| `name : String` | да | нет |
| `writable name : String` | да | да |
| `private name : String` | нет | нет |
| `lazy total : Int = sum` | да | нет |

```ruby
class User
  name : String
  writable theme : String = "light"
  email : String

  def email=(value : String)
    email = value.strip.downcase
  end

  def rename(name : String)
    self.name = name
  end
end

user = User.new(name: "Аня", email: " Anya@Example.com ")
user.theme = "dark"
user.rename("Анна")
user.name           # => "Анна"
user.email          # => "anya@example.com"
user.name = "Оля"   # panic: name
```

- Геттер это `def email : String`, сеттер `def email=(value : String)`. `new` тоже пишет через сеттер.
- Если параметр назван как поле, поле пишут через `self`.

`lazy` считается при первом чтении и запоминается:

```ruby
class Report
  prices : Array(Int)
  lazy total : Int = prices.sum
end

Report.new(prices: [10, 20]).total  # => 30
```

## `private`

```ruby
class Account
  owner : String

  def show : String
    "#{owner}: #{state}"
  end

  private

  balance : Int = 100

  def state : String
    balance > 0 ? "есть деньги" : "пусто"
  end
end

Account.new(owner: "Аня").show  # => "Аня: есть деньги"
```

Всё ниже `private` видно только внутри класса, наследнику тоже не видно. Можно закрыть и одно: `private def state : String`.

## Методы класса

```ruby
class User
  name : String

  def self.guest : User
    new(name: "гость")
  end
end

User.guest.name  # => "гость"
```

## Наследование

```ruby
class Animal
  name : String

  def voice : String
    "..."
  end
end

class Dog < Animal
  tricks : Int = 0

  def voice : String
    "гав#{super}"
  end
end

Dog.new(name: "Рекс", tricks: 3).voice  # => "гав..."
```

`super` без скобок вызывает метод родителя с теми же аргументами, `super(...)` с другими.

## Структуры

`struct` объявляют как класс, но он копируется при присваивании и передаче, а сравнивается по полям.

```ruby
struct Point
  x : Int
  y : Int

  def +(other : Point) : Point
    Point.new(x: x + other.x, y: y + other.y)
  end
end

start = Point.new(x: 1, y: 2)
moved = start
moved.x = 10
start          # => Point(x: 1, y: 2)
start + moved  # => Point(x: 11, y: 4)

start.with(x: 5)                  # => Point(x: 5, y: 2)
start == Point.new(x: 1, y: 2)    # => true
```

`with` возвращает копию, где другие только названные поля.

## Свои операторы

В `class` и `struct` можно определить `+`, `-`, `*`, `/`, `%`, `==`, `<=>`, `[]`, `[]=` и `<<`. `!=` получается из `==`, а `<`, `<=`, `>`, `>=` из `<=>`. Вместе с `==` нужно написать и `hash`.

```ruby
struct Version
  major : Int

  def <=>(other : Version) : Int
    major <=> other.major
  end
end

Version.new(major: 1) < Version.new(major: 2)  # => true
```

## Модули

`module` группирует функции, константы и типы. В модуле пишут просто `def`, без `self`.

```ruby
module Shop
  CURRENCY = "грн"

  def format(price : Int) : String
    "#{price} #{CURRENCY}"
  end

  class Item
    name : String
    price : Int

    def to_s : String
      "#{name}: #{format(price)}"
    end
  end
end

Shop::CURRENCY                               # => "грн"
Shop.format(50)                              # => "50 грн"
puts Shop::Item.new(name: "Чай", price: 120) # => Чай: 120 грн
```

Константы и типы берут через `::`, функции через точку. Имя ищется изнутри наружу, поэтому внутри `Item` видны и `format`, и `CURRENCY`. Подмешать модуль в класс пока нельзя: миксины будут на этапе 3.
