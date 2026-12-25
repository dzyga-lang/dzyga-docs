# Settings and environments

Addresses, keys and limits differ on your computer, in tests and on a server. They are collected in a `config`:

```ruby
enum LogLevel
  debug
  info
end

config App
  database_url : String = env("DATABASE_URL", default: "postgres://localhost/shop")
  log_level : LogLevel = env("LOG_LEVEL", default: :info)
  page_size : Int = 20
end

puts App.page_size       # => 20
puts App.log_level       # => info
```

All values are known before the first line of the program. If something is missing or has a wrong type, the program does not start and shows all the errors at once:

```text
main.dzg:2:3: `App.url` in environment `development`: there is no variable `URL`
```

- `env("NAME")` takes a variable of the system, `default:` is for the case when it is not set. The name is a plain string, so a search in the code finds it.
- A field is a `String`, `Int`, `Float`, `Bool` or an `enum` without data. A variable is text, it is turned into the type of the field: `5`, `true`, `debug`.
- With `?` after the type a missing variable is `nil`.
- A value is written right there: a number, a string, `true`, `false`, `nil` or `:name` of an `enum`. A constant or a call does not fit, they are not ready yet.
- Nobody can change a `config`, so all [actors](actors.md) read the same one without copies.
- It is declared directly in a file or in a module. `config` cannot be typed in the [console](../cli.md#dzyga-console).

## Secrets

```ruby
config App
  secret api_key : String? = env("API_KEY")
end

puts App.api_key ?? "no key"     # => no key
```

- A secret is a `String` or `String?` and only comes from a variable: it cannot be written in the code.
- `puts App`, `dbg` and `Log` show `[hidden]` instead of it. The log hides it inside any text too.
- `puts App.api_key` prints it: you have asked for it yourself.

## Environments

| Run | Environment |
|---|---|
| `dzyga run`, `dzyga console` | `development` |
| `dzyga test` | `test` |
| any with `DZYGA_ENV=staging` | `staging` |

There are `development`, `test` and `production`. A project that needs more lists all of them in the `Spinfile`, these three must stay:

```text
dzyga "0.1"
environments :development, :test, :staging, :production
```

A name that is not in the list is an error, so a typo in `DZYGA_ENV` does not go unnoticed.

`on` in a `config` gives other values for some environments:

```ruby
config App
  page_size : Int = 20
  send_emails : Bool = false

  on :production
    send_emails = true
  end

  on :development, :test
    page_size = 5
  end
end

puts App.page_size       # => 5
puts App.send_emails     # => false
puts Dzyga.env           # => development
```

`Dzyga.env` is the current environment as a `Symbol`. A field like `send_emails` is usually better: it says what it changes.

In all environments except `development` and `test` [`Log`](../api/functions.md) writes JSON, one record per line.

## Where a value comes from

The first one that is there:

1. a variable of the system;
2. the file `.env.staging` for the environment `staging`, then `.env`;
3. `on` for this environment;
4. `default:` or the value of the field.

[`dzyga config`](../cli.md#dzyga-config) shows which one it was.

The files are next to the `Spinfile`, or next to the program if there is none:

```text
# Comments and empty lines are skipped
DATABASE_URL=postgres://localhost/shop
GREETING="Hello, # Vera"
```

Do not put `.env` files with secrets into git.

## The same settings twice

They go to a [mixin](mixins.md), and `prefix:` is added to the names of all variables:

```ruby
mixin DatabaseSettings
  url : String = env("URL", default: "postgres://localhost/shop")
  pool : Int = env("POOL", default: 5)
end

config MainDb, prefix: "MAIN_DB_"
  include DatabaseSettings
end

config ReportsDb, prefix: "REPORTS_DB_"
  include DatabaseSettings
  pool : Int = env("POOL", default: 20)
end

def connect(db : DatabaseSettings) : String
  "#{db.url}, #{db.pool} connections"
end

puts connect(MainDb)        # => postgres://localhost/shop, 5 connections
puts connect(ReportsDb)     # => postgres://localhost/shop, 20 connections
```

- `MainDb.url` comes from `MAIN_DB_URL`.
- A `config` can declare a field of the mixin again with the same type and another value.
- Such a mixin has only fields, without methods, `lazy`, `writable` and `private`. A mixin with `env(...)` or `secret` does not fit a class.

## `ENV`

Any variable can also be read directly, `ENV` cannot be changed:

```ruby
puts ENV["NO_SUCH_VARIABLE"] ?? "not set"     # => not set
```

It gives `String?`. `ENV`, `Dzyga.env` and a `config` cannot be the value of a constant: constants are calculated earlier.
