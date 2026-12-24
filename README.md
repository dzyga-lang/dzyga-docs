# Документация Dzyga

Dzyga это язык программирования с синтаксисом в духе Ruby и строгими типами. Компилятор написан на Rust, файлы называются `.dzg`.

```ruby
def greet(name : String, greeting : String = "Привет")
  puts "#{greeting}, #{name}!"
end

greet("Аня")
["Борис", "Вера"].each { |name| greet(name, greeting: "Здравствуй") }
```

```text
Привет, Аня!
Здравствуй, Борис!
Здравствуй, Вера!
```

> Язык в начале пути, выпущенных версий ещё нет. Программы выполняет интерпретатор. Типы в сигнатурах писать нужно, но сверять их `dzyga` ещё не умеет: `add("а", 1)` упадёт только во время работы. Подробнее: [что готово](#что-готово).

## Установка

- [Установка](docs/install.md): собрать `dzyga` из исходников и запустить первую программу

## С чего начать

- [Dzyga за 20 минут](docs/quickstart.md): короткий проход по языку
- [Dzyga для тех, кто знает Ruby](docs/from-ruby.md): чем отличается и что писать вместо привычного
- [Примеры программ](https://github.com/dzyga-lang/dzyga/tree/main/examples): программы и их вывод

## Язык

| Страница | О чём |
|---|---|
| [Основы](docs/language/basics.md) | переменные, числа, строки, условия, циклы |
| [Функции, блоки и лямбды](docs/language/functions.md) | `def`, именованные аргументы, `*parts`, `&block`, `->` |
| [Классы, структуры и модули](docs/language/objects.md) | `class`, `struct`, поля, наследование, `lazy`, `module` |
| [`enum` и ветки `in`](docs/language/matching.md) | варианты с данными, `case`, образцы |
| [`nil`](docs/language/nil.md) | `T?`, `?.`, `??`, `??=`, вызовы с `!` |
| [Ошибки](docs/language/errors.md) | `error`, `raises`, `try`, `rescue`, `finally`, `panic` |
| [Тесты](docs/language/tests.md) | `test`, `describe`, `let`, `assert` |
| [Проект из нескольких файлов](docs/language/project.md) | `Spinfile`, какие имена видны |

## Справочник

Встроенные типы и их методы, по странице на тип: [весь список](docs/api/README.md).

[`Int`](docs/api/Int.md) ·
[`Float`](docs/api/Float.md) ·
[`String`](docs/api/String.md) ·
[`Array`](docs/api/Array.md) ·
[`Hash`](docs/api/Hash.md) ·
[`Set`](docs/api/Set.md) ·
[`Range`](docs/api/Range.md) ·
[кортеж](docs/api/Tuple.md) ·
[лямбда](docs/api/Lambda.md) ·
[`Error`](docs/api/Error.md) ·
[встроенные функции](docs/api/functions.md)

## Инструменты

- [Команда `dzyga`](docs/cli.md): `run`, `run --watch`, `test`, `console`
- [Расширение для VS Code](https://github.com/dzyga-lang/dzyga-vscode): подсветка, переходы к объявлению, запуск файла

## Что нового

- [Список изменений](CHANGELOG.md)

## Что готово

| Этап | Что в нём | |
|---|---|---|
| 1 | интерпретатор: функции, классы, модули, коллекции, `nil`, ошибки, тесты, проект, консоль | работает |
| 2 | проверка типов до запуска, проба скорости на LLVM, потом LSP | ещё нет |
| 3 | миксины, макросы, декораторы, `Json`, `Log` | ещё нет |
| 4 | акторы и контракты | ещё нет |
| 5 | машинный код для всего языка, пакеты `spin`, форматтер | ещё нет |

На то, чего ещё нет, `dzyga` обычно отвечает «пока не умею …».

## Для разработчиков языка

- [dzyga](https://github.com/dzyga-lang/dzyga): компилятор
- [dzyga-specs](https://github.com/dzyga-lang/dzyga-specs): спеки, точное поведение языка
- [prototype-docs](https://github.com/dzyga-lang/prototype-docs): решения и открытые вопросы

## Как устроена эта документация

Страницы пишут в Markdown, `build.py` собирает из них сайт. После отправки в `main` его выкладывает GitHub Actions.

```bash
pip install -r requirements.txt
python3 build.py               # сайт в папке _site
python3 check.py путь/к/dzyga  # запустить все примеры и проверить ссылки
```

Новую страницу добавляют в `GROUPS` в `build.py`.
