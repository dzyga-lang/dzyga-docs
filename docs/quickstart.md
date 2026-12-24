# Dzyga за 20 минут

Сначала [установи](install.md) `dzyga`. Код можно вводить прямо в консоли:

```bash
dzyga console
```

```
dzyga 1> 1 + 2
=> 3
```

Выйти: `exit` или Ctrl+D. Длинные куски удобнее писать в файл и запускать через `dzyga run --watch файл.dzg`: программа перезапустится после каждой правки.

В примерах `# =>` показывает значение или то, что напечатает `puts`.

## Переменные и строки

Тип переменной выводится сам.

```ruby
name = "Дзиґа"
spins = 3
speed : Float = 1.5

puts "#{name}: #{spins}, скорость #{speed}"  # => Дзиґа: 3, скорость 1.5
```

## Функции

Типы аргументов и результата обязательны. Результат это последнее выражение.

```ruby
def add(a : Int, b : Int) : Int
  a + b
end

add(2, 3)        # => 5
add(a: 2, b: 3)  # => 5
```

## Условия и циклы

```ruby
for n in 1..3
  puts n % 2 == 0 ? "#{n} чётное" : "#{n} нечётное"
end
```

```text
1 нечётное
2 чётное
3 нечётное
```

## Коллекции и блоки

```ruby
numbers = [5, 2, 8, 1]

numbers.map { |n| n * 10 }     # => [50, 20, 80, 10]
numbers.select { |n| n > 1 }   # => [5, 2, 8]
numbers.sort                   # => [1, 2, 5, 8]

ages = {"Аня" => 30, "Борис" => 25}
ages["Аня"]   # => 30
ages["Вера"]  # => nil
```

## Классы

Поля объявляют с типом, `new` создаётся сам. Внутри поле пишут без `@`.

```ruby
class Counter
  name : String
  count : Int = 0

  def increment(by : Int = 1)
    count += by
  end
end

clicks = Counter.new(name: "Клики")
clicks.increment
clicks.increment(by: 4)
puts clicks  # => Counter(name: "Клики", count: 5)
```

## Варианты и ветки

```ruby
enum Payment
  pending
  paid(sum : Int)
end

def text(payment : Payment) : String
  in :pending   then "ждём оплату"
  in :paid(sum) then "получили #{sum}"
end

text(:pending)          # => "ждём оплату"
text(Payment.paid(70))  # => "получили 70"
```

## `nil`

`nil` бывает только там, где в типе есть `?`.

```ruby
def find(id : Int) : String?
  id == 1 ? "Аня" : nil
end

find(1) ?? "гость"  # => "Аня"
find(2) ?? "гость"  # => "гость"
find(2)?.size       # => nil
```

## Ошибки

По `raises` в сигнатуре видно, что может пойти не так. `try` передаёт ошибку дальше, `rescue` ловит.

```ruby
error NotFound
  id : Int
end

def load(id : Int) : String raises NotFound
  raise NotFound.new(id: id) if id > 2
  "user#{id}"
end

begin
  puts try load(1)
  puts try load(7)
rescue e : NotFound
  puts "нет такого: #{e.id}"
end
```

```text
user1
нет такого: 7
```

## Тесты

Тесты пишут рядом с кодом и запускают командой `dzyga test файл.dzg`.

```ruby
def double(n : Int) : Int
  n * 2
end

test "удваивает" do
  assert double(4) == 8
end
```

## Что дальше

- разделы о языке: [основы](language/basics.md), [функции](language/functions.md), [классы](language/objects.md), [ветки](language/matching.md), [`nil`](language/nil.md), [ошибки](language/errors.md), [тесты](language/tests.md), [проект](language/project.md)
- [справочник по типам](api/README.md)
- [команда `dzyga`](cli.md)
