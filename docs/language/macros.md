# Macros

A macro gets code and gives new code before the program starts. It is for what a function cannot do: methods from a list, your own constructions with a block.

```ruby
macro twice(&body)
  quote
    $body
    $body
  end
end

twice do
  puts "hi"
end
```

```text
hi
hi
```

`quote ... end` is the code to put in place of the call, `$body` inserts a piece into it. The program is checked after that, as if the code was written by hand.

A macro is declared directly in a file and is visible in the whole project, above the declaration too. It can also be in [a mixin](#macros-in-a-mixin) and in [a module](#macros-in-a-module). A name after a value and a dot is never a macro.

## Code before `quote`

The body of a macro is ordinary code, it runs while the program is being read. `name.value` is the value of an argument that is a number, a string, a symbol, `true`, `false`, `nil` or an array of them:

```ruby
macro status_methods(names)
  names.value.map do |name|
    quote
      def $("#{name}?") : Bool
        status == $name
      end
    end
  end
end

class Order
  status : Symbol = :draft
  status_methods [:draft, :paid]
end

puts Order.new.draft?   # => true
```

A macro gives `quote`, an array of them, or `nil`: then there is nothing in place of the call.

`puts`, `gets`, `exit` and `ARGS` are not allowed there, because the program has not started yet. `dbg` works. Functions, classes and constants of the program are not visible.

`compile_error` stops everything with your own text at the place of the call:

```ruby
macro percent(value)
  compile_error "a percent is from 0 to 100" if value.value > 100
  quote
    $value / 100.0
  end
end

puts percent(50)    # => 0.5
puts percent(500)   # error: a percent is from 0 to 100
```

## What `$` inserts

| In `quote` | What gets there |
|---|---|
| `$x`, an argument or another `quote` | the code as a whole: `$x * 2` with `1 + 2` is 6 |
| `$x`, a ready value | a number, a string, a symbol, `true`, `false`, `nil` or an array of them |
| `$(expression)` | a name from a string or a symbol: `def $("#{field}=")` |
| `$list`, an array of pieces | on a separate line all of them, in an expression an array of them |
| `"to #{$path}"` | a literal becomes a part of the text |

An argument is not computed before the call. If it is inserted twice, it runs twice, so put it in a variable:

```ruby
macro square(x)
  quote
    y = $x
    y * y
  end
end

y = 10
puts square(y + 1)   # => 121
puts y               # => 10
```

Variables of a `quote` are its own: they do not touch the ones around the call and are not visible after it. Fields and methods of a class are looked for where the code was put, other names [first where the macro is written](#names-in-quote). `count += 1` changes the field, but `count = 0` creates a variable, for a field write `self.count = 0`.

## Where to call

As a line, in an expression, directly in a class, a struct, a mixin or a module. There a call without arguments needs parentheses: `timestamps()`. Arguments can be named: `audited name: :theme`. A type can be an argument too:

```ruby
macro list_of(name, type)
  quote
    $(name.value) : $type = []
  end
end

class Post
  list_of :tags, Array(String)
end

puts Post.new   # => Post(tags: [])
```

If the macro has `&body`, the call needs a block with `do ... end`.

## A macro for a string

A name right next to a string calls a macro. `parts` are the texts around `#{}` and `values` are the pieces of code inside, there is always one part more:

```ruby
class Query
  parts : Array(String)
  values : Array(Int)
end

macro sql(text)
  compile_error "empty query" if text.parts[0] == ""
  parts = text.parts
  values = text.values
  quote
    Query.new(parts: $parts, values: $values)
  end
end

id = 5
query = sql"id = #{id} AND age > #{id + 1}"
puts query.parts    # => ["id = ", " AND age > ", ""]
puts query.values   # => [5, 6]
```

It works with `"""` too. `sql` and `html` are not in the language, declare them yourself.

## Reading a file

`File.read!` gives the text of a file in the project, and in a [spin](spins.md) the text of a file in the spin. The path goes from the folder with the `Spinfile`, without one from the folder of the program:

```
macro country_methods(path)
  File.read!(path.value).lines.map do |code|
    quote
      def $("#{code}?") : Bool
        code == $code
      end
    end
  end
end

class User
  code : String
  country_methods "countries.txt"
end
```

Files outside this folder cannot be read. In the program itself there is no `File` yet.

## Macros in a mixin

A macro in a [mixin](mixins.md) is visible only in types that include it:

```ruby
mixin Auditable
  macro audited(field, type)
    field = field.value
    quote
      $(field) : $type

      def $("change_#{field}")(value : $type)
        puts "#{$field}: #{$(field)} -> #{value}"
        self.$(field) = value
      end
    end
  end
end

class Settings
  include Auditable
  audited :theme, String
end

Settings.new(theme: "light").change_theme("dark")
```

```text
theme: light -> dark
```

## Macros in a module

A macro in a module is called by its full name. It works in any file, also for a macro of a [spin](spins.md):

```ruby
module Spec
  macro describe(name, &body)
    quote
      $body
    end
  end

  macro it(name, &body)
    quote
      test "#{$name}" do
        $body
      end
    end
  end

  macro twice(x)
    quote
      $x * 2
    end
  end
end

puts Spec.twice(4)   # => 8
```

`use Spec` directly in a file makes all macros of the module visible in this file by their short names:

```ruby
module Spec
  macro twice(x)
    quote
      $x * 2
    end
  end

  def half(x : Int) : Int
    x / 2
  end
end

use Spec

puts twice(4)        # => 8
puts Spec.half(4)    # => 2
```

- `use` is only about macros and [decorators](decorators.md#decorators-in-a-module): functions, types and constants of the module keep their full names. Inside of the module its macros need no name before them.
- `use` works for one file, also above its line. Every file that needs it has its own.
- Your own name goes first: a macro, a function, a method or a variable `twice` hides the one from `use`. `Spec.twice(4)` still works.
- If two modules after `use` have a macro with one name, the short name is an error. Write the full one.
- `use` with a module that has no macros and no decorators is an error, and so is `use` in a module, a class, a function or a test.
- `describe`, `context`, `it`, `before`, `after`, `around`, `let`, `should`, `shared_examples`, `it_behaves_like`, `matcher` and `factory` can be macros only in a module. In a file with `use Spec` they are macros of `Spec`, in the other files they are still words of [tests](tests.md).
- `internal macro` is only for the spin itself, see [`internal`](spins.md#only-for-the-spin-itself-internal).

## Names in `quote`

A function, a type, a constant or a macro in `quote` is first looked for where the macro is written, and only then where it is called. So a program cannot break a spin by a name of its own:

```ruby
module Money
  def format(cents : Int) : String
    "#{cents / 100} UAH"
  end

  macro show(cents)
    quote
      puts format($cents)
    end
  end
end

def format(x : Int) : String
  "my own"
end

Money.show(500)
```

```text
5 UAH
```

- Pieces in `$` belong to the call: `$name` and code of `$body` see the names of the program.
- What `quote` declares stays in the program: `class Client` from a macro of a spin is a class of the program.
- The code still belongs to the call: if `quote` of a spin uses an `internal` function or type of the spin, the call in the program is an error. Only an [`internal macro`](spins.md#only-for-the-spin-itself-internal) can be used there.
- Methods of the class around the call are looked for after the names near the macro. `self.format(1)` always means the method.

## Errors

An error in the code from `quote` is shown at the call and names the macro, an error in a piece you gave is shown in that piece. A typo inside `quote` is found even if nobody calls the macro. [`dzyga expand file.dzg`](../cli.md#dzyga-expand) shows the code that macros have made.

A macro can use other macros in its `quote`. If they never end, it is an error after 100 steps.

The code before `quote` can take 10 000 000 steps in one call, every pass of a loop and every call is at least one. Then it is an error at the call: `loop { }` in a macro does not hang the command. The number is the same on any computer.

## Not yet

Parameters of a block given to a macro, `*` and `&` in a call, calls in `extend` and in `enum`.
