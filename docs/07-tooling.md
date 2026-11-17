# 7. Compiler and CLI

Everything is done by one program, `tori`: it has no projects, configs or optimization flags.

## Commands

| Command | What it does | What appears on disk |
| :--- | :--- | :--- |
| `tori run file.tr [args...]` | builds and runs the program from memory | nothing |
| `tori bld file.tr` | builds an executable | `file` (ELF) |
| `tori bld file.tr --os=win` | builds an `.exe` for Windows | `file.exe` |
| `tori bld file.tr --os=lin` | builds an ELF for Linux (needed when the compiler is `tori.exe`) | `file` |
| `tori chk file.tr` | only checks syntax and types, prints `tori: ok` | nothing |
| `tori asm file.tr` | assembly listing of the generated code | `file.asm` |
| `tori … file.tr --pkg=name=folder` | adds a package for `use name` ([chapter 11](11-modules.md#packages---pkg)) | — |
| `tori crab` | 🦀 | nothing |
| `tori tori` | ⛩ | nothing |

* If you like typing things out, `tori build` and `tori check` work too.
* A program can consist of several files ([chapter 11](11-modules.md)): the compiler is given only the main one and finds the rest by itself through `use` lines.
* Packages from `nest.toml` (the `[deps]` section) are added automatically, as if passed with `--pkg` ([chapter 12](12-nest.md#nesttoml)).
* The `--os=…` and `--pkg=…` flags go after the file name; for `run`, right after it, before the program's arguments.
* Without `--os=lin` or `--os=win` the program is built for the OS the compiler runs on: `tori` builds an ELF, `tori.exe` an `.exe`.
* The output file is named after the source without `.tr`. If the source has no `.tr` extension, you get `file.out`, so the source isn't overwritten.
* With no arguments or an unknown command, `tori` prints a short help and exits with code 1.

### `run`

`tori run` builds the program straight into memory (`memfd_create`) and runs it from there (`execveat`), writing nothing to disk. Everything after the file name is passed to the program as arguments. The exit code of `tori run` is the program's own exit code.

Before starting, `tori run` prints the build time to **stderr**: `tori: built in 0.36 ms`. The program's output goes to stdout separately, so redirects and pipes (`tori run gen.tr > data.txt`, `… | sort`) get only that. On a compile error there's no timing line.

```bash
tori run main.tr one two        # the program sees argv: main.tr one two
echo $?                         # the program's exit code
```

### `bld`

```bash
tori bld main.tr                # ./main — a static ELF64, no libc
tori bld main.tr --os=win       # main.exe — PE32+ for Windows x64
```

`bld` prints what it built, how many bytes and how fast:

```text
tori: built -> hello (1133 bytes) in 0.33 ms
tori: built -> hello.exe (2560 bytes) in 0.39 ms
```

The result is a self-contained file: hello world weighs about 1 KB as an ELF and 2.5 KB as an `.exe`.

The time in `run` and `bld` is measured inside the compiler with a monotonic clock (`clock_gettime`): from the start of its work to the finished binary, including reading the source and writing the file.

### `asm`

The listing helps you see what your code turns into, and helps debug the compiler itself. It has addresses, bytes and instructions, with the runtime first:

```text
; Tori v0.1 — listing hello.tr
; ELF64 x86-64, base 0x00400000, entry point 0x0040045f
; columns: address | bytes | instruction
;
; ---- runtime: written in Tori (RT_LIN + RT_COMMON), compiled before every program ----
...
; ---- program code ----
...
```

## Compile errors

The compiler doesn't stop at the first error. It reports it, skips the rest of the statement and keeps parsing. At the end it prints a summary and exits with code 1:

```tori
struct P { x: i64 }

fn main() {
    a := 1 + "two"
    n := 300
    let b: u8 = n
    p := P { x: 1 }
    say(p.zz)
    q := nope(1)
    say(a)
}
```
```text
tori: error, line 4: operand must be a number: str
tori: error, line 6: cannot convert without @as: i64 → u8
tori: error, line 8: no such field — 'zz'
tori: error, line 9: unknown name — 'nope'
tori: error, line 10: unknown name — 'a'
tori: errors total: 5
```

* A message is `tori: error, line N: text`, sometimes with details: which types didn't match or which name wasn't found.
* There's at most one error per line, so a single typo doesn't produce a pile of messages.
* If a declaration has an error, the variable isn't created. That's why line 10 complains "unknown name — 'a'", even though `a` is declared on line 4. Fix errors top to bottom: some of the lower ones will disappear by themselves.
* An unclosed `{` is detected at the next `fn`/`struct`/`enum`/`const`/`var` at the start of a line, and parsing resumes from there.
* The summary line `errors total: N` is printed only if there's more than one error.
* After 20 errors the compiler gives up.
* Errors go to stderr.

The full list of messages is in the [reference](reference.md#compiler-messages).

## Runtime errors

Tori has no runtime checks. What can crash a program:

| Situation | What happens |
| :--- | :--- |
| integer division by zero | `SIGFPE`, shell exit code 136 |
| dereferencing `null` or a garbage pointer | `SIGSEGV`, code 139 |
| writing into a string literal through a pointer (`s.ptr`) | `SIGSEGV`, code 139 |
| deep recursion | stack overflow, `SIGSEGV` |
| going out of array bounds | **nothing happens**: neighboring memory is silently read or corrupted |
| integer overflow | **nothing**: the value wraps around |

## Building for Windows: `--os=win`

* The output is a PE32+ (x86-64) console application for Windows Vista and later. It has two sections: `.text` (code and runtime) and `.data` (the import table and global variables).
* The runtime takes only `kernel32.dll` from the system: `GetStdHandle`, `WriteFile`, `ReadFile`, `ExitProcess`, `SetConsoleOutputCP`, `SetConsoleCP`, `VirtualAlloc`. If the program itself calls Windows functions through `@win` or opens windows, their DLLs are added to the import table too, e.g. `user32.dll` and `gdi32.dll`. There's no C runtime.
* At startup the console is switched to UTF-8; `ask` understands both `\n` and `\r\n`.
* `@sys` is Linux system calls; with `--os=win` it's a compile error. Code for both OSes is split with `if @os("win") { … } else { … }` and `@win`, see [chapter 8](08-low-level.md#windows-win-and-os). Windows (`window`, `frame`) work on both OSes without that.
* Tested under Wine (Proton 11.0): the `.exe` output matches the ELF output of the same programs.

```bash
tori bld main.tr --os=win
wine main.exe                   # or copy it to Windows
```

### The compiler on Windows: `tori.exe`

The compiler also runs on Windows itself. `tori.exe` is built from the same `tori.tr`:

```bash
tori bld tori.tr --os=win       # tori.exe
```

`tori.exe` understands the same commands as `tori`:

* `bld` without a flag builds an `.exe`, with `--os=lin` an ELF for Linux;
* `run` puts the `.exe` into a temp folder, runs it with the same stdin, stdout and stderr, waits and deletes it;
* error messages and exit codes are the same as on Linux.

Both versions build byte-identical files: `tori.exe bld tori.tr --os=lin` gives the same `tori` as `tori bld tori.tr` on Linux, and `tori.exe bld tori.tr` the same `tori.exe`.

## What about macOS?

```bash
tori bld main.tr --os=mac
```

The compiler will honestly try, draw an apple, apologize and exit with code 1. It doesn't build Mach-O.

## `tori crab`

An orange crab in the terminal and respect to the Rustaceans. A nod to Ferris, Rust's mascot.

## `tori tori`

A red torii gate (鳥居) and a reminder that "tori" (鳥) means "bird" in Japanese. Whoever typed the command has passed through the gate.

Next: [Low level →](08-low-level.md)
