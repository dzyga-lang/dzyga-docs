# `Set`

[Справочник](README.md)

Хранит каждое значение один раз, в порядке добавления. Тип пишут как `Set(Int)`. Передаётся по ссылке. Что можно положить: то же, что в [ключ `Hash`](Hash.md#ключи).

**Методы:** [`delete`](#deletex--bool) · [`each`](#each--значение----set) · [`empty?`](#empty--bool) · [`include?`](#includex--bool) · [`size`](#size--int)

```ruby
ids = Set[1, 2, 2]
ids << 3
ids << 1
ids  # => Set[1, 2, 3]

seen : Set(Int) = Set[]
seen  # => Set[]
```

## Операторы

### `ids << x → Set`

Добавляет значение и возвращает этот же `Set`. Если оно уже есть, ничего не меняется.

```ruby
ids = Set[1]
ids << 2 << 1  # => Set[1, 2]
```

### `a == b → Bool`

Одинаковые ли значения.

```ruby
Set[1, 2] == Set[1, 2]  # => true
```

## Методы

### `delete(x) → Bool`

Убирает значение. `true`, если оно было.

```ruby
ids = Set[1, 2]
ids.delete(2)  # => true
ids.delete(2)  # => false
```

### `each { |значение| ... } → Set`

Вызывает блок для каждого значения. То же через цикл: `for id in ids`. `map` и `select` у `Set` пока нет.

```ruby
Set[3, 1].each { |id| puts id }
```

```text
3
1
```

### `empty? → Bool`

`true`, если значений нет.

```ruby
Set[1].empty?  # => false
```

### `include?(x) → Bool`

Есть ли такое значение.

```ruby
Set[1, 2].include?(2)  # => true
```

### `size → Int`

Сколько значений.

```ruby
Set[1, 2, 2].size  # => 2
```
