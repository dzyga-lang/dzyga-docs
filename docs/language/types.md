# Types

Types are checked before the program starts. If something is wrong, all the errors are shown and nothing is run:

```ruby
x : Int = 1.5      # error: expected `Int`, but this is `Float`
```

The check works in `dzyga run`, `dzyga test`, `dzyga console` and `dzyga build`. [`dzyga check`](../cli.md#dzyga-check) does only the check.

## What is checked

```ruby
count = 1
count = "one"      # error: `count` is `Int`, but the new value is `String`
```

- A variable keeps the type of its first value or the one you wrote.
- Arguments, results and fields must have the type from the declaration. A function nobody calls is checked too.
- Operators and methods must exist for the type: `1 + true` and `"a".round` are errors.
- A condition must be `Bool`. There is no "truthy" value: `if 0` is an error.
- A name of a type must exist: for `Strng` the error suggests `String`.
- A function with `?` at the end of its name returns `Bool`.

```ruby
def adult?(age : Int) : Bool
  age >= 18
end
adult?(20)  # => true
```

A whole number written right in the code becomes a `Float` where a `Float` is needed. A variable does not, write `.to_f`:

```ruby
half : Float = 1
n = 3
half = n           # error: `half` is `Float`, but the new value is `Int`
```

## What is not checked yet

Values that can be `nil`, objects of classes, `Hash`, `Set`, tuples, blocks and errors. A mistake there is a `panic` while the program runs.

## Dynamic files

A file whose first line is `# dynamic` is not checked. There a wrong type is a `panic` when the program gets to it, and parameters need no types:

```ruby
# dynamic
def double(x)
  puts x * 2
end
double(2)
double("a")
```

```text
4
aa
```

- The mark works for its own file, the other files of the project are checked as usual.
- If the first line starts with `#!`, the mark goes on the second line.
- Errors in names are still found before the program starts.
