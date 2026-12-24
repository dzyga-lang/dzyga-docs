# Встроенные функции

[Справочник](README.md)

**Функции:** [`puts`](#puts--nil) · [`gets`](#gets--string) · [`ARGS`](#args--arraystring) · [`exit`](#exitкод--0) · [`panic`](#panicтекст) · [`dbg`](#dbgx--x) · [`loop`](#loop-----значение-break) · [`assert`](#assert-условие) · [`assert_raises`](#assert_raisesошибка------error)

### `puts(...) → nil`

Печатает каждый аргумент с новой строки, без аргументов пустую строку.

```ruby
puts "a", 1
puts [nil, "a"]
```

```text
a
1
[nil, "a"]
```

### `gets → String?`

Читает строку ввода без переноса в конце. Когда ввод закончился, `nil`.

```ruby
line = gets
while line
  puts "прочитали: #{line}"
  line = gets
end
```

### `ARGS → Array(String)`

Аргументы после имени файла в `dzyga run файл.dzg аргументы`.

```ruby
limit = ARGS.first?.to_i ?? 10
limit  # => 10
```

### `exit(код = 0)`

Завершает программу из любого места, без аргумента с кодом 0. Перед выходом выполняется `finally`, `rescue` его не ловит.

```ruby
begin
  exit
finally
  puts "конец"
end
puts "сюда не дойдём"
```

```text
конец
```

### `panic(текст)`

Останавливает программу, печатает текст и место в файле, код выхода 1. Поймать нельзя.

```ruby
panic "такого не бывает"  # panic: такого не бывает
```

### `dbg(x) → x`

Печатает в поток ошибок место, выражение и значение, а потом возвращает это значение. Поэтому его можно вставить внутрь любого выражения.

```ruby
x = 5
y = dbg(x * 2) + 1
y  # => 11
```

Напечатает `a.dzg:2:5: x * 2 = 10`.

### `loop { ... } → значение break`

Повторяет блок, пока его не прервут через `break` или `return`. Возвращает значение `break`.

```ruby
n = 0
found = loop do
  n += 1
  break n if n * n > 50
end
found  # => 8
```

### `assert условие`

В тесте роняет тест, в обычной программе это `panic`. Показывает обе стороны сравнения.

```ruby
assert 1 + 1 == 2
assert 1 + 1 == 3  # panic: assert
```

### `assert_raises(Ошибка, ...) { ... } → Error`

Проверяет, что блок бросил одну из этих ошибок, и возвращает её. Пример: [Тесты](../language/tests.md#assert_raises).
