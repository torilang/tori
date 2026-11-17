# 5. Data: struct, enum, arrays, strings, pointers

## `struct` — structures

`struct Name { field: Type ... }` declares a structure. Fields are separated by newlines or commas. A value is created with the literal `Name { field: value }`, and every omitted field becomes zero:

```tori
struct Pos { x: i32, y: i32 }
struct Hero {
    name: str
    hp:   i64
    lvl:  u8
    pos:  Pos
}

fn main() {
    var h = Hero { name: "Tori", hp: 100 }     // lvl = 0, pos = {0, 0}
    h.lvl = 3
    h.pos.x = 10
    h.hp = h.hp - 25
    say(h.name, ": hp=", h.hp, " lvl=", h.lvl, " pos=", h.pos.x, ",", h.pos.y)
    say("size of Hero: ", @size(Hero), " bytes")
}
```
```text
Tori: hp=75 lvl=3 pos=10,0
size of Hero: 40 bytes
```

* Fields can be of any type: numbers, strings, arrays, pointers, other structs.
* **Declaration order doesn't matter.** `Hero` could just as well come before `Pos`: the compiler collects all of a file's declarations first ([chapter 4](04-functions.md#declaration-order)).
* Fields can only be changed on a variable declared with `var` (or through a pointer).
* A `struct` is assigned and copied whole: `b := a` makes a copy, `a = Hero { ... }` overwrites all fields.
* Fields are laid out in memory with alignment, as in C, so `@size` can be larger than the sum of the field sizes.
* A `struct` can't be compared with `==`; compare the fields. You also can't print a whole `struct` with `say`.

A `struct` can refer to itself through a pointer. That's how linked lists are built:

```tori
struct Node { val: i64, next: *Node }

fn main() {
    var c = Node { val: 3 }
    var b = Node { val: 2, next: &c }
    var a = Node { val: 1, next: &b }       // var — so &a can be taken
    var p = &a
    for p != null {
        put(p.val, " ")
        p = p.next
    }
    say()
}
```
```text
1 2 3 
```

Two structs can also refer to each other through pointers, in any order:

```tori
struct Dept { name: str, boss: *Emp }     // Emp is declared below
struct Emp { name: str, dept: *Dept }

fn main() {
    var d = Dept { name: "warehouse" }
    var e = Emp { name: "Anna", dept: &d }
    d.boss = &e
    say(d.boss.name, " runs the ", e.dept.name)
}
```
```text
Anna runs the warehouse
```

But a `struct` can't contain itself **by value**, neither directly nor through another struct: its size would be infinite.

```tori
struct Box { inner: Box }
```
```text
tori: error, line 1: a struct cannot contain itself, only a pointer to itself — 'Box'
```

## `enum` — enumerations

`enum Name { Variant, ... }` is a set of named variants. A variant is referred to as `Name.Variant`. If the place already makes clear which `enum` is meant (a comparison, an assignment, an argument, `return`, a `switch` branch), the type name can be omitted: `.Variant`.

```tori
enum Light { Red, Yellow, Green }

fn next(l: Light) -> Light {
    switch l {
        .Red => return .Green           // the type is known from switch and from -> Light
        .Green => return .Yellow
        else => return .Red
    }
    return .Red
}

fn name(l: Light) -> str {
    switch l {
        .Red => return "red"
        .Yellow => return "yellow"
        else => return "green"
    }
    return ""
}

fn main() {
    var l = Light.Red
    for i in 0..4 {
        say(name(l), " (", l, ")")
        l = next(l)
    }
    say("Green is number ", @as(i64, Light.Green), ", and back: ", @as(Light, 2) == Light.Green)
}
```
```text
red (0)
green (2)
yellow (1)
red (0)
Green is number 2, and back: true
```

* Variants are numbered from zero in order. An `enum` is 4 bytes.
* `say` prints a variant as its number.
* An `enum` can only be compared with the same `enum`. `Light.Red == 0` is an error; the number is obtained with `@as(i64, …)`, and back with `@as(Light, …)`.
* There's no arithmetic on `enum` values.
* `.Variant` without context is an error: in `x := .Red` the compiler can't tell which `enum` is meant.

## Arrays `[N]T`

An array's size is fixed and known at compile time; the array lives on the stack. Indices start at zero, and all elements start out as zero:

```tori
fn main() {
    var a: [5]i64
    for i in 0..5 { a[i] = i * i }

    var sum = 0
    for i in 0..5 { sum = sum + a[i] }
    say("a[4]=", a[4], " sum=", sum)

    var b = a                 // a copy of the whole array
    b[0] = 99
    say("a[0]=", a[0], " b[0]=", b[0])

    var grid: [3][3]u8        // an array of arrays
    grid[1][2] = 7
    say("grid[1][2]=", grid[1][2], " size=", @size([3][3]u8))
}
```
```text
a[4]=16 sum=30
a[0]=0 b[0]=99
grid[1][2]=7 size=9
```

* `[N]T` with the same `N` and `T` is the same type; such arrays can be assigned to each other.
* **The size `N` is a number or an integer `const`** (example below). A variable won't do: the size is needed at compile time.
* The language doesn't store an array's length: pass it alongside the array. `@size(arr) / @size(T)` won't work, because `@size` takes a type, not a variable.
* **Bounds are not checked.** `a[10]` on a `[5]i64` silently reads or corrupts neighboring memory. That's the price of having no hidden checks.

A constant as the size is handy when the same length is needed in a loop:

```tori
const LEN = 5

fn main() {
    var sq: [LEN]i64
    for i in 0..LEN { sq[i] = i * i }
    say(sq[LEN - 1], ", size ", @size([LEN]i64), " bytes")
}
```
```text
16, size 40 bytes
```

An array of structs works the way you'd expect:

```tori
struct Item { name: str, price: i64 }

fn main() {
    var cart: [3]Item
    cart[0] = Item { name: "tea", price: 120 }
    cart[1] = Item { name: "cheese", price: 450 }
    cart[2].name = "bread"
    cart[2].price = 60
    var total = 0
    for i in 0..3 { total = total + cart[i].price }
    say("total: ", total)
}
```
```text
total: 630
```

## Strings `str`

A `str` is a "pointer to bytes + length" pair (a *fat pointer*). There's no zero byte at the end; the length is stored explicitly:

```tori
fn main() {
    s := "Hello, Tori"
    say("length: ", s.span)           // O(1), in bytes
    say("first byte: ", s[0])         // s[i] is a u8
    say("slice: ", s[7..11])          // [from..to), no copying
    say("equal: ", s[0..5] == "Hello")
}
```
```text
length: 11
first byte: 72
slice: Tori
equal: true
```

* `s[i]` is the byte (`u8`) at position `i`. `s[a..b]` is the substring from byte `a` to byte `b`, excluding `b`. A slice copies nothing and points into the same memory.
* `s.span` is the length in bytes, `s.ptr` a `*u8` pointer to the first byte.
* Strings are compared with `==` and `!=`. They can't be concatenated with `+`: build what you need in your own `[N]u8` buffer (example: [reversing a string](09-recipes.md#reversing-a-string)) or just print in parts.
* A slice of a byte array is also a `str`: `buf[0..n]` for `var buf: [64]u8`.
* **The bytes of a `str` are read-only.** Literals live right in the program's code, and writing to them would crash it, so the compiler rejects `s[i] = …` even for `var s`. `var` on a `str` means only one thing: the variable can be assigned another string. To change bytes, copy them into your own `var buf: [N]u8` and change them there:

  ```tori
  fn main() {
      s := "cat"
      var buf: [16]u8
      for i in 0..s.span { buf[i] = s[i] }
      buf[0] = 'b'                        // change the first byte
      say(buf[0..s.span])
  }
  ```
  ```text
  bat
  ```
* UTF-8: `.span` and indices count bytes. A Cyrillic letter takes 2 bytes, so `"привет".span` is 12.

## Pointers `*T`

```tori
fn main() {
    var nums: [4]i64
    var p = &nums[0]            // address of the first element
    *p = 10                     // write through the pointer
    *(p + 1) = 20               // p + n moves by n elements, not bytes
    p[2] = 30                   // indexing a pointer: same as *(p + 2)
    say(nums[0], " ", nums[1], " ", nums[2], " ", nums[3])

    let q: *i64 = null
    say("q is empty: ", q == null)
    bytes := @as(*u8, p)        // a pointer to the same bytes, but as *u8
    say("low byte of nums[0]: ", bytes[0])
}
```
```text
10 20 30 0
q is empty: true
low byte of nums[0]: 10
```

* `&x` is the address of a variable, a field or an array element. It can only be taken from a `var` variable, and through a pointer (`&p.x`) always. `*p` is the value at the address.
* `p + n` and `p - n` move by `n × @size(T)` bytes, and `p[i]` steps the same way. So for a pointer to an array `p: *[8]i64`, `p[1]` means *the next array*, not the second element. If you need an element, write `(*p)[1]` or pass a pointer to the first element `&arr[0]` (see [sorting](09-recipes.md#sorting-an-array)).
* Writing through a pointer is always allowed (details in [chapter 4](04-functions.md#changing-someone-elses-data--through-a-pointer)).
* A pointer to a `struct` gives direct access to its fields: `p.x`.
* `null` fits any pointer. Dereferencing `null` crashes the program (`SIGSEGV`).
* Pointers are compared with pointers of the same type and with `null`. Between different pointer types, convert with `@as`.

## Constants `const`

`const NAME = value` is a compile-time constant. The type is inferred from the value (an integer is `i64`, a float `f64`, a string `str`); another type is written explicitly: `const MASK: u32 = 0xFF`. Its value is substituted into the code; it takes no memory. Constants are declared only at the top level, next to functions:

```tori
const W = 4
const TITLE = "Tori"
const RATE = 1.5
const DEBUG = false
const MASK: u32 = 0xFF

fn main() {
    say(TITLE, " ", W * 2, " ", RATE * 2.0, " ", DEBUG, " ", MASK)
}
```
```text
Tori 8 3.0 false 255
```

A constant's value is a literal of the right kind: a number for numeric types, `true`/`false` for `bool`, a string for `str`. A mismatch is a compile error:

```tori
const K: i64 = "s"
const R: u8 = 1.5
```
```text
tori: error, line 1: value does not fit the constant's type
tori: error, line 2: float value for an integer constant
tori: errors total: 2
```

## Global variables `var`

`var name: Type` at the top level is a variable that lives for the whole program and is visible from every function. It's declared at the top level, next to functions and constants:

```tori
var score: i64                  // no value — zeros
var speed: f64 = 1.5            // initial value: a number or true / false
var board: [9]u8                // arrays and structs are fine too
var title: str

fn hit(points: i64) {
    score += points
    speed *= 2.0
}

fn main() {
    title = "game"
    hit(10)
    hit(5)
    board[4] = 'X'
    say(title, ": ", score, " ", speed, " ", board[4])
}
```
```text
game: 15 6.0 88
```

* A global variable is mutable; it's a `var`. A shared value that never changes is a `const`.
* Without an initial value it's zero-filled. The initial value can only be a number or `true`/`false`. Arrays, structs and `str` don't get one: fill them in code, like `title` above.
* It takes no space in the program file. `var big: [1_000_000]i64` won't grow the binary by a single byte: the memory is allocated at startup.
* A local variable with the same name shadows the global one until the end of its block.
* Like other declarations, a global `var` can come after the functions that use it.
* Taking its address `&score` is allowed.

Global variables are handy for state the whole program needs: a game board, a score, settings. If only a few functions need the state, passing it by pointer is clearer.

Next: [Input and output →](06-io.md)
