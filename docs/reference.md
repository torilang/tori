# Tori reference

The whole language on one page. Details and examples are behind the chapter links.

## A whole program

```tori
const N = 3                              // a constant
enum Op { Add, Mul }                     // an enumeration
struct Job { op: Op, a: i64, b: i64 }    // a structure

fn run(j: Job) -> i64 {                  // a function
    switch j.op {
        .Add => return j.a + j.b         // the variant's type is known from switch
        else => return j.a * j.b
    }
    return 0
}

fn main() {                              // the entry point
    var total = 0
    for i in 0..N {
        total += run(Job { op: .Mul, a: i, b: 10 })
    }
    say("total = ", total)
}
```
```text
total = 30
```

The top level of a file holds only `fn`, `struct`, `enum`, `const` and `var` (any of them may be prefixed with `pub`), each declaration starting at the beginning of a line. At the start of a file, before the declarations, there may be `use` lines ([chapter 11](11-modules.md)). No semicolons: one statement per line.

```
use geom/vec                 // the file geom/vec.tr from the root, names as vec.name
use geom/vec as v            // names as v.name
use util { clamp, LIMIT }    // these names without a prefix
use json/parse               // a package: --pkg=json=folder, the file folder/parse.tr
pub fn clamp(…)              // visible to other modules
```

