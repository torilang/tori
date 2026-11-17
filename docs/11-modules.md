# 11. Modules and packages

A program can be split into files. Every `.tr` file is a **module**. It brings in other modules with a `use` line and decides itself what to show to the outside with the word `pub`.

## `use`: bringing in a module

```
// main.tr
use geom/vec                // the file geom/vec.tr next to main.tr

fn main() {
    a := vec.Vec { x: 3, y: 4 }
    say(vec.len2(a), " ", a.len2())
}
```

```
// geom/vec.tr
pub struct Vec { x: i64, y: i64 }

pub fn Vec.len2(a: Vec) -> i64 { return a.x * a.x + a.y * a.y }
pub fn len2(a: Vec) -> i64 { return a.len2() }
```

* A path in `use` is written with `/`, without `.tr`, and is always resolved from the **root** — the folder of the main file (the one given to `tori run`/`bld`). Not from the current module's folder: `use util` in `geom/vec.tr` finds `util.tr` in the root, not `geom/util.tr`.
* A module's names are reached through **the last part of the path**: `use geom/vec` → `vec.Vec`, `vec.len2`, `vec.N`. This works wherever a name is written: in expressions, types (`p: vec.Vec`), array sizes (`[vec.N]i64`), variants (`vec.Dir.Up`), struct literals.
* Methods don't need importing: `a.len2()` finds the method by the value's type.

Forms:

| Form | What it gives |
| :--- | :--- |
| `use geom/vec` | names as `vec.name` |
| `use geom/vec as v` | names as `v.name` (when the last parts of two paths match or the name is long) |
| `use util { clamp, LIMIT }` | `clamp` and `LIMIT` without a prefix; nothing else from `util` is brought in |

`as` and `{ }` can't be used in the same line. If you need both, write two `use` lines for the same file.

### `use` goes only at the start of a file

`use` lines go at the start of a file, before the first declaration. Blank lines and comments may come before them. Each `use` starts at the beginning of a line, one per line.

```tori
fn helper() {}
use util
```
```text
tori: error, line 2: use goes at the start of a file, before declarations
```

This is for speed: to find all of a program's files, the compiler only has to read the headers, not every file in full. It's convenient for the reader too: all dependencies are visible in the first lines.

### Order and cycles

* The order of `use` lines doesn't matter, just like the order of declarations.
* Modules may bring each other in cyclically: `vec` uses `util`, and `util` uses `vec`. Types, constants and functions are resolved the same way as inside one file.
* Each file is compiled once, no matter how many modules use it.

## `pub`: what's visible outside

By default everything declared in a module is visible only inside it. `pub` before `fn`, `struct`, `enum`, `const` or `var` opens the declaration to other modules.

```tori
pub const LIMIT = 100
pub struct Line { a: i64, b: i64 }
pub enum Dir { Up, Down }
pub var moved: i64

pub fn clamp(x: i64, lo: i64, hi: i64) -> i64 {
    if x < lo { return lo }
    if x > hi { return hi }
    return x
}

fn main() {
    moved += 1
    say(clamp(150, 0, LIMIT), " ", moved)
}
```
```text
100 1
```

* The fields of a `pub struct` and the variants of a `pub enum` are visible together with the type. Individual fields can't be hidden.
* **Methods** are marked `pub` too: `pub fn Vec.len2(…)`. Without `pub` a method can only be called inside the module where its type is declared.
* A method of a built-in type (`fn i64.sq()`) is visible in its own module, and from other modules only if it's `pub`.
* In a single-file program `pub` changes nothing.

Using a hidden name is an error:

```text
tori: error, main.tr, line 7: this name is not marked pub in its module — 'sq'
```

In a multi-file program errors show which file the line is in: the path is relative to the root (`main.tr`, `geom/vec.tr`).

## Packages: `--pkg`

A package is a folder of modules that can live anywhere (for example, a downloaded dependency). It's added with a flag after the file name:

```bash
tori run main.tr --pkg=json=vendor/json
tori bld main.tr --pkg=json=vendor/json --pkg=img=../libs/img
```

| In code | Which file |
| :--- | :--- |
| `use json` | `vendor/json/lib.tr` — the package's main module |
| `use json/parse` | `vendor/json/parse.tr` |
| `use json/parse as p` | the same, names as `p.name` |

* A package name is Latin letters, digits and `_`. There can be any number of `--pkg` flags, each name once.
* Inside a package, `use` looks for files from the **package** root: `use parse` in `vendor/json/lib.tr` is `vendor/json/parse.tr`. So a package doesn't care where it was put.
* If both a local file and a package file match (`json.tr` in the root and `vendor/json/lib.tr` with `--pkg=json=vendor/json`), it's an error: rename your file.
* For `tori run` the flags go right after the file, before the program's arguments. The program doesn't see them:

```bash
tori run main.tr --pkg=json=vendor/json one two      # program argv: main.tr one two
```

## `nest.toml`

You don't have to type `--pkg` by hand: a project's dependencies are listed in `nest.toml`, and `tori` reads it itself.

```toml
[deps]
json = "vendor/json"              # same as --pkg=json=vendor/json
math = "~/.tori/packs/math/src"   # ~ is the home folder
```

`nest.toml` is looked up in the main file's folder and one level above. Packages are written into it by the `nest` package manager: `nest install math` ([chapter 12](12-nest.md)).

## Limits

| What | Limit |
| :--- | :--- |
| files in a program | 256 (including the built-in runtime) |
| `use` lines and names in `{ }` | 1024 for the whole program |
| `--pkg` packages | 63 |
| all files together | 4 MB, same as one source |

## Messages

| Message | Cause |
| :--- | :--- |
| use: no such file — 'geom/vec.tr' | no file at this path from the root |
| use: no such file in the package | `use json/x`, but the package folder has no `x.tr` (or `lib.tr` for `use json`) |
| use: both a local file and a package with the same name match — rename the file | `json.tr` in the root and `lib.tr` in the package `--pkg=json=…` |
| use goes at the start of a file, before declarations | `use` after `fn`, `struct`… |
| use must start at the beginning of a line | indentation before `use` |
| use: expected a module path, e.g. use geom/vec | `use` without a path or with a broken path |
| use: expected a name after as | `use util as` |
| use: as and { } cannot be used together | `use util as u { clamp }` |
| use: unclosed } | `use util { clamp` |
| use: expected comma-separated names in { } | `use util { , }` |
| use: unexpected text at the end of the line | something after the path other than `as` and `{ }` |
| use: this name is already taken by another use | two `use` lines with the same last part: `use a/vec` and `use b/vec` (needs `as`) |
| name already declared | a declaration with the same name as a used module (`use util` and `fn util()`) |
| use: the module has no such name | a name from `{ }` doesn't exist in the module |
| use: this name is not marked pub in its module | a hidden name taken in `{ }` or via `vec.name` |
| expected fn, struct, enum, const or var after pub | `pub` before something else |
| use: too many files / use: too many names | more than 256 files or 1024 names from `use` |
| a package is written as: --pkg=name=folder (name — Latin letters, digits and _) | a malformed flag |
| a package with this name is already given | two `--pkg` flags with the same name |
