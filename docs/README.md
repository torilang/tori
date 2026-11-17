# Tori — documentation

**Tori** (`.tr`) is a compiled, statically typed language with low-level control on par with C or assembly. The syntax is minimal and compilation is nearly instant. The `tori` compiler writes ready-to-run ELF (Linux) and `.exe` (Windows) files by itself, with no linker, libc or C runtime. It is written in Tori and builds itself in about 20 ms.

```tori
fn main() {
    name := ask("What's your name? ")
    say("Hello, ", name, "!")
}
```
<!-- input: Tori -->
```text
What's your name? Tori
Hello, Tori!
```

```bash
tori run hello.tr          # build and run right away
```

## Where to start

If Tori is new to you, read in order: each chapter builds on the previous ones.

| # | Chapter | What it covers |
| :- | :--- | :--- |
| 1 | [First steps](01-first-steps.md) | installing, the first program, `run` and `bld`, variables, output and input |
| 2 | [Types and values](02-types.md) | numbers, `bool`, strings, literals, `@as` conversions, overflow |
| 3 | [Control flow](03-control.md) | `if`, `switch`, four kinds of `for`, `break`/`continue`, scopes |
| 4 | [Functions](04-functions.md) | parameters, return values, recursion, passing by value and by pointer, methods |
| 5 | [Data: struct, enum, arrays, strings, pointers](05-data.md) | your own types, working with memory, constants and global variables |
| 6 | [Input and output](06-io.md) | everything about `say`, `put` and `ask`, `window` and `frame`, keyboard and mouse |
| 7 | [Compiler and CLI](07-tooling.md) | `tori` commands, compile errors, building for Windows |
| 8 | [Low level](08-low-level.md) | `@sys`, files, command-line arguments, the ABI, what Tori doesn't check |
| 9 | [Recipes](09-recipes.md) | ready-made programs: parsing numbers, sorting, counting words… |
| 10 | [Compiler internals](10-compiler.md) | bootstrapping, how to rebuild `tori`, how it works |
| 11 | [Modules and packages](11-modules.md) | multi-file programs: `use`, `pub`, `--pkg` packages and `nest.toml` |
| 12 | [Packages: nest](12-nest.md) | the package manager: `nest install`, `--local`, updates, the package index |

The whole language on one page: the [reference](reference.md).

## Tori in a minute

```tori
const LIMIT = 5                       // compile-time constant

struct Pt { x: i64, y: i64 }          // a structure
enum Mood { Calm, Happy }             // an enumeration

var calls: i64                        // a global variable

fn Pt.dist2(a: Pt, b: Pt) -> i64 {    // a method of type Pt
    calls += 1
    dx := a.x - b.x
    dy := a.y - b.y
    return dx * dx + dy * dy
}

fn main() {
    p := Pt { x: 1, y: 2 }            // immutable variable
    var sum = 0                       // var — mutable
    for i in 0..LIMIT {               // i = 0, 1, 2, 3, 4
        sum += i
    }
    var pts: [3]Pt                    // an array, zero-filled
    pts[1] = Pt { x: 4, y: 6 }
    for q in pts {                    // iterating over an array
        put(p.dist2(q), " ")
    }
    m := sum > 5 ? Mood.Happy : Mood.Calm
    say("sum=", sum, " happy=", m == Mood.Happy, " calls=", calls)
}
```
```text
5 25 5 sum=10 happy=true calls=3
```

What sets Tori apart:

* **Everything is immutable by default.** `let x = 1` (or `x := 1`) never changes; a mutable variable is declared with `var x = 0`.
* **Strict types.** Anything that may lose data (`i64 → i32`, `u64 → i64`, integer ↔ float) is done only explicitly, with `@as`.
* **Memory is zeroed.** Local variables, arrays and omitted `struct` fields always start at zero.
* **No hidden costs.** No garbage collector, no exceptions, no runtime checks. A program is your code plus ~1 KB of runtime for `say`, `put` and `ask`.
* **No forward declarations.** Declaration order in a file doesn't matter: functions, `struct`, `enum`, constants and global variables can be used above the place they are declared.
* **Methods without classes.** `fn Type.name` is an ordinary function called with a dot: `p.dist2(q)`.

## The examples in these docs are checked

Every ` ```tori ` code block here is compiled by the real compiler. If it is followed by a ` ```text ` block, that is the program's real output. Only the line `tori: built in … ms`, which `tori run` prints before the output, is left out of the examples: the time differs on every run. To check everything at once:

```bash
python3 docs/check.py
```

If you change the language or the compiler, run the check. A failing example shows which chapter needs updating.
