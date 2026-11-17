# 3. Control flow

## `if`, `else if`, `else`

Braces are required; parentheses around the condition are not. The condition must be a `bool`.

```tori
fn main() {
    for t in 0..4 {
        temp := t * 15 - 5
        if temp < 0 {
            say(temp, ": freezing")
        } else if temp < 20 {
            say(temp, ": cool")
        } else {
            say(temp, ": warm")
        }
    }
}
```
```text
-5: freezing
10: cool
25: warm
40: warm
```

Short branches can go on one line: `if done { break }`.

## The ternary operator `? :`

```tori
fn main() {
    n := -12
    abs := n < 0 ? -n : n
    say(abs, " ", abs % 2 == 0 ? "even" : "odd")
}
```
```text
12 even
```

## `switch` — choosing by value

`switch` compares an integer with the branches in turn and runs the **first** one that matches. No `break` is needed, and there is no fallthrough to the next branch. A branch is `value => statement`, where the statement may also be a `{ }` block.

```tori
fn kind_of(ch: u8) -> str {
    switch ch {
        '0'..'9' => return "digit"          // an inclusive range: from '0' to '9'
        'a'..'z', 'A'..'Z' => return "letter"  // several values, comma-separated
        ' ', 9 => return "space"            // a space or a tab
        else => return "other"              // everything else
    }
    return ""
}

fn main() {
    s := "a7 +"
    for i in 0..s.span {
        say("'", s[i..i + 1], "' — ", kind_of(s[i]))
    }
}
```
```text
'a' — letter
'7' — digit
' ' — space
'+' — other
```

More about `switch`:

* A branch may list several values and ranges separated by commas: it fires if any of them matches.
* Branch values don't have to be constants: `switch x { limit => ... }` compares `x` with the variable `limit`.
* Branches are checked top to bottom, so put `else` last: anything after it will never fire.
* `switch` works with integers and with `enum`; for enum variants the type name can be omitted: `.Calm => ...` (example in [chapter 5](05-data.md#enum--enumerations)). It doesn't work for `str` or floats; use `if`/`else if` there.

## `for` — the only loop

`for` has four forms.

**1. An infinite loop** — leave it with `break`:

```tori
fn main() {
    var n = 1
    for {
        n = n * 2
        if n > 100 { break }
    }
    say(n)
}
```
```text
128
```

**2. A loop with a condition** (like `while`):

```tori
fn main() {
    var n = 27
    var steps = 0
    for n != 1 {
        n = n % 2 == 0 ? n / 2 : 3 * n + 1
        steps = steps + 1
    }
    say("Collatz(27): ", steps, " steps")
}
```
```text
Collatz(27): 111 steps
```

**3. A range loop** `for name in from..to`. The end of the range is excluded: `0..5` is 0, 1, 2, 3, 4.

```tori
fn main() {
    for i in 0..5 { put(i, " ") }
    say()
    lo := 3
    for i in lo..lo * 2 { put(i, " ") }       // bounds can be any expressions
    say()
}
```
```text
0 1 2 3 4 
3 4 5 
```

* The counter is an `i64` and immutable: you can't change it inside the loop.
* Both bounds are evaluated **once**, before the loop starts.
* The step is always `+1`. For a different step or reverse order, use a loop with a condition.

**4. A loop over an array or a string** `for element in what`. After a comma you can also name the element's index: `for x, i in what`.

```tori
fn main() {
    var sq: [5]i64
    for i in 0..5 { sq[i] = i * i }

    var sum = 0
    for x in sq { sum += x }                  // x — the current element
    say("sum: ", sum)

    for x, i in sq { put(i, ":", x, " ") }    // i — its index
    say()

    for ch in "Tori" { put(ch, " ") }         // a string is walked byte by byte
    say()
}
```
```text
sum: 30
0:0 1:1 2:4 3:9 4:16 
84 111 114 105 
```

* The element is a **copy**, and it's immutable. To change the array itself, go by index: `for i in 0..5 { sq[i] = 0 }`.
* The element index is an `i64` and is also immutable.
* A string is walked by bytes (`u8`), not by characters: a non-ASCII letter takes two or more bytes.
* You can iterate over an array `[N]T` and a `str`. A pointer has no length; walk it with a conditional or range loop.

### `break` and `continue`

`break` leaves the innermost loop, `continue` jumps to the next iteration. In a range loop `continue` still increments the counter; in an array loop it moves on to the next element.

```tori
fn main() {
    for i in 0..20 {
        if i % 3 != 0 { continue }
        if i > 12 { break }
        put(i, " ")
    }
    say()
}
```
```text
0 3 6 9 12 
```

There are no labels: `break` in a nested loop leaves only the inner one. To leave both at once, use a flag or move the loops into a function and leave with `return`.

## Blocks and scopes

A variable is visible from its declaration to the end of its `{ }` block. An inner block may declare a variable with the same name: it shadows the outer one until the end of the block.

```tori
fn main() {
    x := 1
    {
        x := "a string"         // a new variable, a different type
        say("inside: ", x)
    }
    say("outside: ", x)
    x := x + 10                 // a repeated := in the same block also creates a new x
    say("new: ", x)
}
```
```text
inside: a string
outside: 1
new: 11
```

A repeated `:=` doesn't change the old variable; it creates a new one with the same name. Hence a common mistake: writing `:=` instead of `=` in a loop. It compiles, but the outer variable doesn't change:

```tori
fn main() {
    var sum = 0
    for i in 0..4 { sum := sum + i }     // bug: a new sum inside the loop
    say("sum = ", sum)
}
```
```text
sum = 0
```

The right way is `sum = sum + i`.

Next: [Functions →](04-functions.md)
