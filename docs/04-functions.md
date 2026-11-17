# 4. Functions

## Declaring

A function is declared with `fn`: the name, parameters in parentheses, `->` and the result type. `return` returns a value.

```tori
fn add(a: i64, b: i64) -> i64 {
    return a + b
}

fn greet(name: str) {               // no result: no ->
    say("Hello, ", name, "!")
}

fn line() {                         // no parameters: empty parentheses
    say("----------")
}

fn main() {
    line()
    greet("world")
    say(add(2, 3))
    line()
}
```
```text
----------
Hello, world!
5
----------
```

* Parentheses are always written, even empty: `fn line()`. `-> Type` is omitted if there's no result.
* `return` can go anywhere, including inside loops; it leaves the function immediately. In a function without a result write just `return`.
* If a function with a result reaches its end without `return`, it returns `0`. The compiler doesn't warn about this, so watch every branch.
* The result of a function without `-> Type` can't be used as a value: `x := line()` is the error "the expression has no value".

## Declaration order

The compiler first collects all of a file's declarations and only then generates code. So **declaration order in a file doesn't matter**. A function can be called above the place where it's declared. `struct`, `enum` and constants can be used before their declaration, including in function signatures, in fields of other structs and in array sizes. Recursion, mutual recursion included, works without forward declarations:

```tori
fn main() {
    say(is_even(10), " ", is_even(7), " ", fact(20))
}

fn is_even(n: i64) -> bool { return n == 0 ? true : is_odd(n - 1) }
fn is_odd(n: i64) -> bool { return n == 0 ? false : is_even(n - 1) }
fn fact(n: i64) -> i64 { return n <= 1 ? 1 : n * fact(n - 1) }
```
```text
true false 2432902008176640000
```

Types in a signature can also be declared below the function:

```tori
fn dist2(a: Pt, b: Pt) -> i64 {         // Pt is declared below
    dx := a.x - b.x
    dy := a.y - b.y
    return dx * dx + dy * dy
}

struct Pt { x: i64, y: i64 }

fn main() {
    say(dist2(Pt { x: 1, y: 2 }, Pt { x: 4, y: 6 }))
}
```
```text
25
```

Still, it's customary to put `struct`, `enum` and `const` at the top of the file: it reads easier.

## Parameters are immutable, but `var` makes the copy mutable

A parameter, like a variable, is immutable by default. If it's handy to change it inside the function, mark it `var`. The function changes **its own copy**; the caller's value stays the same:

```tori
fn count_down(var n: i64) {
    for n > 0 {
        put(n, " ")
        n = n - 1
    }
    say("liftoff!")
}

fn main() {
    start := 3
    count_down(start)
    say("start is still ", start)
}
```
```text
3 2 1 liftoff!
start is still 3
```

## `struct` and arrays are passed by value

Structures and arrays are copied whole both when passed to a function and when returned from it. The function works with its own copy:

```tori
struct V { x: i64, y: i64 }

fn add(a: V, b: V) -> V {
    return V { x: a.x + b.x, y: a.y + b.y }
}

fn squares(n: i64) -> [4]i64 {
    var r: [4]i64
    for i in 0..4 { r[i] = i * n }
    return r
}

fn main() {
    s := add(V { x: 1, y: 2 }, V { x: 10, y: 20 })
    q := squares(5)
    say(s.x, " ", s.y, " | ", q[0], " ", q[1], " ", q[2], " ", q[3])
}
```
```text
11 22 | 0 5 10 15
```

## Changing someone else's data — through a pointer

For a function to change the caller's variable, pass a pointer `*T`. The address is taken with `&`. A pointer to a `struct` gives direct access to its fields (`p.x`, no `(*p).x`):

```tori
struct Counter { hits: i64, last: i64 }

fn hit(c: *Counter, value: i64) {
    c.hits = c.hits + 1
    c.last = value
}

fn swap(a: *i64, b: *i64) {
    t := *a
    *a = *b
    *b = t
}

fn main() {
    var c = Counter { }
    hit(&c, 10)
    hit(&c, 42)
    say("hits=", c.hits, " last=", c.last)

    var x = 1
    var y = 2
    swap(&x, &y)
    say(x, " ", y)
}
```
```text
hits=2 last=42
2 1
```

**Writing through a pointer is always allowed:** `c.hits = ...` and `*a = ...` above need no marks on the parameters. What's immutable is the parameter `c` itself: pointing it at another address (`c = ...`) requires `var c: *Counter`.

