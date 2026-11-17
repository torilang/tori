# 8. Low level

Tori has no standard library. Everything not covered by `say`, `put` and `ask` — files, arguments, memory, time — is done directly with Linux kernel system calls. The Tori compiler itself is written that way.

## `@sys` — a system call

`@sys(number, arg1, …, arg6)` executes the `syscall` instruction and returns the result as an `i64`:

* The first argument is the Linux x86-64 system call number (`0` read, `1` write, `2` open, `3` close, `9` mmap, `60` exit…), followed by up to six arguments.
* Numbers and pointers are passed as is. For a `str` a pointer to its bytes is passed (pass the length separately, with `.span`); for an array, its address.
* An error comes back as a negative code: `-9` is `-EBADF`, `-2` is `-ENOENT`, and so on.
* With `--os=win` `@sys` isn't available; `@win` is used there instead (see [below](#windows-win-and-os)).

```tori
fn main() {
    msg := "writing to stderr directly\n"
    n := @sys(1, 2, msg, msg.span)          // write(2, msg, len)
    bad := @sys(1, 99, msg, msg.span)       // write to a nonexistent fd
    say("bytes written: ", n, ", error: ", bad)
}
```
```text
writing to stderr directly
bytes written: 27, error: -9
```

### Strings for the kernel

The kernel expects file names with a zero byte at the end, while a Tori `str` stores its length and doesn't add `\0`. Append `\0` to the literal yourself: `"data.txt\0"`.

## Reading a file

Write a file, then read it back: `open` → `write`/`read` → `close`.

```tori
const O_RDONLY = 0
const O_WRONLY_CREAT_TRUNC = 0x241

fn main() {
    path := "demo.txt\0"
    text := "first line\nsecond\n"

    fd := @sys(2, path, O_WRONLY_CREAT_TRUNC, 420)      // open(path, flags, 0644)
    if fd < 0 {
        say("can't open for writing: ", fd)
        return
    }
    @sys(1, fd, text, text.span)
    @sys(3, fd)

    var buf: [4096]u8
    rd := @sys(2, path, O_RDONLY, 0)
    n := @sys(0, rd, &buf, 4096)                         // read: how many bytes were read
    @sys(3, rd)
    say("read ", n, " bytes:")
    put(buf[0..@as(usize, n)])                           // the file already has its own \n
}
```
```text
read 18 bytes:
first line
second
```

If the file is larger than the buffer, call `read` in a loop until it returns `0`. That's how the compiler reads sources: `fn main` in `tori.tr`.

## Command-line arguments

`fn main()` gets no arguments. They can be read from `/proc/self/cmdline`, where they lie back to back, each ending with a zero byte:

```tori
fn main() {
    var buf: [4096]u8
    fd := @sys(2, "/proc/self/cmdline\0", 0, 0)
    n := @sys(0, fd, &buf, 4096)
    @sys(3, fd)

    var start = 0
    var idx = 0
    for i in 0..n {
        if buf[i] == 0 {
            say("argv[", idx, "] = ", buf[start..i])
            idx = idx + 1
            start = i + 1
        }
    }
}
```
<!-- args: hello 42 -->
```text
argv[0] = t.tr
argv[1] = hello
argv[2] = 42
```

This example was run as `tori run t.tr hello 42`. Under `tori run` argument zero is the source name; for a binary built with `bld` it's its path, as usual.

The compiler reads its arguments the same way: `main` in `tori.tr` calls `slurp("/proc/self/cmdline", …)`. The environment sits next to it, in `/proc/self/environ`.

## Your own memory: `mmap`

Arrays live on the stack, and their size is known at compile time. If you need a large or not-known-in-advance amount, ask the kernel for memory:

```tori
fn alloc(n: i64) -> *u8 {
    p := @sys(9, 0, n, 3, 0x22, -1, 0)       // mmap(0, n, READ|WRITE, PRIVATE|ANONYMOUS, -1, 0)
    if p < 0 && p > -4096 { return null }    // error: -errno
    return @as(*u8, p)
}

fn main() {
    n := 10000000
    big := @as(*i64, alloc(n * 8))           // writing through a pointer works without var
    if big == null {
        say("out of memory")
        return
    }
    for i in 0..n { big[i] = i }
    say("big[9999999] = ", big[9999999])
}
```
```text
big[9999999] = 9999999
```

Memory from `mmap` comes zero-filled. It's freed with `munmap` (`@sys(11, address, size)`) or automatically when the program exits. The Tori compiler allocates all its memory this way, with the `mem` function in `tori.tr`.

