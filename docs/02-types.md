# 2. Types and values

## Built-in types

| Type | Size | What it holds |
| :--- | :--- | :--- |
| `i8`, `i16`, `i32`, `i64` | 1, 2, 4, 8 bytes | signed integers |
| `u8`, `u16`, `u32`, `u64` | 1, 2, 4, 8 bytes | unsigned integers |
| `usize` | 8 bytes | same as `u64`: sizes and lengths |
| `f32`, `f64` | 4, 8 bytes | floating-point numbers (IEEE 754) |
| `bool` | 1 byte | `true` / `false` |
| `str` | 16 bytes | a string: pointer + length |
| `*T` | 8 bytes | a pointer to `T` |
| `[N]T` | `N × size of T` | an array of `N` elements |

Your own types — `struct` (structures) and `enum` (enumerations) — are covered in [chapter 5](05-data.md).

`@size(Type)` gives the size of a type in bytes at compile time:

```tori
fn main() {
    say(@size(u8), " ", @size(i32), " ", @size(str), " ", @size(*u8), " ", @size([10]u16))
}
```
```text
1 4 16 8 20
```

## Literals

```tori
fn main() {
    say(255, " ", 0xff, " ", 0xFF)         // integers: decimal and hexadecimal
    say(0b1010, " ", 0o17, " ", 1_000_000) // binary, octal, _ between digits
    say('A', " ", '\n')                    // a character is just its code (a number)
    say(1.5, " ", 2e3, " ", 1.5e-7)        // floats
    say(true, " ", false)                  // bool
}
```
```text
255 255 255
10 15 1000000
65 10
1.5 2000.0 1.5e-7
true false
```

* The prefixes `0x` (hexadecimal), `0b` (binary) and `0o` (octal) are lowercase: `0xFF` is fine, `0XFF` is not.
* `_` between digits means nothing and only makes long numbers easier to read: `1_000_000`, `0xFF_FF`, `0b1111_0000`, `1_000.5`.
* A float literal needs a digit before the point: `0.5`, not `.5`.
* Negative numbers use unary minus: `-5`, `-0.25`.

### Strings and escapes

```tori
fn main() {
    say("tab:[\t] slash:[\\] quote:[\"] apostrophe:[\']")
}
```
```text
tab:[	] slash:[\] quote:["] apostrophe:[']
```

`\e` is ESC, which starts terminal color codes. This is how `tori crab` paints the crab orange:

```tori
fn main() {
    say("\e[1mbold\e[0m and \e[38;5;208morange\e[0m")
}
```

| Escape | Byte |
| :--- | :--- |
| `\n` | newline (10) |
| `\t` | tab (9) |
| `\r` | carriage return (13) |
| `\0` | zero byte |
| `\e` | ESC (27), the start of terminal color codes |
| `\\`, `\"`, `\'` | the character itself |

