# 1. First steps

## Installing

The compiler is a single file, `tori` (an ELF for Linux x86-64), or `tori.exe` for Windows. It has no dependencies: no libc, no linker, no assembler. Download it from the [releases page](https://github.com/torilang/tori/releases) and, to call it from any folder, put it on your `PATH`:

```bash
chmod +x tori
cp tori ~/.local/bin/
```

You can also build it from source with any previous `tori` binary, see [chapter 10](10-compiler.md#bootstrapping).

## The first program

Create a file `hello.tr`:

```tori
fn main() {
    say("Hello, Tori!")
}
```
```text
Hello, Tori!
```

Run it:

```bash
tori run hello.tr
```

What's here:

* `fn main()` is the function the program starts with. Every Tori program has one.
* `say(...)` prints values to standard output and ends the line by itself.
* No semicolons: one statement per line.

## `run` and `bld`

`tori run` builds the program in memory and runs it right away; nothing is written to disk. This is the development mode. Before the program's output it reports how long the build took:

```text
tori: built in 0.36 ms
Hello, Tori!
```

That line goes to stderr, so `tori run hello.tr > out.txt` captures only the program's output. The other examples in these docs leave it out.

`tori bld` builds a real executable next to the source:

```bash
tori bld hello.tr              # tori: built -> hello (1133 bytes) in 0.33 ms
./hello
tori bld hello.tr --os=win     # -> hello.exe for Windows
```

There is also `tori chk` (just check for errors) and `tori asm` (an assembly listing), more in [chapter 7](07-tooling.md).

## Comments

```tori
// a line comment

/*
A block comment: from /* to */.
/* You can nest another one inside, */ and it won't close the outer one early.
*/
fn main() {
}
```

## Variables

A variable is declared with `let`, its type is inferred from the value: `let x = 42`. The same, shorter: `x := 42`. The type can be given explicitly: `let name: Type = value`.

```tori
fn main() {
    x := 42                 // i64 — integer literals without context become i64
    pi := 3.14              // f64
    name := "Tori"          // str
    let port: u16 = 8080    // explicit type
    say(x, " ", pi, " ", name, " ", port)
}
```
```text
42 3.14 Tori 8080
```

**Variables are immutable by default.** To change a variable, declare it with `var`:

```tori
fn main() {
    var count = 0
    count = count + 1
    count = count + 1
    say("count = ", count)
}
```
```text
count = 2
```

If it is declared with `let` or `:=`, the compiler won't let you change it:

```tori
fn main() {
    count := 0
    count = 1
}
```
```text
tori: error, line 3: the variable is immutable (declare it with var)
```

Instead of `x = x + 1` you can write `x += 1`. `-=`, `*=`, `/=`, `%=`, `&=`, `|=`, `^=`, `<<=` and `>>=` work the same way:

```tori
fn main() {
    var n = 10
    n += 5
    n *= 2
    n -= 1
    say(n)
}
```
```text
29
```

`x += y` means exactly `x = x + y`, with the same type rules. Tori has no `++` or `--`.

A variable declared without a value is zero: `var n: i64` is `0`, `var buf: [16]u8` is 16 zero bytes.

## Output: `say` and `put`

`say(...)` prints comma-separated numbers, `bool` values and strings, then ends the line. It doesn't put spaces between the values:

```tori
fn main() {
    a := 7
    say("a = ", a, ", a > 5: ", a > 5, ", half: ", @as(f64, a) / 2.0)
    say("second line")
}
```
```text
a = 7, a > 5: true, half: 3.5
second line
```

`put(...)` is the same but **without** the newline. Use it when a line is built in parts, for example in a loop. `say()` with no arguments just ends the line:

```tori
fn main() {
    for i in 0..5 { put(i, " ") }
    say()
    put("part 1, ")
    say("part 2")
}
```
```text
0 1 2 3 4 
part 1, part 2
```

## Input: `ask`

`ask()` reads a line from standard input and returns it as a `str`, without the newline character. You can put a question right in the parentheses. It is printed like `put`, without a newline, so the answer is typed on the same line.

```tori
fn main() {
    name := ask("Name: ")
    city := ask("City, ", name, "? ")
    say(name, " from ", city)
}
```
<!-- input: Anna\nOslo -->
```text
Name: Anna
City, Anna? Oslo
Anna from Oslo
```

`ask` always returns a string. There is no built-in function for parsing a number, but it's easy to write, see the [recipes](09-recipes.md#string--number). All the details about input are in [chapter 6](06-io.md).

## A small complete program

A multiplication table: a loop, a mutable variable, a condition.

```tori
fn main() {
    for i in 1..6 {
        var line = 0
        for j in 1..6 {
            v := i * j
            if v < 10 { put(" ") }
            put(v, " ")
            line = line + v
        }
        say("| sum ", line)
    }
}
```
```text
 1  2  3  4  5 | sum 15
 2  4  6  8 10 | sum 30
 3  6  9 12 15 | sum 45
 4  8 12 16 20 | sum 60
 5 10 15 20 25 | sum 75
```

Next: [Types and values →](02-types.md)
