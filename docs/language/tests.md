# Тесты

[Документация](../../README.md) · назад: [Ошибки](errors.md) · дальше: [Проект из нескольких файлов](project.md)

Тесты пишут в любом файле `.dzg` и запускают командой [`dzyga test`](../cli.md#dzyga-test). `dzyga run` их проверяет, но не выполняет.

```ruby
class Account
  balance : Int = 0

  def deposit(sum : Int)
    balance += sum
  end
end

test "новый счёт пустой" do
  assert Account.new.balance == 0
end

describe Account do
  let acc = Account.new(balance: 100)

  it "пополняется" do
    acc.deposit(50)
    assert acc.balance == 150
  end

  context "пустой" do
    let acc = Account.new

    before do
      acc.deposit(1)
    end

    it "считает с нуля" do
      assert acc.balance == 1
    end
  end
end
```

```text
✓ новый счёт пустой
Account
  ✓ пополняется
  пустой
    ✓ считает с нуля

Тестов: 3, все прошли
```

| Запись | Что делает |
|---|---|
| `test "..." do` | один тест |
| `describe`, `context` | группа, их можно вкладывать |
| `it "..." do` | тест в группе |
| `let acc = ...` | значение для тестов группы. Во вложенной группе его можно заменить |
| `before do`, `after do` | код до и после каждого теста группы |

Каждый тест начинает с нуля и не видит изменений из других. Команды файла вне тестов не выполняются. Тест, который не закончился за 10 секунд, падает.

## `assert`

Если проверка не прошла, отчёт показывает обе стороны:

```text
examples/tests.dzg:61:14: assert не прошёл
  слева:  50
  справа: 40
      assert acc.balance == 40
             ^^^^^^^^^^^^^^^^^
```

`assert` работает и в обычной программе, там это `panic`.

## `assert_raises`

Проверяет, что блок бросил ошибку, и возвращает её:

```ruby
error NotFound
  id : Int
end

def find(id : Int) : String raises NotFound
  raise NotFound.new(id: id)
end

e = assert_raises(NotFound) { try find(8) }
e.id  # => 8
```

Заглушек (`stub`), меток и своего времени на тест пока нет.
