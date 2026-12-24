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

Every test starts from scratch and does not see changes made by others. Commands of the file outside tests are not executed. A test that does not finish in 10 seconds fails.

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

There are no stubs (`stub`), tags or custom time limits for a test yet.
