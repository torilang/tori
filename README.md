<div align="center">

# ⛩ Tori

**A tiny compiled language that builds native binaries in about a millisecond.**

Static types · no runtime · no libc · no linker · self-hosted · Linux and Windows

[![release](https://img.shields.io/github/v/release/torilang/tori?color=E8452C&label=release)](https://github.com/torilang/tori/releases)
[![license](https://img.shields.io/badge/license-MIT-1C1C1A)](LICENSE)
[![platforms](https://img.shields.io/badge/platforms-linux%20x86--64%20%7C%20windows%20x64-8A8983)](#install)
[![docs](https://img.shields.io/badge/docs-read-E8452C)](docs/README.md)

<img src="bench/compile-time.png" alt="Compile time of 30 programs: tori 27 ms, g++ -O0 1.20 s, rustc 1.22 s, clang++ -O2 1.68 s" width="820">

</div>

```tori
struct Pt { x: i64, y: i64 }

fn Pt.dist2(a: Pt, b: Pt) -> i64 {
    dx := a.x - b.x
    dy := a.y - b.y
    return dx * dx + dy * dy
}

fn main() {
    name := ask("What's your name? ")
    say("Hello, ", name, "!")
    p := Pt { x: 1, y: 2 }
    say("distance² = ", p.dist2(Pt { x: 4, y: 6 }))
}
```

```console
$ tori run hello.tr
tori: built in 0.41 ms
What's your name? Tori
Hello, Tori!
distance² = 25
```

## Why Tori

* **Instant builds.** `tori` parses and writes x86-64 machine code in one go — no AST, no IR, no linker. A typical program builds in under a millisecond; the 7,500-line compiler builds itself in about 18 ms.
* **Real executables, nothing attached.** The output is a static ELF64 or a PE32+ `.exe`. Hello world is about 1 KB. No libc, no C runtime, no dependencies to install.
* **Small, strict and predictable.** Immutable by default, no implicit lossy conversions, zeroed memory, structs, enums, pointers, methods, modules. No garbage collector, no exceptions, no hidden costs.
* **Close to the metal.** Talk to the kernel directly with `@sys`, call any Windows DLL with `@win`, and pick the branch per OS at compile time with `if @os("win")`.
* **Windows too, from the same source.** `tori bld app.tr --os=win` gives you an `.exe` on Linux, and `tori.exe` runs natively on Windows and builds byte-identical files.
* **Windows, pixels and input built in.** `window`, `frame`, keyboard (with real layouts and dead keys) and mouse work on X11 and Win32 with no libraries.
* **Self-hosted.** The compiler, its runtime and the ELF/PE writers are all written in Tori — in a single file, [`tori.tr`](tori.tr).

## Install

Grab `tori` (Linux x86-64) or `tori.exe` (Windows x64) from the [latest release](https://github.com/torilang/tori/releases/latest).

```bash
chmod +x tori
mv tori ~/.local/bin/        # anywhere on your PATH
tori run examples/hello.tr
```

On Windows put `tori.exe` in any folder on your `PATH` and use it the same way.

## Commands

| Command | What it does |
| :--- | :--- |
| `tori run app.tr [args…]` | build in memory and run right away |
| `tori bld app.tr` | build a native executable next to the source |
| `tori bld app.tr --os=win` | build a Windows `.exe` (`--os=lin` for an ELF) |
| `tori chk app.tr` | type-check only |
| `tori asm app.tr` | an assembly listing of the generated code |
| `tori … --pkg=name=folder` | add a package for `use name` |

## Documentation

The [documentation](docs/README.md) is a short book; every code sample in it is compiled and run by `docs/check.py`.

| | | |
| :--- | :--- | :--- |
| 1. [First steps](docs/01-first-steps.md) | 5. [Data](docs/05-data.md) | 9. [Recipes](docs/09-recipes.md) |
| 2. [Types and values](docs/02-types.md) | 6. [Input, output, windows](docs/06-io.md) | 10. [Compiler internals](docs/10-compiler.md) |
| 3. [Control flow](docs/03-control.md) | 7. [Compiler and CLI](docs/07-tooling.md) | 11. [Modules and packages](docs/11-modules.md) |
| 4. [Functions and methods](docs/04-functions.md) | 8. [Low level](docs/08-low-level.md) | 12. [Packages: nest](docs/12-nest.md) |

Everything on one page: the [reference](docs/reference.md).

## Examples

* [`examples/hello.tr`](examples/hello.tr) — hello world.
* [`examples/coolsnake.tr`](examples/coolsnake.tr) — snake for the terminal: a menu, four difficulty levels, a skin shop paid with XP and a save file, all in raw terminal mode through `@sys`.

```bash
tori run examples/coolsnake.tr
```

## Packages

| | |
| :--- | :--- |
| [**nest**](https://github.com/torilang/nest) | the package manager, written in Tori: `nest new`, `nest install math`, `nest install shoji --local` |
| [**tori-index**](https://github.com/torilang/tori-index) | the package index; publishing is a pull request |
| [**shoji**](https://github.com/torilang/tori-index/tree/main/shoji) | a GUI toolkit: panels, buttons, text fields, TrueType fonts, PNG, HiDPI scaling, input in any language |

```bash
nest new hello && cd hello
nest install shoji
tori run src/main.tr
```

## Benchmark

30 small programs — recursion, sorting, sieves, dynamic programming, BFS, a game of life, fixed-point Mandelbrot and more — written once in a tiny DSL and generated as **the same code** in Tori, C++ and Rust (`i64` values and arrays only, no dependencies beyond `printf`/`println!`). Before timing, the three binaries of every program are run and must print identical results. Each compiler is a fresh process timed from start to finished executable, median of 7 runs.

| Compiler | 30 programs | Per program (median) | vs Tori |
| :--- | ---: | ---: | ---: |
| **tori** | **27 ms** | **0.9 ms** | **1×** |
| g++ -O0 | 1.20 s | 40 ms | 44× |
| rustc | 1.22 s | 40 ms | 45× |
| rustc -O | 1.47 s | 48 ms | 54× |
| g++ -O2 | 1.48 s | 48 ms | 55× |
| clang++ -O0 | 1.51 s | 50 ms | 56× |
| clang++ -O2 | 1.68 s | 56 ms | 62× |

AMD Ryzen 7 7800X3D, Linux 7.3, g++ 16.2.1, clang++ 23.1.4, rustc 1.99.1.

This measures compile speed only. Tori's generator is a simple stack machine without register allocation, so its code runs slower than optimized C++ or Rust — the trade-off is deliberate. Reproduce it:

```bash
python3 bench/gen.py      # bench/programs.dsl -> bench/programs/*.tr, *.rs, *.cpp
python3 bench/run.py      # -> bench/results.json
python3 bench/chart.py    # -> bench/compile-time.png
```

## Building from source

`tori.tr` is the whole compiler. Any previous `tori` binary builds it, and the result must build itself byte for byte:

```bash
cp tori /tmp/t1 && /tmp/t1 bld tori.tr           # stage 1 (a running binary can't be overwritten)
cp tori /tmp/t2 && /tmp/t2 bld tori.tr           # stage 2
cmp /tmp/t2 tori && echo fixpoint                # stage 2 == stage 3
./tori bld tori.tr --os=win                      # tori.exe
```

See [compiler internals](docs/10-compiler.md) for how it works: three passes, an 8-byte keyword lexer, a runtime written in Tori, ELF and PE written field by field.

## Repository

```text
tori.tr       the compiler, its runtime and the ELF/PE writers
docs/         the documentation (python3 docs/check.py compiles every sample)
examples/     example programs
bench/        the compile-time benchmark
```

## License

[MIT](LICENSE)
