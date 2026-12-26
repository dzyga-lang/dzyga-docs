# Tests

[Documentation](../../README.md) · previous: [Errors](errors.md) · next: [A project with several files](project.md)

Tests can be in any `.dzg` file and are run with [`dzyga test`](../cli.md#dzyga-test). `dzyga run` checks them but does not run them.

```ruby
class Account
  balance : Int = 0

  def deposit(sum : Int)
    balance += sum
  end
end

test "a new account is empty" do
  assert Account.new.balance == 0
end

describe Account do
  let acc = Account.new(balance: 100)

  it "accepts a deposit" do
    acc.deposit(50)
    assert acc.balance == 150
  end

  context "empty" do
    let acc = Account.new

    before do
      acc.deposit(1)
    end

    it "counts from zero" do
      assert acc.balance == 1
    end
  end
end
```

```text
✓ a new account is empty
Account
  ✓ accepts a deposit
  empty
    ✓ counts from zero

Tests: 3, all passed
```

| Code | What it does |
|---|---|
| `test "..." do` | one test |
| `describe`, `context` | a group, groups can be nested |
| `it "..." do` | a test in a group |
| `let acc = ...` | a value for the tests of the group. A nested group can replace it |
| `before do`, `after do` | code before and after every test of the group |

Every test starts from scratch and does not see changes made by others. Commands of the file outside tests are not executed. A test that does not finish in 10 seconds fails, [`timeout:`](#tags-time-and-serial) changes the limit.

## `assert`

If the check fails, the report shows both sides:

```text
examples/tests.dzg:61:14: assert failed
  left:  50
  right: 40
      assert acc.balance == 40
             ^^^^^^^^^^^^^^^^^
```

`assert` also works in an ordinary program, there it stops the program, and `rescue` does not catch it.

## `assert_raises`

Checks that the block raised an error, and returns it:

```ruby
error NotFound
  id : Int
end

def find(id : Int) : String raises NotFound
  raise NotFound.new(id: id)
end

e = assert_raises(NotFound) { find(8) }
e.id  # => 8
```

## Tags, time and `serial`

They are written after the name of a test or a group:

```ruby
describe "orders", tags: [:db], timeout: 60 do
  it "saves an order" do
    assert true
  end

  it "counts a big report", tags: [:slow], serial: true do
    assert true
  end
end
```

```text
orders
  ✓ saves an order
  ✓ counts a big report

Tests: 2, all passed
```

| Argument | What it does |
|---|---|
| `tags: [:db]` | tags for [`dzyga test --tag db`](../cli.md#dzyga-test). A test also has all the tags of its groups |
| `timeout: 0.5` | how many seconds the test has. The value closest to the test wins |
| `serial: true` | no other test runs at the same time. Such tests run after the others |

The values are literals: `timeout: LIMIT` is an error.

## `around`

Code around each test of the group. `example.run` runs `before`, the test and `after`:

```ruby
describe "orders" do
  around do |example|
    puts "begin"
    example.run
    puts "rollback"
  end

  before do
    puts "before"
  end

  it "saves an order" do
    puts "test"
  end
end
```

```text
orders
  ✓ saves an order
    | begin
    | before
    | test
    | rollback

Tests: 1, all passed
```

The code after `example.run` works even if the test has failed. `example.run` must be called exactly once, also in a block: `rollback { example.run }`. An outer `around` runs outside an inner one.

`before`, `after` and `around` can be only for tests with a tag: `before tag: :db do`, `around tag: :db do |example|`.

## `test_setup`

Common settings for all tests of the program. There is only one, usually in `tests/setup.dzg`:

```ruby
test_setup do
  timeout 5

  before_worker do |number|
    puts "database shop_test_#{number}"
  end

  around tag: :db do |example|
    puts "begin"
    example.run
    puts "rollback"
  end
end

test "saves", tags: [:db] do
  assert true
end
```

`before`, `after` and `around` work as if all the tests were in one group. The time limit is `timeout 5`, without it a test has 10 seconds.

Tests run in several processes. `before_worker` runs once in each of them before the first test, `number` starts from 1. It prints to the error stream and has 60 seconds. If it fails, no tests are run.

## `stub`

Replaces a function of a module or a `def self.` of a class until the end of the test:

```ruby
error NoNetwork < CodeError
  url : String
  message : String = "no network in tests: #{url}"
end

module Http
  def get(url : String) : String
    raise NoNetwork.new(url:)
  end
end

module Weather
  def now(city : String) : String
    Http.get("weather/#{city}")
  end
end

test "shows the weather" do
  sent = stub Http.get(url : String) : String
    "+5"
  end

  assert Weather.now("Kyiv") == "+5"
  assert sent.calls.size == 1
  assert sent.calls[0].url == "weather/Kyiv"
end
```

Any call gets the new code: from another file, without the name of the module. The real function and its decorators do not run. `after` still sees the replacement, the next test does not. A second `stub` of the same function replaces the first one.

- Parameters, types and the result are the same as in the real function, otherwise it is an error before the run. Default values are not written, the real ones work. After `raises` there can only be errors of the real function
- The body sees variables of the test and `let`, and `return` leaves the body
- `calls` of the result is an array with one object for each call. Its fields are the parameters, `*list` is an array, `&block` is not there
- `stub` is written in a test, `before` and `around`, also in their blocks, but not in a lambda
- Methods of objects, functions with `forall`, methods of types with parameters and functions of the language itself (`Log.info`) cannot be replaced

## Mixins and macros in groups

`include` in a group gives its tests, `let`, `before`, `after` and `around` the methods and `let` of a [mixin](mixins.md). Groups inside see them too:

```ruby
class Account
  balance : Int = 0

  def deposit(sum : Int)
    balance += sum
  end
end

mixin AccountHelpers
  let acc = Account.new(balance: 100)

  def pay_twice(sum : Int)
    acc.deposit(sum)
    acc.deposit(sum)
  end
end

describe Account do
  include AccountHelpers

  it "is paid twice" do
    pay_twice(10)
    assert acc.balance == 120
  end

  context "empty" do
    let acc = Account.new

    it "is paid twice" do
      pay_twice(10)
      assert acc.balance == 20
    end
  end
end
```

- `let` of the group replaces `let` of the mixin, the types must be the same
- `abstract def path : String` in a mixin asks the group for `let path`
- A mixin with `let` is only for tests, a class cannot include it. A mixin with ordinary fields cannot be included in a group
- `include` in `test_setup` works for all tests, `include ApiHelpers, tag: :api` only for groups and tests with this tag. A tag of one `it` does not give the mixin to `before` of its group

A [macro](macros.md) in a group makes tests. The group sees macros of the file and of its mixins:

```ruby
mixin Pages
  macro it_opens(path)
    quote
      it "opens #{$path}" do
        assert $path.start_with?("/")
      end
    end
  end
end

describe "site" do
  include Pages

  it_opens "/orders"
  it_opens "/cart"
end
```

```text
site
  ✓ opens /orders
  ✓ opens /cart

Tests: 2, all passed
```

## `shared_examples`

The same tests for different values. `it_behaves_like` puts them into a group, its block gives `let`:

```ruby
shared_examples "empty list" do
  it "has no items" do
    assert items.empty?
  end
end

describe "cart" do
  it_behaves_like "empty list" do
    let items : Array(Int) = []
  end
end
```

```text
cart
  behaves like empty list
    ✓ has no items

Tests: 1, all passed
```

The tests also see `let` and mixins of the group around `it_behaves_like`. `shared_examples` is written directly in a file and works in all files of the project. If such a test fails, the report shows its line and the line of `it_behaves_like`.

## `matcher` and `should`

Your own check in one line. `match` gets the value and gives `Bool`:

```ruby
class Account
  balance : Int = 0
end

matcher have_balance(amount : Int)
  match do |account|
    account.balance == amount
  end
end

describe Account do
  let subject = Account.new(balance: 50)

  should have_balance(50)
end
```

```text
Account
  ✓ should have_balance(50)

Tests: 1, all passed
```

`should` is a test that checks `let subject` of the group. If it fails, the report shows the value of `subject`. There can be `assert` in `match` as well, to say what exactly is wrong.

## Factories

`factory` gives values to the fields of a class or a struct once, and `build` makes ready objects from it. A test names only what matters there:

```ruby
class User
  name : String
  email : String
  role : Symbol = :guest
end

factory User do
  name = "Anya"
  email = sequence { |n| "user#{n}@test.com" }

  trait :admin do
    role = :admin
  end
end

test "makes users" do
  assert build(User).name == "Anya"

  admin = build(User, :admin, name: "Oleg")
  assert admin.role == :admin
  assert admin.name == "Oleg"

  users = build_list(User, 3)
  assert users.size == 3
  assert users[0].email != users[1].email
end
```

- `build` calls `User.new`, so setters work as always. Values come from the factory, then from each `trait` from left to right, then from the arguments. A replaced value is not computed
- A required field without a value in the factory is an error before the run. The same goes for an unknown field and a wrong type
- A value is computed for each object. It sees functions, constants and other factories, `user = build(User)`, but not other fields
- `sequence` gives the next number each time. Numbers go on from test to test, so do not count on an exact one
- `build` works only in tests: in `it`, `let`, `before`, `matcher`, `shared_examples`, a mixin with `let` and in a factory
- A subclass needs its own factory. A class with types in parentheses, `Stack(T)`, cannot have one yet

`factory` is written directly in a file, usually in `tests/factories.dzg`, and works in all files of the project.

## Examples in comments

A comment right above a method can show how to call it. `dzyga test` runs this code, so it never gets old:

```ruby
error NotEnoughMoney
  need : Int
end

class Account
  balance : Int = 0

  # Takes money from the account.
  #
  #   acc = Account.new(balance: 100)
  #   acc.withdraw(80)   # => 20
  #   acc.withdraw(500)  # => raises NotEnoughMoney
  def withdraw(sum : Int) : Int raises NotEnoughMoney
    raise NotEnoughMoney.new(need: sum - balance) if sum > balance
    balance -= sum
  end
end
```

The report has a test for each example:

```
✓ doc Account.withdraw

Tests: 1, all passed
```

- Code is a line with two more spaces after `# `. An empty `#` line stands before it. After a line of text another example starts, with its own variables
- `# => 20` compares the value of the command with this text. The value looks the same as in `dbg`: a string is in quotes, `20.0` is not `20`
- `# => raises NotEnoughMoney` waits for this error, and then the example goes on
- Nothing may stand between the comment and the declaration except `@name` lines. An empty line there makes it an ordinary comment
- An example sees what a test in the same file sees: write `Http.join`, not `join`. `test_setup` works for it too
- A mistake in an example fails only this example. `dzyga run`, `build` and `check` do not look at it
- Code between ` ``` ` lines is not run. Examples of `private` methods are not run either

Comments work for functions, methods, classes, structs, mixins, enums, errors, modules, constants, macros and decorators.
