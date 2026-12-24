# Установка

Готовые сборки есть для macOS и Linux, на ARM и x86-64.

1. Поставить через Homebrew:

   ```bash
   brew install dzyga-lang/tap/dzyga
   ```

   или через [mise](https://mise.jdx.dev):

   ```bash
   mise use -g github:dzyga-lang/dzyga
   ```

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

## Из исходников

Нужны Git и [Rust](https://www.rust-lang.org/tools/install) 1.96 или новее.

```bash
git clone https://github.com/dzyga-lang/dzyga.git
cd dzyga
cargo install --path crates/dzyga
```

Команда ляжет в `~/.cargo/bin`, эта папка должна быть в `PATH`.

## Редактор

Для VS Code есть [расширение](https://github.com/dzyga-lang/dzyga-vscode): подсветка, переход к объявлению, запуск файла кнопкой ▶. Как поставить, написано в его README.

Дальше: [Dzyga за 20 минут](quickstart.md).
