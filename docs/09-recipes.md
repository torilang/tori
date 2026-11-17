# 9. Recipes

Small complete programs you can use as a starting point. All of them are checked by the compiler.

## String → number

`ask` returns a string, and the language has no `parse_int`. Let's write our own: an optional sign, then digits. The second value (`ok`) is returned through a pointer, because a function returns only one value.

```tori
fn parse_int(s: str, ok: *bool) -> i64 {
    *ok = false
    if s.span == 0 { return 0 }
    var i: usize = 0
    var neg = false
    if s[0] == '-' {
        neg = true
        i = 1
    }
    if i >= s.span { return 0 }
    var v = 0
    for i < s.span {
        ch := s[i]
        if ch < '0' || ch > '9' { return 0 }
        v = v * 10 + @as(i64, ch - '0')
        i = i + 1
    }
    *ok = true
    return neg ? -v : v
}

fn main() {
    var ok = false
    for {
        s := ask("number (empty to quit): ")
        if s.span == 0 { break }
        n := parse_int(s, &ok)
        if ok {
            say("  ", n, " × 2 = ", n * 2)
        } else {
            say("  \"", s, "\" is not a number")
        }
    }
}
```
<!-- input: 21\n-7\n12abc\n\n -->
```text
number (empty to quit): 21
  21 × 2 = 42
number (empty to quit): -7
  -7 × 2 = -14
number (empty to quit): 12abc
  "12abc" is not a number
number (empty to quit): 
```

## Summing numbers from input

Read numbers one per line until the end of input. Your own buffer `var line: [64]u8` avoids the heap, so this can handle even a million lines.

```tori
fn to_int(s: str) -> i64 {
    var v = 0
    var neg = false
    for i in 0..s.span {
        ch := s[i]
        if ch == '-' { neg = true } else { v = v * 10 + @as(i64, ch - '0') }
    }
    return neg ? -v : v
}

fn main() {
    var line: [64]u8
    var sum = 0
    var cnt = 0
    var mx = 0
    for {
        s := ask(line)
        if s.span == 0 { break }
        n := to_int(s)
        if cnt == 0 || n > mx { mx = n }
        sum = sum + n
        cnt = cnt + 1
    }
    say("numbers: ", cnt, ", sum: ", sum, ", max: ", mx)
}
```
<!-- input: 10\n-3\n25\n7 -->
```text
10
-3
25
7
numbers: 4, sum: 39, max: 25
```

```bash
seq 1 100000 | tori run sum.tr       # numbers: 100000, sum: 5000050000, max: 100000
```

## Reversing a string

There's no string concatenation, so the new string is built in your own buffer and a slice is returned. For ASCII it's enough to reverse the bytes. For UTF-8 you have to reverse by characters: a multi-byte character must keep its bytes in order.

```tori
fn utf8_len(b: u8) -> usize {        // how many bytes the character starting with b takes
    if b < 0x80 { return 1 }
    if b < 0xE0 { return 2 }
    if b < 0xF0 { return 3 }
    return 4
}

fn main() {
    s := ask("string: ")
    var out: [1024]u8
    var w = s.span                   // write from the end of the buffer
    var i: usize = 0
    for i < s.span {
        n := utf8_len(s[i])
        w = w - n
        for k in 0..n { out[w + @as(usize, k)] = s[i + @as(usize, k)] }
        i = i + n
    }
    say(out[0..s.span])
}
```
<!-- input: Héllo, Tori! -->
```text
string: Héllo, Tori!
!iroT ,olléH
```

Strings longer than 1024 bytes would corrupt memory in this example, because bounds aren't checked. In a real program check `s.span` first.

## Sorting an array

Insertion sort. The function takes a pointer to the first element and a length, so it works for arrays of any size, and it sorts the array itself, not a copy.

```tori
fn sort(p: *i64, n: i64) {
    for i in 1..n {
        x := p[i]
        var j = i - 1
        for j >= 0 && p[j] > x {
            p[j + 1] = p[j]
            j = j - 1
        }
        p[j + 1] = x
    }
}

fn show(p: *i64, n: i64) {
    for i in 0..n { put(p[i], " ") }
    say()
}

fn main() {
    var a: [10]i64
    var seed = 7
    for i in 0..10 {
        seed = (seed * 1103515245 + 12345) % 2147483648
        a[i] = seed % 100
    }
    show(&a[0], 10)
    sort(&a[0], 10)
    show(&a[0], 10)
}
```
```text
16 33 38 71 40 21 62 87 96 17 
16 17 21 33 38 40 62 71 87 96 
```

