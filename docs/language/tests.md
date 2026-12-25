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

`assert` also works in an ordinary program, there it is a `panic`.

## `assert_raises`

Checks that the block raised an error, and returns it:

```ruby
error NotFound
  id : Int
end

def find(id : Int) : String raises NotFound
  raise NotFound.new(id: id)
end

e = assert_raises(NotFound) { try find(8) }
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
module Http
  def get(url : String) : String
    panic "no network in tests: #{url}"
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

Any call gets the new code: from another file, without the name of the module, through `!`. The real function and its decorators do not run. `after` still sees the replacement, the next test does not. A second `stub` of the same function replaces the first one.

- Parameters, types and the result are the same as in the real function, otherwise it is an error before the run. Default values are not written, the real ones work. After `raises` there can only be errors of the real function
- The body sees variables of the test and `let`, and `return` leaves the body
- `calls` of the result is an array with one object for each call. Its fields are the parameters, `*list` is an array, `&block` is not there
- `stub` is written in a test, `before` and `around`, also in their blocks, but not in a lambda
- Methods of objects, functions with `forall`, methods of types with parameters and functions of the language itself (`Log.info`) cannot be replaced