Any other character after `\` stands for itself. A string may contain any UTF-8, but `.span` counts **bytes**, not letters: `"привет"` has length 12.

## Literals adapt to the type

Until a literal lands somewhere, it has no concrete type. An integer literal fits **any** integer or float type, a float literal fits `f32` and `f64`:

```tori
fn main() {
    let a: u8 = 200
    let b: f32 = 3      // an integer literal into a float variable — allowed
    let c: i16 = -7
    say(a, " ", b, " ", c)
}
```
```text
200 3.0 -7
```

Without context (`x := 5`, `y := 1.5`) an integer literal becomes `i64` and a float literal `f64`.

The compiler doesn't check a literal's range: `x: u8 = 300` compiles, and `x` ends up as `300 mod 256 = 44`.

## Type conversions

Only **lossless** widening is implicit:

* `i8 → i16 → i32 → i64` and `u8 → u16 → u32 → u64`;
* unsigned into a larger signed type: `u8 → i16`, `u32 → i64`;
* `f32 → f64`.

```tori
fn main() {
    let small: i32 = 5
    let big: i64 = small    // i32 -> i64: allowed, no data is lost
    say(big)
}
```
```text
5
```

Everything else — narrowing, sign changes, integer ↔ float — only explicitly, with `@as(Type, value)`:

```tori
fn main() {
    let big: i64 = 300
    let a: u8 = @as(u8, big)      // truncated to the low byte: 300 -> 44
    b := @as(i64, 7.9)            // the fraction is dropped: 7
    c := @as(i64, -7.9)           // -7 (toward zero)
    d := @as(f64, 7) / 2.0        // 3.5
    e := @as(u64, -1)             // sign change: 18446744073709551615
    say(a, " ", b, " ", c, " ", d, " ", e)
}
```
```text
44 7 -7 3.5 18446744073709551615
```

Without `@as` the compiler refuses:

```tori
fn main() {
    let big: i64 = 300
    let small: i32 = big
    let x: i32 = 1
    let y: u32 = 2
    z := x + y
}
```
```text
tori: error, line 3: cannot convert without @as: i64 → i32
tori: error, line 6: cannot mix without @as: i32 and u32
tori: errors total: 2
```

`@as` costs one or two CPU instructions. `@as` also converts `bool` and `enum` to numbers and back, and pointers from one type to another.

## Arithmetic

`+ - * / %` work on numbers of the same type, or of types that convert to each other losslessly. The result is truncated to the type's size, so overflow wraps around:

```tori
fn main() {
    let a: u8 = 200
    let b: i8 = 127
    say(a + 100, " ", b + 1)            // 300 -> 44, 128 -> -128
    say(7 / 2, " ", -7 / 2, " ", -7 % 2) // integer division rounds toward zero
    say(7.0 / 2.0, " ", 1.0 / 3.0)
}
```
```text
44 -128
3 -3 -1
3.5 0.333333
```

* Division and remainder of unsigned values are unsigned.
* **Integer division by zero crashes the program** (signal `SIGFPE`, exit code 136 in the shell). Check the divisor yourself.
* Float division by zero gives `inf`, `-inf` or `nan`, as IEEE 754 says.
* `%` and bitwise operations are not defined for floats; that's a compile error.

## Comparisons

`== != < > <= >=` produce a `bool`. Integers of different signedness and size are compared **mathematically correctly**, without C-style surprises:

```tori
fn main() {
    let big: u64 = 18446744073709551615
    let neg: i64 = -1
    say(neg < big, " ", 1.5 < 2, " ", "abc" == "abc", " ", "abc" != "abd")
}
```
```text
true true true true
```

Strings can only be compared with `==` and `!=` (byte by byte). `<` on strings is an error.

## Logic

`&&`, `||`, `!` only work on `bool`. `&&` and `||` are lazy: the right side isn't evaluated if the left one already decides the answer.

Conditions (`if`, `for`, `? :`) also accept **only** `bool`. `if n` on a number is an error; write `if n != 0`:

```tori
fn main() {
    n := 5
    if n { say("yes") }
}
```
```text
tori: error, line 3: expected a bool value: i64
```

## Bitwise operations

Integers only:

| Operator | What it does |
| :--- | :--- |
| `a & b`, `a \| b`, `a ^ b` | AND, OR, exclusive OR |
| `~a` | bitwise NOT |
| `a << n`, `a >> n` | shifts. `>>` is logical for unsigned and arithmetic for signed values (keeps the sign) |

```tori
fn main() {
    var flags = 0
    flags = flags | 1 << 3          // << binds tighter than |: this is flags | (1 << 3)
    word := 0xABCD
    say(flags, " ", word & 0xFF, " ", word >> 8 & 0xFF, " ", ~5, " ", -256 >> 4)
}
```
```text
8 205 171 -6 -16
```

Precedence is like in Go: `& << >>` sit at the level of `*`, and `| ^` at the level of `+`. The full table is in the [reference](reference.md#operator-precedence).

## Floats and how they print

`say` prints floats with up to 6 digits after the point and drops trailing zeros. Very large (from 10¹²) and very small (below 10⁻⁴) numbers are printed in scientific notation:

```tori
fn main() {
    say(0.1 + 0.2, " ", 100.0, " ", 3.14159265)
    say(1e20, " ", 0.0001, " ", 0.00001)
    say(1.0 / 0.0, " ", 0.0 / 0.0)
}
```
```text
0.3 100.0 3.141593
1.0e+20 0.0001 1.0e-5
inf nan
```

Next: [Control flow →](03-control.md)
