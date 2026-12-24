# `enum` и ветки `in`

[Документация](../../README.md) · назад: [Классы, структуры и модули](objects.md) · дальше: [`nil`](nil.md)

## `enum`

У варианта могут быть данные.

```ruby
enum Payment
  pending
  paid(sum : Int)
  failed(reason : String)
end

waiting : Payment = :pending
puts waiting                              # => pending
puts Payment.paid(100)                    # => paid(sum: 100)
Payment.paid(100) == Payment.paid(100)    # => true
```

Там, где написан тип `enum`, вариант без данных можно писать символом: `:pending`. Данные достают веткой `in`.

## `case`

```ruby
enum Payment
  pending
  paid(sum : Int)
end

def next_step(payment : Payment, total : Int) : String
  case payment
    in :pending                  then "ждём оплату"
    in :paid(sum) if sum < total then "не хватает #{total - sum}"
    in :paid(_)                  then "отправляем"
  end
end

next_step(:pending, 100)          # => "ждём оплату"
next_step(Payment.paid(70), 100)  # => "не хватает 30"
next_step(Payment.paid(100), 100) # => "отправляем"
```

Ветки проверяются сверху вниз, выполняется первая подходящая, `case` возвращает её значение. Если не подошла ни одна, сейчас это `panic`. После проверки типов это будет ошибка до запуска.

## Ветки прямо в `def`

По одному образцу на параметр:

```ruby
def fib(n : Int) : Int
  in 0 | 1 then n
  in _     then fib(n - 1) + fib(n - 2)
end

fib(10)  # => 55
```

## Образцы

| Образец | Подходит |
|---|---|
| `_` | всё |
| `x` | всё, кладёт значение в `x` |
| `0`, `"сеть"`, `:ok`, `nil` | такое же значение |
| `1 \| 2` | любой из образцов |
| `3..9`, `10..` | число в диапазоне |
| `:paid(sum)` | вариант, кладёт данные в `sum` |
| `Point(x: 0, y:)` | поле `x` равно 0, `y` попадает в переменную |
| `d : Dog` | объект класса `Dog` или наследника |

Образцы можно вкладывать, после `if` идёт условие. Длинную ветку пишут с новой строки, без `then`:

```ruby
struct Point
  x : Int
  y : Int
end

def place(point : Point) : String
  in Point(x: 0, y: 0) then "центр"
  in Point(x: 0, y:)
    side = y > 0 ? "вверху" : "внизу"
    "на оси, #{side}"
  in _ then "в стороне"
end

place(Point.new(x: 0, y: 5))  # => "на оси, вверху"
place(Point.new(x: 3, y: 5))  # => "в стороне"
```

Разбирать в ветке массив (`in [a, b]`) и кортеж (`in (a, b)`) пока нельзя.
