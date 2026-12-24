# Установка

Готовых сборок пока нет, `dzyga` собирают из исходников. Нужны Git и [Rust](https://www.rust-lang.org/tools/install) 1.96 или новее.

1. Скачать и собрать:

   ```bash
   git clone git@github.com:dzyga-lang/dzyga.git
   cd dzyga
   cargo install --path crates/dzyga
   ```

   Команда ляжет в `~/.cargo/bin`, эта папка должна быть в `PATH`.

2. Проверить:

   ```bash
   dzyga --version
   ```

3. Запустить первую программу. В файле `hello.dzg`:

   ```ruby
   puts "Привет, Dzyga!"  # => Привет, Dzyga!
   ```

   ```bash
   dzyga run hello.dzg
   ```

## Редактор

Для VS Code есть [расширение](https://github.com/dzyga-lang/dzyga-vscode): подсветка, переход к объявлению, запуск файла кнопкой ▶. Как поставить, написано в его README.

Дальше: [Dzyga за 20 минут](quickstart.md).
