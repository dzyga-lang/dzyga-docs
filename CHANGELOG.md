# Список изменений

Новое сверху. Выпущенных версий пока нет, поэтому изменения собраны по датам. ⚠️ отмечает то, из-за чего старая программа может не запуститься или работать иначе.

В скобках имя изменения, под ним лежит подробное описание в [dzyga-specs](https://github.com/dzyga-lang/dzyga-specs/tree/main/openspec/changes/archive).

## 2026-12-24

### Инструменты

- `dzyga console`: ввод по строкам с ответом сразу (`run-console`)
- `dzyga run --watch`: перезапуск программы после правки (`run-watch`)
- `dzyga test`: параллельный запуск тестов и отчёт (`run-tests`)
- Проект из нескольких файлов со `Spinfile`, `dzyga test` без файла выполняет тесты всего проекта (`run-project`)

### Язык

- Тесты: `test`, `describe`, `context`, `it`, `let`, `before`, `after`, `assert` (`run-tests`)
- `assert_raises` проверяет, что блок бросил ошибку, и возвращает её (`run-assert-raises`)
- Поля `lazy`, `exit`, `ARGS`, `gets` и `dbg` (`run-scripts`)
- `*parts` в `def` и `*items` в вызове, `|` и диапазоны в ветках `in`, `rescue A, B`, `private` отдельной строкой, `условие ? a : b`, `raise NotFound` без `new` (`run-ruby-syntax`)
- `&:name` вместо блока, диапазон как значение типа `Range`, срезы `items[1..2]` (`run-short-forms`)
- Ошибки: `error`, `raise`, `try`, `begin`, `rescue`, `finally` (`run-errors`)
- `Hash`, `Set`, кортежи и свой `hash` (`run-collections`)
- `?.`, `??`, `??=` и вызовы с `!`. У строк появился `size` (`run-nil`)

### ⚠️ Ломает старые программы

- Файл, у которого рядом или выше лежит `Spinfile`, видит остальные файлы проекта. Ошибка или повтор имени в любом из них не даст ему запуститься (`run-project`)
- `dzyga run a.dzg b.dzg` запускает `a.dzg` с аргументом `b.dzg` (`run-scripts`)
- Незнакомая опция до имени файла это код выхода 2. Файл с `-` в начале имени запускают как `./-a.dzg` (`run-watch`)
- Если ошибка выходит из блока, `try` нужен и перед вызовом с этим блоком (`run-errors`)
- `def ==` без `def hash` в том же типе это ошибка (`run-collections`)
- Имя с `!` на конце нельзя объявить (`run-nil`)
- `describe "a" do` прямо в файле это группа тестов, даже если есть своя функция `describe` (`run-tests`)
- Заняты имена `Hash`, `Set`, `Error`, `Range` и `ARGS`

## 2026-12-22

Первый день языка: программы запускаются через интерпретатор.

### Инструменты

- `dzyga run файл.dzg` (`run-stage-1a`)
- [Расширение для VS Code](https://github.com/dzyga-lang/dzyga-vscode): подсветка, переход к объявлению, поиск использований, запуск файла

### Язык

- `enum` с данными, `case` и ветки `in` (`run-matching`)
- `module`, `def self.`, константы и типы внутри класса (`run-modules`)
- Наследование и `super` (`run-inheritance`)
- `struct`, `with` и свои операторы (`run-structs`)
- `class` с полями, геттерами и сеттерами (`run-classes`)
- Лямбды (`run-lambdas`)
- Массивы, блоки и `loop` (`run-arrays-and-blocks`)
- Строки сравниваются через `<`, `<=`, `>`, `>=` (`settle-stage-1a-gaps`)
- Переменные, числа, строки, функции, условия и циклы (`parse-stage-1a`, `run-stage-1a`)

### ⚠️ Ломает старые программы

Всё из `settle-stage-1a-gaps`:

- Если из обычных `Float` получилась бесконечность, это `panic`
- `return 5` в функции без типа результата и пустой `return` в функции с типом это ошибка
- `puts`, `panic`, `exit`, `gets`, `loop` и `dbg` нельзя объявить своими функциями прямо в файле
