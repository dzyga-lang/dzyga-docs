# Installation

Prebuilt binaries are available for macOS and Linux, on ARM and x86-64.

1. Install with Homebrew:

   ```bash
   brew install dzyga-lang/tap/dzyga
   ```

   or with [mise](https://mise.jdx.dev):

   ```bash
   mise use -g github:dzyga-lang/dzyga
   ```

2. Check:

   ```bash
   dzyga --version
   ```

3. Run your first program. In the file `hello.dzg`:

   ```ruby
   puts "Hello, Dzyga!"  # => Hello, Dzyga!
   ```

   ```bash
   dzyga run hello.dzg
   ```

## Update

```bash
brew upgrade dzyga
```

or with mise:

```bash
mise use -g github:dzyga-lang/dzyga@latest
```

What changed: [Changelog](../CHANGELOG.md).

## From source

You need Git and [Rust](https://www.rust-lang.org/tools/install) 1.96 or newer.

```bash
git clone https://github.com/dzyga-lang/dzyga.git
cd dzyga
cargo install --path crates/dzyga
```

The command goes to `~/.cargo/bin`, this directory must be in your `PATH`.

## Editor

There is an [extension](https://github.com/dzyga-lang/dzyga-vscode) for VS Code: highlighting, errors while you type, go to definition, types on hover, formatting, running a file with the ▶ button. Its README explains how to install it.

In another editor that supports LSP, set the command [`dzyga lsp`](cli.md#dzyga-lsp) for `.dzg` files and `Spinfile`.

Next: [Dzyga in 20 minutes](quickstart.md).