**You can only take the address of a mutable variable.** Otherwise a pointer could change something declared immutable:

```tori
fn main() {
    x := 1
    var p = &x
    *p = 5
}
```
```text
tori: error, line 3: cannot take the address of an immutable variable (declare it with var)
tori: error, line 4: unknown name — 'p'
tori: errors total: 2
```

The second error follows from the first: because of it, `p` was never declared.

The rule covers the variable itself, its fields and the elements of its arrays: `&x`, `&h.pos` and `&arr[0]` need `var x`, `var h` and `var arr`. If the place was reached through a pointer (`&p.x`, `&p[i]`), `&` is always allowed: that memory is already reachable through a pointer anyway.

Tori has no read-only pointers: `*T` always allows writing. If a function shouldn't change the data, pass it by value — for a `struct` that's a copy.

## Methods

A function named `Type.name` is a method of that type. It's called with a dot: the value left of the dot becomes the first argument.

```tori
struct Vec { x: f64, y: f64 }

fn Vec.new(x: f64, y: f64) -> Vec {          // called without a value on the left: Vec.new(…)
    return Vec { x: x, y: y }
}

fn Vec.len2(v: Vec) -> f64 {                 // only reads: gets a copy
    return v.x * v.x + v.y * v.y
}

fn Vec.scale(v: *Vec, k: f64) {              // modifies: gets a pointer
    v.x *= k
    v.y *= k
}

fn main() {
    var a = Vec.new(3.0, 4.0)
    say(a.len2())                    // same as Vec.len2(a)
    a.scale(2.0)                     // same as Vec.scale(&a, 2.0)
    say(a.x, " ", a.y)
    say(Vec.new(1.0, 1.0).len2())    // calls can be chained
}
```
```text
25.0
6.0 8.0
2.0
```

* A method is an ordinary function. There's no `self` keyword: the first parameter can have any name, and its type decides whether the method gets a copy or a pointer.
* `Type.name(…)` calls a method with no value on the left. That's how "constructors" like `Vec.new` are written.
* If a method expects a pointer `*Type` and a variable is on the left, its address is taken automatically. The rule is the same as for `&`: the variable must be mutable (`var`). If a pointer is on the left and the method expects a value, the value behind the pointer is taken.
* Different types can have methods with the same name: `Vec.len2` and `Line.len2` are different functions. A field and a method with the same name don't clash either: `p.x` is the field, `p.x()` the method.
* The parenthesis goes right after the method name: `a.len2()`.
* A method can't be named after a keyword: `say`, `put`, `ask`, `in` and so on.

Any type that has a name can have methods: `struct`, `enum` and built-in types.

```tori
enum Color { Red, Green }

fn Color.name(c: Color) -> str {
    if c == Color.Red { return "red" }
    return "green"
}

fn i64.sq(n: i64) -> i64 { return n * n }

fn str.first(s: str) -> str { return s[0..1] }

fn main() {
    say(Color.Green.name(), " ", 7.sq(), " ", "Tori".first())
}
```
```text
green 49 T
```

This is how the compiler explains mistakes in a method call:

```tori
struct Box { n: i64 }

fn Box.inc(b: *Box) { b.n += 1 }

fn main() {
    b := Box { n: 1 }
    b.inc()
    b.grow()
}
```
```text
tori: error, line 7: the method takes the address, but the variable is immutable (declare it with var) — 'inc'
tori: error, line 8: this type has no such method: Box — 'grow'
tori: errors total: 2
```

## `fn main` and the exit code

`fn main()` takes no parameters. If you declare a result for it, it becomes the program's exit code:

```tori
fn main() -> i32 {
    say("something went wrong")
    return 3
}
```
```text
something went wrong
```

```bash
tori run fail.tr; echo $?     # 3
```

Without a result the program exits with code `0`. Command-line arguments aren't passed to `main`; they're read with a system call, see [chapter 8](08-low-level.md#command-line-arguments).

## What functions don't have

* Overloading, default parameters, variadic arguments.
* Nested functions, closures and function pointers.
* Generics: different types get different functions.
* Inheritance and interfaces: there are [methods](#methods), but they're ordinary functions with a convenient call syntax.

Shared state lives in [global `var` variables](05-data.md#global-variables-var) or is passed by pointer. The Tori compiler itself uses the second way: all its state lives in one `struct G`, and every function receives `g: *G`.

Next: [Data: struct, enum, arrays, strings, pointers →](05-data.md)