Declaration order doesn't matter: functions, structs, enums, constants and global variables can be used above the place they're declared, including in signatures, fields and array sizes ([chapter 4](04-functions.md#declaration-order)).

## Keywords

| Group | Words |
| :--- | :--- |
| declarations | `fn` `struct` `enum` `const` `var` |
| modules | `use` `as` (only in a `use` line) `pub` |
| variables | `let` `var` (and the short `x := …`, same as `let`) |
| control | `if` `else` `for` `in` `switch` `return` `break` `continue` |
| values | `true` `false` `null` |
| input/output | `say` `put` `ask` |
| intrinsics | `@as` `@size` `@sys` `@win` `@os` |
| other | `->` (function result type), `=>` (a `switch` branch), `.Variant` (an enum variant when the type is clear from context) |

No keyword is longer than 8 bytes: the lexer recognizes a word with a single comparison of a 64-bit register. Keywords can't be used as names of variables, fields, functions or methods.

A program that calls `window(` gets the built-in names `window`, `window_dpi`, `frame`, `clip_set`, `clip_get`, `Window`, `KEY_*` and `MOUSE_*`: declaring your own with those names is a "name already declared" error.

## Types

| Type | Bytes | Notes |
| :--- | :--- | :--- |
| `i8` `i16` `i32` `i64` | 1 2 4 8 | signed |
| `u8` `u16` `u32` `u64` | 1 2 4 8 | unsigned |
| `usize` | 8 | `= u64`, the type of `.span` |
| `f32` `f64` | 4 8 | IEEE 754 |
| `bool` | 1 | |
| `str` | 16 | pointer + length, `.ptr` and `.span`; bytes are read-only |
| `*T` | 8 | a pointer |
| `[N]T` | N·size of T | `N` is a number or an integer `const` |
| `struct Name` | by fields, with alignment | |
| `enum Name` | 4 | variants 0, 1, 2… |

[Chapter 2](02-types.md), [chapter 5](05-data.md).

## Literals

| Kind | Examples | Type without context |
| :--- | :--- | :--- |
| integers | `42` `-7` `0xFF` `0b1010` `0o17` `1_000_000` | `i64`, fits any integer and float type |
| character | `'a'` `'\n'` | the character's code, like an integer literal |
| floats | `1.5` `2e3` `1.5e-7` | `f64`, fits `f32` and `f64` |
| strings | `"text"` `"a\tb\n"` | `str` |
| booleans | `true` `false` | `bool` |
| null pointer | `null` | fits any `*T` |

Escapes: `\n` `\t` `\r` `\0` `\e` (ESC), `\\` `\"` `\'`. Any other character after `\` stands for itself. The prefixes `0x`, `0b`, `0o` are lowercase; `_` between digits means nothing. A float needs a digit before the point (`0.5`, not `.5`).

## Declarations

```tori
const MAX: usize = 1024                  // a constant: a number, bool or string
var hits: i64 = 0                        // a global variable, always mutable
struct P { x: i64, name: str }           // comma-separated fields
enum Color { Red, Green }

fn f() {                                 // no parameters, no result
}
fn g(a: i64, var b: i64) -> i64 {        // var b — a mutable copy
    b += a
    return b
}
fn P.twice(p: P) -> i64 {                // a method: p.twice() or P.twice(p)
    return p.x * 2
}

fn main() {
    x := 5                               // immutable, type inferred
    let y: u8 = 7                        // explicit type
    var z = 0                            // mutable
    var buf: [64]u8                      // no value = zeros
    p := P { x: 1 }                      // omitted fields = zeros
    c := Color.Green
    z = g(x, y) + p.twice()
    hits += 1
}
```

## Statements

| Statement | Form |
| :--- | :--- |
| variable | `let x = 1`, `let x: u8 = 1`, `x := 1` — immutable; `var x = 0`, `var buf: [64]u8` — mutable |
| condition | `if cond { } else if cond { } else { }` |
| choice | `switch x { 1 => … 'a'..'z', '_' => … else => … }` — the first matching branch, no fallthrough |
| infinite loop | `for { }` |
| loop with a condition | `for cond { }` |
| range loop | `for i in a..b { }` — `i` from `a` to `b - 1`, type `i64`, immutable |
| loop over an array or `str` | `for x in arr { }`, `for x, i in arr { }` — `x` is a copy of the element (a byte for `str`), `i` its index; both immutable |
| leave and continue | `break`, `continue` — the innermost loop |
| return | `return`, `return expression` |
| assignment | `x = expression` (only `var` variables, their fields and elements, global `var`s and anything behind a pointer) |
| compound assignment | `x += y`, and also `-=` `*=` `/=` `%=` `&=` `\|=` `^=` `<<=` `>>=` — same as `x = x + y` |
| block | `{ … }` — its own scope |

Conditions are `bool` only. Braces are required; parentheses around the condition aren't needed. No `++` or `--`. [Chapter 3](03-control.md).

## Operator precedence

From weakest to strongest:

| Level | Operators |
| :--- | :--- |
| 1 | `cond ? a : b` |
| 2 | `\|\|` |
| 3 | `&&` |
| 4 | `==` `!=` `<` `>` `<=` `>=` |
| 5 | `+` `-` `\|` `^` |
| 6 | `*` `/` `%` `&` `<<` `>>` |
| 7 | unary `-` `!` `~` (bitwise NOT) `&` (address) `*` (dereference) |
| 8 | `f(…)` call, `a[i]` index, `a[i..j]` slice, `p.field`, `x.method(…)` |

```tori
fn main() {
    say(1 + 2 * 3, " ", 1 + 2 & 3, " ", 1 << 2 + 1, " ", 6 | 1 ^ 3, " ", -2 * -3)
}
```
```text
7 3 5 4 6
```

Like Go: `&`, `<<`, `>>` bind as tightly as `*`, and `|` and `^` as `+`. Hence the output above:

* `1 + 2 & 3` = `1 + (2 & 3)` = `1 + 2` = 3;
* `1 << 2 + 1` = `(1 << 2) + 1` = 5; in C it would be `1 << 3` = 8;
* `6 | 1 ^ 3` = `(6 | 1) ^ 3` = `7 ^ 3` = 4: operators of the same level are evaluated left to right.

When in doubt, use parentheses.

| Group | Operators | Operands |
| :--- | :--- | :--- |
| arithmetic | `+ - * / %` | numbers of one type; `%` — integers only |
| bitwise | `& \| ^ ~ << >>` | integers only; `>>` is logical for unsigned, arithmetic for signed |
| comparison | `== != < > <= >=` | numbers (any signedness and size, the answer is always mathematically correct); `str`, `enum`, `bool` and pointers — only `==`/`!=` |
| logic | `&& \|\| !` | `bool` only; `&&` and `\|\|` are lazy |
| pointers | `&x` `*p` `p + n` `p - n` `p[i]` | moves by `n` elements; `&` only on a `var` variable or through a pointer; writing through a pointer is always allowed |

## Input and output

| Form | What it does |
| :--- | :--- |
| `say(a, b, …)` | prints the values and `\n` |
| `say()` | prints just `\n` |
| `put(a, b, …)` | prints the values without `\n`; needs at least one argument |
| `ask()` | reads a line → `str` without `\n`/`\r\n`, on the heap |
| `ask("question", x, …)` | prints the question (like `put`) and reads a line |
| `ask(…, buf)` | reads into your own `var buf: [N]u8`; the buffer is the last argument |
| `window("title", w, h)` | opens a window (up to 16), returns a `*Window`: pixels `px` (`0xRRGGBB`), `open`, mouse `mx` `my` `mb` `wheel`, keys `down[k]` `hit[k]`, typed text `text[0..ntext]` (UTF-8), `resize = true` makes it resizable |
| `window_dpi()` | screen scale: `96` is 100 %, `144` is 150 % |
| `frame()` | shows all windows, waits ~1/60 s, processes events; `false` once all windows are closed |
| `clip_set(s)`, `clip_get()` | the system clipboard: put text, get text (`""` if none) |

Integers, floats, `bool`, `str`, `enum` (as its number) and pointers (as an address) can be printed. End of input and an empty line both give `.span == 0`. [Chapter 6](06-io.md), windows are [there too](06-io.md#windows-window-and-frame).

## Intrinsics

| Form | What it does |
| :--- | :--- |
| `@as(Type, x)` | an explicit conversion: narrowing, sign change, integer ↔ float (the fraction is dropped), `bool`/`enum` ↔ number, pointer ↔ pointer |
| `@size(Type)` | the size of a type in bytes, at compile time. Takes a type, not a variable |
| `@sys(number, …)` | a Linux x86-64 system call, up to 6 arguments → `i64` (error = `-errno`). A `str` is passed as a pointer. Not available with `--os=win` |
| `@win("Function", …)` | a call to a Windows function (Win64), up to 16 arguments → `i64`. `"Function"` is from `kernel32.dll`, `"DLL.Function"` from another DLL. Integers, `bool`, pointers; a `str` is a pointer to its bytes. Only with `--os=win` |
| `if @os("win") { } else { }` | a branch for the target OS (`"win"` or `"linux"`); the others aren't compiled. Only in an `if` condition |

Only lossless widening is implicit: `i8 → … → i64`, `u8 → … → u64`, unsigned into a larger signed type, `f32 → f64`. [Chapter 2](02-types.md#type-conversions), [chapter 8](08-low-level.md), about `@win` and `@os` — [there too](08-low-level.md#windows-win-and-os).

## Command line

| Command | Result |
| :--- | :--- |
| `tori run f.tr [args…]` | build into memory and run; build time goes to stderr, the exit code is the program's |
| `tori bld f.tr` (`build`) | the ELF `f`; prints the size and build time |
| `tori bld f.tr --os=win` | `f.exe` (PE32+); without the flag `tori.exe` builds an `.exe` too |
| `tori bld f.tr --os=lin` | the ELF `f`; without the flag `tori` builds an ELF too |
| `tori chk f.tr` (`check`) | a check, `tori: ok` |
| `tori asm f.tr` | the listing `f.asm` |
| `… f.tr --pkg=name=folder` | a package for `use name` (`folder/lib.tr`) and `use name/x` (`folder/x.tr`); for `run`, before the program's arguments |
| `nest.toml` nearby | `[deps]` `name = "folder"` — like `--pkg`; looked up in the file's folder and one level up ([chapter 12](12-nest.md)) |
| `nest install package` | the package manager: download a package and add it to `nest.toml` |
| `tori crab` | 🦀 |
| `tori tori` | ⛩ |

The compiler's exit code: 0 — success, 1 — errors. [Chapter 7](07-tooling.md).

## Limits

| What | Limit |
| :--- | :--- |
| source file | 4 MB (all program files together) |
| program files | 256 |
| `use` lines and names in `{ }` | 1024 |
| `--pkg` packages | 63 |
| output binary | 16 MB |
| names | 8192 |
| fields and variants | 8192 |
| types (including every new `[N]T`, `*T`) | 4096 |
| string literal | 64 KB |
| global `var` variables | 1 GB in total |
| global variable accesses in the code | 1,048,576 |
| `@sys` arguments | 6 |
| `@win` arguments | 16 |
| distinct functions in `@win` | 64 |
| windows (`window`) | 16 |
| errors before giving up | 20 |

## What Tori doesn't have

All of this is left out on purpose, for simplicity and predictable code:

* a standard library (everything goes through `@sys`), a garbage collector, exceptions;
* closures, function pointers, generics, overloading, inheritance;
* `++` and `--`, string concatenation with `+`;
* runtime checks: array bounds, overflow, `null`;
* `while`, `do`, `switch` fallthrough: there's `for`, and `switch` without fallthrough.

## Compiler messages

Format: `tori: error, line N: message` (in a multi-file program, `tori: error, geom/vec.tr, line N: …`), sometimes with details after `:` (types) or ` — 'name'`. Messages about files and running come without a line number: `tori: cannot open the source file`. If there's more than one error, `tori: errors total: N` comes at the end. After 20 errors the compiler prints "too many errors, giving up" and stops.

**Lexer**

| Message | Cause |
| :--- | :--- |
| unclosed string | no closing `"` before the end of the file |
| string too long | a literal longer than 64 KB |
| character literal: expected closing quote | `'ab'` or `'a` |
| unclosed block comment: missing */ | `/*` without a matching `*/` (nested `/* */` are counted) |
| unknown intrinsic (there are @as, @size, @sys, @win, @os) | a typo after `@` |

**Modules** — the full list is in [chapter 11](11-modules.md#messages): `use: no such file`, `use goes at the start of a file, before declarations`, `use: this name is not marked pub in its module` and others.

**Declarations**

| Message | Cause |
| :--- | :--- |
| expected fn, struct, enum, const, var, pub or use at the top level | code outside a function |
| fn: pack: kind: c: v: is the old syntax; now it is fn name(), struct, enum, const, var | a file written for old versions of Tori |
| expected ( after the function name — fn name(params) | `fn main {` without `()` |
| expected a name / name already declared | a declaration without a name, or a repeated one |
| expected a parameter name / expected param: Type | a mistake in the parameter list |
| expected a field name / expected field: Type | a mistake in a `struct` |
| expected field: value | a mistake in a literal `P { x: 1 }` |
| expected a variant name | a mistake in an `enum` |
| expected const NAME = value | a mistake in a `const` |
| value does not fit the constant's type | `const K: i64 = "s"` |
| float value for an integer constant | `const K: u8 = 1.5` |
| a const value can be a number, bool or string | an expression instead of a literal |
| expected var name: Type | a global `var` without a type |
| the initial value of a global var can be a number or bool, everything else is zero-filled | `var s: str = "x"`, `var p: P = …`, an expression instead of a literal |
| value does not fit the variable's type / float value for an integer variable | `var n: i64 = true`, `var n: i64 = 1.5` |
| global variables take too much memory | more than 1 GB in total |
| expected a method name after the dot: fn Type.name | `fn Vec.` without a name, or a method named after a keyword |
| a method is declared on a type: fn Type.name | `fn Nope.f()`, where `Nope` isn't a type |
| no fn main() without arguments | no `main`, or it has parameters |
| unclosed block: expected } / unclosed block: expected } before a declaration | a missing `}`: the file ended or the next declaration began |

**Types**

| Message | Cause |
| :--- | :--- |
| unknown type | a typo in a type name |
| expected an array size | in `[N]T`, `N` is neither a number nor a non-negative integer `const` (a variable, say) |
| a struct cannot contain itself, only a pointer to itself | `struct A { a: A }` or `A → B → A` by value |
| cannot convert without @as: A → B | an assignment or argument that loses data |
| cannot mix without @as: A and B | `i32 + u32` and the like |
| expected a bool value | `if n` on a number |
| expected an integer | a float where an integer is needed (a `for` range, an index) |
| these types cannot be compared | `"a" < "b"`, `Color.Red == 0`, `struct == struct` |
| operand must be a number | arithmetic with a string: `"a" * 2`, `1 + "a"` |
| this operation is not defined for floats | `%`, `&`, `<<` and the like on `f32`/`f64` |
| operation does not apply to these types | arithmetic on `bool` or `enum`: `b * 2`, `Color.Red + 1` |

**Expressions**

| Message | Cause |
| :--- | :--- |
| expected an expression | nothing where a value is needed (`x := `, `.5`) |
| unknown name | a typo, or the variable wasn't declared because of an error above |
| a type cannot be used as a value | `x := i64` |
| expected { after the struct name | `x := Hero` without `{ … }` |
| expected Enum.Variant | an `enum` name without a variant: `x := Color` |
| .Variant: can't tell which enum is needed here (write Enum.Variant) | `x := .Red` — nothing to infer the type from |
| no such field / this type has no fields | `p.zz`, `n.x` on a number |
| str only has .span and .ptr | `s.len` |
| no such variant in the enum | `Color.Pink`, `.Pink` |
| expected a field name after the dot | `p.` at the end |
| only str, an array or a pointer can be indexed | `n[0]` on a number |
| only a pointer can be dereferenced | `*n` on a number |
| & can only be applied to a variable or a field | `&(a + b)` |
| cannot take the address of an immutable variable (declare it with var) | `&x` for `let x` or `x := …` |
| function call: expected ( / wrong number of function arguments | a mistake in a call |
| this type has no such method | `p.zz()`, `Vec.zz()` |
| the method has no parameters: nowhere to pass the value left of the dot | `p.f()` for `fn P.f() { }` |
| the method takes the address, but the variable is immutable (declare it with var) | the method expects `*Type`, and the variable on the left was declared with `let` |
| the method expects a pointer, but left of the dot is not a variable | `5.inc()` for `fn i64.inc(n: *i64)` |
| the expression has no value | the result of a function without `-> Type` used as a value |
| expected : in the ternary operator | `a ? b` |
| expected ) / expected ] / expected { | an unclosed bracket |

**Statements**

| Message | Cause |
| :--- | :--- |
| the variable is immutable (declare it with var) | assigning to a `let` variable or a parameter without `var` |
| the left side of = must be a place in memory | `f() = 1`, `1 = x` |
| str bytes cannot be changed (copy them into a var array [N]u8) | `s[0] = 'x'` |
| expected a variable name after let/var / expected = value or : Type | a mistake in `let x …` or `var x …` |
| break/continue outside a loop | `break` not in a `for` |
| expected in after for | `for x arr { }` |
| a range loop has one name: for i in a..b | `for i, j in 0..10` |
| for ... in iterates over an array, str or a range a..b | `for x in 5`, `for x in p` on a pointer |
| expected a name for the element index after the comma | `for x, in arr { }` |
| switch only works with integers and enums / expected { after switch / expected => in a switch branch / unclosed switch | a mistake in a `switch` |
| program too large | code larger than 16 MB |

**Input/output and intrinsics**

| Message | Cause |
| :--- | :--- |
| expected say(...) or put(...) | `say "x"` without parentheses |
| say can only print numbers, bool and str / put can only print numbers, bool and str | a struct or an array in `say` or `put` |
| put() without arguments prints nothing | `put()` |
| expected ask(), ask("question") or ask(buffer) | `ask` without parentheses |
| ask can only print numbers, bool and str in the question | a struct in the question |
| ask(buffer) expects an array [N]u8 | the buffer isn't a `[N]u8` |
| the buffer for ask(buffer) must be mutable (var) | the buffer was declared with `let` |
| the buffer in ask must come last, after the question | `ask(buf, "?")` |
| expected @as(Type, expression) / expected @size(Type) / expected @sys(id, ...) | a mistake in an intrinsic |
| @sys takes at most 6 arguments | more than 6 arguments after the number |
| @sys is for Linux system calls, there are none with --os=win | `@sys` in a Windows build; split with `if @os` |
| @win calls Windows functions, it is only available with --os=win | `@win` in a Linux build |
| @win: the first argument must be a Windows function name — a string literal | `@win(f, …)` with a variable instead of a literal |
| @win: a function name may only contain Latin letters, digits and _ (and a dot after the DLL name) | stray characters in the name |
| @win: the name is written as "Function" or "DLL.Function" | two dots in the name |
| @win only passes integers, bool and pointers (aggregates via &) | a float or a struct among the arguments |
| @win takes at most 16 arguments | more than 16 arguments |
| @win: too many distinct functions | more than 64 distinct functions |
| @os: expected "win" or "linux" | another string in `@os(...)` |
| @os is only allowed in a condition: if @os("win") { ... } else { ... } | `@os` in an expression |
| after if @os(...) expected else if @os(...) or else { } | an `else if` with an ordinary condition in an `@os` chain |

**Driver**

| Message | Cause |
| :--- | :--- |
| cannot open the source file | no such file or no permission |
| cannot write the output file | no permission, or the file is running right now (`ETXTBSY`, see [chapter 10](10-compiler.md#how-to-rebuild-tori)) |
| unknown OS: there are --os=lin and --os=win | a typo in `--os` |
| failed to start the program | `tori run` couldn't execute the built code |
| too many names / fields / types / parameters / string constants / global variable accesses | you hit the [limits](#limits) |