## Exiting with a code

`return` from `fn main() -> i32` sets the exit code (see [chapter 4](04-functions.md#fn-main-and-the-exit-code)). To end the program from anywhere, use the `exit` system call:

```tori
fn fail(msg: str) {
    say("error: ", msg)
    @sys(60, 2)                    // exit(2) — execution doesn't continue
}

fn main() {
    fail("file not found")
    say("we won't get here")
}
```
```text
error: file not found
```

## Windows: `@win` and `@os`

Windows doesn't offer programs Linux-style system calls: the system is functions in DLLs. `@win("Function", arg1, …)` calls them. It calls the function with the Win64 calling convention and returns its result as an `i64`:

* `"Function"` is taken from `kernel32.dll`. A function from another DLL is written with the DLL name and a dot: `"USER32.MessageBoxW"`, `"GDI32.GetStockObject"`. The name is a string literal; the compiler builds the `.exe` import table from all the names.
* Up to 16 arguments. Integers, `bool` and pointers are passed. For a `str` a pointer to its bytes is passed: pass the length separately with `.span`, and if Windows expects a NUL-terminated string, append `\0` to the literal. Floats and whole structs can't be passed, only a pointer `&x`.
* The result is the `rax` register as is. For functions returning `BOOL` or `DWORD` only the low 32 bits matter: `@as(u32, @win(...))`.
* Up to 64 distinct functions per program.
* `@win` exists only with `--os=win`; in a Linux build it's a compile error.

To make one source work on both OSes, the system part is split with `if @os(...)`:

```tori
fn pid() -> i64 {
    if @os("win") {
        return @as(i64, @as(u32, @win("GetCurrentProcessId")))
    } else {
        return @sys(39)                       // getpid
    }
}

fn main() {
    say("process id: ", pid())
}
```

* The compiler picks the branch: only the branch for the target OS is compiled, the others aren't even parsed. So the `"win"` branch can use `@win` and the `"linux"` branch `@sys`.
* The parentheses hold `"win"` or `"linux"`. A chain is written as usual: `if @os(...) { } else if @os(...) { } else { }`.
* `@os` is only allowed in an `if` condition; it can't be used in an expression.

The compiler itself is written this way: everything that depends on the OS it runs on (files, memory, the clock, `tori run`) is gathered in the section "OS the compiler runs on" in `tori.tr`. The window part of the runtime works the same way, except that Linux and Windows live in separate runtime parts there ([chapter 10](10-compiler.md#how-it-works)).

## What Tori doesn't check

The language does nothing behind your back, so it doesn't catch you either:

* **Array and slice bounds aren't checked.** `a[100]` on a `[10]i64` reads someone else's memory.
* **Integer overflow isn't caught**; the value wraps modulo 2ⁿ.
* **Division by zero** kills the process with `SIGFPE`.
* **`null` and dangling pointers** kill the process with `SIGSEGV`. Don't return a pointer to a local variable from a function: after it returns, its memory is reused by other calls.
* **A literal's range** isn't checked: `x: u8 = 300` gives 44.
* **There are no read-only pointers.** You can't take `&` of an immutable variable, but you can write through any `*T` you got.
* **Writing into a string literal through a pointer.** The compiler rejects `s[0] = 120`, but `s.ptr` and `&s[0]` give an ordinary `*u8`, and the compiler won't stop writes through it. For a literal it crashes the program (`SIGSEGV`), because literals live right in the code. To change bytes, copy them into your own `var buf: [N]u8`.

## How functions are called (ABI)

You need this for `tori asm` and for debugging:

* The compiler is a stack machine. The result of an expression is in `rax`; a `str` is in the pair `rax` (pointer) and `rdx` (length). For a struct or an array, `rax` holds the address.
* Function arguments are passed on the stack, each taking 8-byte slots. Structs and arrays are copied onto the stack whole, `(@size(T) + 7) / 8` slots.
* For a struct or array result, the caller reserves room in its frame and passes its address as a hidden first argument. `return` copies the value there and returns that address in `rax`.
* The frame is standard: `push rbp; mov rbp, rsp`. Room for all local variables is reserved at once, and a variable is zeroed at the moment it's declared (in a loop, on every iteration).
* A program starts with `call main`, after which the exit code from `eax` goes to `exit` (to `ExitProcess` on Windows).

Tori doesn't link with C libraries: there's no linker, and the ELF is built statically.

Next: [Recipes →](09-recipes.md)
