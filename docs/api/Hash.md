# `Hash`

[Справочник](README.md)

Значения по ключам. Тип пишут как `Hash(String, Int)`. Порядок такой, в каком ключи добавляли. Передаётся по ссылке, пустому нужен тип.

**Методы:** [`delete`](#deletekey--v) · [`each`](#each--key-value----hash) · [`empty?`](#empty--bool) · [`key?`](#keykey--bool) · [`keys`](#keys--arrayk) · [`size`](#size--int) · [`values`](#values--arrayv)

```ruby
ages = {"Аня" => 30, "Борис" => 25}
counts : Hash(String, Int) = {}
counts  # => {}
```

После `puts` фигурная скобка открыла бы блок, поэтому пишут `puts({"a" => 1})`.

## Операторы

| Запись | Что делает |
|---|---|
| `ages[key]` | значение, а если ключа нет, `nil` |
| `ages[key] = x` | записывает |
| `ages[key] ??= x` | записывает, если там `nil` |

```ruby
counts : Hash(String, Int) = {}
for word in ["да", "нет", "да"]
  counts[word] = (counts[word] ?? 0) + 1
end
counts  # => {"да" => 2, "нет" => 1}
```

## Ключи

Ключом может быть число, строка, символ, `Bool`, `nil`, диапазон, кортеж, вариант `enum`, структура, ошибка и объект класса. Массив, `Hash`, `Set` и лямбда не могут, в том числе внутри кортежа или структуры.

```ruby
points = {(0, 1) => "дом"}
points[(0, 1)]  # => "дом"

bad = {[1] => "a"}  # panic: Array
```

Если у своего типа есть `==`, вместе с ним пишут `def hash : Int`.

## Методы

### `delete(key) → V?`

Убирает ключ и возвращает его значение, а если ключа нет, `nil`.

```ruby
ages = {"Аня" => 30}
ages.delete("Аня")  # => 30
ages.delete("Аня")  # => nil
```

### `each { |key, value| ... } → Hash`

Вызывает блок для каждой пары. То же через цикл: `for name, age in ages`. Размер во время обхода менять нельзя.

```ruby
{"Аня" => 30, "Борис" => 25}.each { |name, age| puts "#{name}: #{age}" }
```

```text
Аня: 30
Борис: 25
```

### `empty? → Bool`

`true`, если ключей нет.

```ruby
{"a" => 1}.empty?  # => false
```

### `key?(key) → Bool`

Есть ли ключ, даже если в нём `nil`.

```ruby
{"a" => 1}.key?("a")  # => true
```

### `keys → Array(K)`

Новый массив ключей.

```ruby
{"a" => 1, "b" => 2}.keys  # => ["a", "b"]
```

### `size → Int`

Сколько ключей.

```ruby
{"a" => 1, "b" => 2}.size  # => 2
```

### `values → Array(V)`

Новый массив значений.

```ruby
{"a" => 1, "b" => 2}.values  # => [1, 2]
```
