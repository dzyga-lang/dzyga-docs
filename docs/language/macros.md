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

A macro is declared directly in a file and is visible in the whole project, above the declaration too. A name after a dot is never a macro.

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

Variables of a `quote` are its own: they do not touch the ones around the call and are not visible after it. Fields and methods are looked for where the code was put. `count += 1` changes the field, but `count = 0` creates a variable, for a field write `self.count = 0`.

## Where to call

As a line, in an expression, directly in a class, a struct, a mixin or a module. There a call without arguments needs parentheses: `timestamps()`. Arguments can be named: `audited name: :theme`.

If the macro has `&body`, the call needs a block with `do ... end`.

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

## Errors

An error in the code from `quote` is shown at the call and names the macro, an error in a piece you gave is shown in that piece. A typo inside `quote` is found even if nobody calls the macro.

A macro can use other macros in its `quote`. If they never end, it is an error after 100 steps.

## Not yet

`macro` in a module, parameters of a block given to a macro, `*` and `&` in a call, calls in `extend` and in `enum`.