Why not `*[10]i64`: indexing a pointer steps by the size of what it points to. For `p: *[10]i64`, `p[1]` is *the next array of 10 numbers*, not the second element. If you really need a pointer to an array, write `(*p)[i]`. But a pointer to an element is simpler and more general.

## FizzBuzz

```tori
fn main() {
    for i in 1..16 {
        if i % 15 == 0 {
            put("FizzBuzz")
        } else if i % 3 == 0 {
            put("Fizz")
        } else if i % 5 == 0 {
            put("Buzz")
        } else {
            put(i)
        }
        put(i < 15 ? " " : "\n")
    }
}
```
```text
1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz
```

## Counting words

A word is a run of non-whitespace bytes. The "inside a word" state is kept in one `bool`.

```tori
fn is_space(c: u8) -> bool {
    return c == ' ' || c == '\t'
}

fn main() {
    var words = 0
    var lines = 0
    var bytes: usize = 0
    for {
        s := ask()
        if s.span == 0 { break }
        lines = lines + 1
        bytes = bytes + s.span
        var in_word = false
        for i in 0..s.span {
            sp := is_space(s[i])
            if !sp && !in_word { words = words + 1 }
            in_word = !sp
        }
    }
    say("lines: ", lines, ", words: ", words, ", bytes: ", bytes)
}
```
<!-- input: Tori — a tiny language\n  with big   plans -->
```text
Tori — a tiny language
  with big   plans
lines: 2, words: 8, bytes: 42
```

The dash "—" counts as a word too: to the program it's just non-whitespace bytes.

## Primes: the sieve of Eratosthenes

`[N]bool` instead of a bitmask: simple and fast. A 10,000-element array lives comfortably on the stack.

```tori
fn main() {
    var composite: [10000]bool
    var count = 0
    var last = 0
    for i in 2..10000 {
        if composite[i] { continue }
        count = count + 1
        last = i
        var j = i * i
        for j < 10000 {
            composite[j] = true
            j = j + i
        }
    }
    say("primes below 10000: ", count, ", the last one: ", last)
}
```
```text
primes below 10000: 1229, the last one: 9973
```

## A stack on an array

A struct with an array and a counter, plus functions that take it by pointer. That's how "objects" are done in Tori.

```tori
struct Stack { items: [64]i64, top: i64 }

fn push(s: *Stack, v: i64) {
    s.items[s.top] = v
    s.top = s.top + 1
}

fn pop(s: *Stack) -> i64 {
    s.top = s.top - 1
    return s.items[s.top]
}

// Reverse Polish notation: "3 4 + 2 *" = (3 + 4) * 2
fn rpn(expr: str) -> i64 {
    var st = Stack { }
    var num = 0
    var in_num = false
    for i in 0..expr.span {
        c := expr[i]
        if c >= '0' && c <= '9' {
            num = num * 10 + @as(i64, c - '0')
            in_num = true
            continue
        }
        if in_num {
            push(&st, num)
            num = 0
            in_num = false
        }
        switch c {
            '+' => push(&st, pop(&st) + pop(&st))
            '*' => push(&st, pop(&st) * pop(&st))
            '-' => {
                b := pop(&st)
                push(&st, pop(&st) - b)
            }
        }
    }
    if in_num { push(&st, num) }
    return pop(&st)
}

fn main() {
    say(rpn("3 4 + 2 *"), " ", rpn("10 2 3 * -"), " ", rpn("42"))
}
```
```text
14 4 42
```

## More examples

The [`examples/`](../examples) folder has bigger programs:

* `hello.tr` — the classic.
* `coolsnake.tr` — snake for the terminal: a menu, four difficulty levels, a skin shop paid with XP and a save file, all with raw terminal mode through `@sys`.

The biggest Tori program is the compiler itself, [`tori.tr`](../tori.tr), about 7,500 lines.

Next: [Compiler internals →](10-compiler.md)
