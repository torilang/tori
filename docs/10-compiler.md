# 10. Compiler internals

The Tori compiler is written in Tori: [`tori.tr`](../tori.tr), about 8,100 lines. It builds itself and runs on both Linux (`tori`) and Windows (`tori.exe`).

## Bootstrapping

| Stage | What it is | Built by |
| :--- | :--- | :--- |
| **stage 0** | a compiler written in x86-64 assembly; it started the language and is frozen now | `as` + `ld` |
| **bridge 0** | the last compiler version stage 0 understands | stage 0 |
| **bridge 1** | a compiler that already understands the new syntax (`fn main()`, `let`/`var`, `return`) but is itself written in the old one (`fn:main`, `~x`, `ret`) | bridge 0 |
| **bridge 2** | a transitional stage for seeds that don't understand `if @os(...)` yet | any previous `tori` |
| **tori** | [`tori.tr`](../tori.tr) — the current compiler | the previous `tori` |

`tori.tr` is an ordinary Tori program and may use the whole language: `+=`, iterating strings with `for`, `_` in numbers and so on. It's built by the previous version of `tori`. So a new feature enters the language in two steps: first it's implemented in `tori.tr` without using it and the compiler is rebuilt, then `tori.tr` itself may use it.

Bootstrapping is verified to a fixpoint: the `tori` built from `tori.tr` builds a byte-identical binary from it.

Stage 0 is only needed on a machine with no `tori` binary at all. Since every [release](https://github.com/torilang/tori/releases) ships a ready `tori` and `tori.exe`, in practice you start from one of them.

### Bootstrapping without an assembler

If you have any `tori` binary, no assembler is needed at any step:

1. The seed builds `tori.tr` → stage1.
2. stage1 builds `tori.tr` → stage2: everything in it, the runtime included, now comes from `tori.tr`.
3. stage2 builds `tori.tr` → stage3. stage2 and stage3 must match byte for byte; otherwise there's no fixpoint.
4. stage3 builds `tori.tr --os=win` → `tori.exe`.

On Windows the same works with `tori.exe` as the seed.

## How to rebuild `tori`

A running binary can't be overwritten: Linux returns `ETXTBSY`, and `tori` says "cannot write the output file". So rebuild through a copy:

```bash
cp tori /tmp/t && /tmp/t bld tori.tr                   # the new ./tori
```

After any change to the compiler, run one more round. The new `tori` must build a byte-identical binary from `tori.tr`:

```bash
cp tori /tmp/t1 && /tmp/t1 bld tori.tr && cp tori /tmp/t2 && /tmp/t2 bld tori.tr && cmp /tmp/t2 tori && echo "fixpoint"
```

If `cmp` finds a difference, the change altered code generation so that the compiler builds itself differently than it was built. Usually that's a bug in the new code.

After changes, also run the documentation check: `python3 docs/check.py`.

## Speed

On a Ryzen 7 7800X3D, `tori bld tori.tr` (8,100 lines, 247 KB of source) takes about **14 ms**. The compiler reports this itself: `tori bld tori.tr` prints "… in 13.55 ms" (it measures its own time with `clock_gettime`). Process startup costs almost nothing here: an empty Tori program runs in 0.1 ms.

The generator is a one-pass stack machine without register allocation. A small peephole step (below) removes the worst of the stack traffic, and the result runs at about the speed of `g++ -O0`: Tori trades the rest of the runtime speed for compile speed and simplicity. A comparison with `rustc` and `g++` is in the [main README](../README.md#benchmark).

## How it works

* **Three passes over the source.**
  * Pass 0 only records the names of all top-level declarations and where they are. It doesn't tokenize; it scans bytes, skipping strings and comments. About 1 ms of the time above goes to it.
  * Pass 1 parses the declarations themselves: function signatures, struct fields, enum variants, const values. If a struct or a constant is needed before its turn (a field type, an array size), the compiler parses it on the spot and comes back. This is also where a struct containing itself by value is caught.
  * Pass 2 generates code.

  That's why declaration order in a file doesn't matter.
* **Modules are joined into one text.** The driver reads the main file, scans only its header (the `use` lines before the first declaration, `scan_uses`) and keeps reading the needed files until no new ones turn up; each file once, cycles don't matter. All files go into one buffer after the runtime, each with its own number (0 — runtime, 1 — main file) and bounds `f_start`/`f_end`. The passes go over the files in turn; the current number is `g.cur_mod`. Every name in the table has a module and a `pub` flag, and `sym_vis` decides whether it's visible from here. The lexer joins `vec.name` into one token if `vec` is a name from `use` in this file (`alias_mod`), and the name is looked up directly in module `vec` (`sym_find_in`). So `vec.Vec` works wherever the grammar expects a name, with no special rules in the parser. Names from `use util { … }` are checked after pass 1 (`check_uses`). Before loading files, `nest_toml` reads `nest.toml` next to the main file and to each package (`[deps]` → the same roots as `--pkg`; `~` is `HOME` or `USERPROFILE`).
* **No AST.** Code is generated right during parsing, by a one-pass stack machine: the result of an expression goes into `rax`, intermediate values onto the stack.
* **A lexer built on the 8-byte rule.** Every keyword fits into 2–8 ASCII characters (the longest, `continue`, is exactly 8). The whole word is read into one 64-bit register, extra bytes are masked off, and a keyword is recognized with a single comparison (`return` = `0x6E7275746572`).
* **Peephole fusion without an AST.** The generator remembers where its last instructions are: `lea` of a local variable, a single load into `rax` (an immediate or `[rbp+d]`), a `setcc` after a comparison. The next construct may rewrite them while they are still the last bytes and no jump lands after them (`barrier`, the last jump target). So `x` is read with one `mov rax, [rbp+d]`; in `a + 1`, `a < b`, `arr[i]` a simple right operand goes straight into an immediate or `rcx` instead of `push`/`pop`; `x = …` and `x += …` write `[rbp+d]` directly; `if a < b` and `for a < b` jump on the comparison's flags with one `jcc`; division and remainder by a constant use shifts (a power of two) or multiplication by a magic number instead of `idiv`. Every rewrite keeps the meaning exactly: the same results, the same wraparound and rounding toward zero, division by zero still faults.
* **Machine code is written immediately**, byte by byte. ELF64 and PE32+ are assembled by the compiler itself, without a linker.
* **The runtime is in Tori too.** Output for `say` and `put`, input for `ask`, number printing, the heap — this is Tori source in string constants at the end of `tori.tr`: `RT_LIN` or `RT_WIN` (the OS-dependent parts: write, read, memory, exit) and `RT_COMMON` (shared). The compiler puts them in front of every program's text and compiles them together with the same generator. Runtime names aren't visible to the program; the generator calls its functions by name (`rt_print_str`, `rt_ask` and others). The compiler contains no prebuilt machine code bytes; ELF and PE headers are assembled field by field.
* **The window part of the runtime** is `RT_GUI` (the `Window` type, key codes) plus `RT_GUI_LIN`, `RT_GUI_KEY`, `RT_GUI_X` (the X11 protocol over a socket) or `RT_GUI_WIN` (USER32 and GDI32 through `@win`). It's linked in only if the program calls `window(`: the `uses_window` function looks for it in the text, skipping strings and comments. From the window part the program sees `window`, `window_dpi`, `frame`, `Window`, `KEY_*` and `MOUSE_*`, but not the internal `rt_*` names.
* **The `.exe` import table** is built from the names in `@win`: each DLL gets its own descriptor and its own chunk of the address table. A call goes through a cell of that table; the compiler writes the cell's address into the code before writing the file.
* **Methods are names with a dot.** `fn Vec.len2` is stored in the name table as an ordinary function named `Vec.len2`. For a call `a.len2()` the compiler takes the type name of the value on the left, appends `.len2` and looks for that function. The value on the left is already in `rax`, and it becomes the first argument.
* **Global variables** live in the same data segment as the runtime's heap state, right after it. They're not in the file: the segment has only an in-memory size (bss), and the system hands it out zero-filled. The address is taken with `lea r11, [rip+offset]`. The offset is known only at the end of the build, so the compiler remembers every such place and patches them before writing the file. Initial values (`var x: i64 = 5`) are written by the entry point code before `main` is called.
* **Compound assignment** `x += y` computes the address of `x` once, reads the value through it, computes, and writes back to the same address.
* **All state lives in one `struct G`**, and every function receives `g: *G`.
* **A compiler for both OSes.** Everything that depends on the OS the compiler itself runs on is gathered in the section "OS the compiler runs on", with branches chosen by `if @os(...)`. On Linux memory comes from `mmap` in large chunks, arguments are read from `/proc/self/cmdline`, and `tori run` runs the program from memory via `memfd_create` + `execveat`. On Windows memory comes from `VirtualAlloc`, arguments from `GetCommandLineW`, and `tori run` puts the `.exe` into a temp folder, starts it with `CreateProcessW`, waits and deletes it.

## Limits

| What | Limit |
| :--- | :--- |
| source file | 4 MB |
| output binary | 16 MB |
| names (variables, functions, types) | 8192 |
| struct fields and enum variants | 8192 |
| types (including every new `[N]T` and `*T`) | 4096 |
| length of one string literal | 64 KB |
| global `var` variables | 1 GB in total |
| global variable accesses in the code | 1,048,576 |
| distinct functions in `@win` | 64 |
| `@win` calls in the code | 65,536 |
| windows (`window`) | 16 |
| errors before giving up | 20 |

## A map of `tori.tr`

| Section | What's inside |
| :--- | :--- |
| start of the file | constants, `struct G` |
| OS the compiler runs on | `host_os`, `os_open`, `os_read`, `os_write`, `os_close` and others: `if @os(...)` branches |
| lexer | `next`, `lex_token`, `lex_number`, `lex_string`, `lex_escape` |
| errors | `err`, `errp`, `expect`, error recovery |
| types | `parse_type`, `coerce`, conversion rules |
| expressions | `parse_expr` and precedence levels, `pp_ask`, `pp_as`, `pp_sys`, `pp_win` (`win_call`, `imp_index`), calls `pp_call`, methods `pf_method` and `meth_find` |
| statements | `parse_stmt`, `stmt_if`, `stmt_if_os`, `stmt_for`, `stmt_sw`, `stmt_say` |
| top level | `top_name` and `scan_decl` (pass 0), `top_fn`, `top_pack`, `top_kind`, `top_const`, `top_var`, `resolve_decl` |
| modules | `load_file`, `parse_use`, `scan_uses`, `check_uses`, `add_pkg`, `nest_toml`, `nest_parse`, `nest_add`, `home_dir`; in the name table — `sym_vis`, `sym_find_in`, `alias_mod` |
| driver | `fn main`: arguments, `--pkg`, loading files, commands, building ELF/PE (`build_pe`: imports per DLL), global addresses (`fix_globals`), listing, running |
| end of the file | the runtime in Tori: `RT_LIN`, `RT_WIN`, `RT_COMMON`, the window part `RT_GUI`, `RT_GUI_LIN`, `RT_GUI_KEY`, `RT_GUI_X`, `RT_GUI_WIN`; next to it, `uses_window` |

Next: [Reference →](reference.md)
