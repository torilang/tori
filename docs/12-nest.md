# 12. Packages: `nest`

`nest` is Tori's package manager, like `cargo` for Rust. It doesn't compile: it downloads packages and writes them into the project's `nest.toml`. `tori run` and `tori bld` read `nest.toml` themselves and find the packages for `use` ([chapter 11](11-modules.md)).

```bash
nest new hello          # a new project
cd hello
nest install math       # download math and add it to nest.toml
tori run src/main.tr    # use math works: tori takes the path from nest.toml
```

`nest` is written in Tori itself: its source is the [torilang/nest](https://github.com/torilang/nest) repository, a program of four modules. It downloads packages with `git`, so `git` must be installed (on Windows, [Git for Windows](https://git-scm.com)).

## Commands

| Command | What it does |
| :--- | :--- |
| `nest new name` | a `name/` folder with `nest.toml` and `src/main.tr` |
| `nest install package` | the first time downloads the package into `~/.tori/packs/package`, later only checks for updates; adds the package to `nest.toml` |
| `nest install package --local` | copies the package into the project folder, next to `src` (`./package/`), and adds it from there: you can edit this copy |
| `nest install` | downloads everything listed in `nest.toml`: for example, after a `git clone` of someone's project |
| `nest remove package` | removes the package from `nest.toml` (the download stays) |
| `nest list` | what's listed, versions, and what hasn't been downloaded yet |
| `-y` | update without asking |

Short forms: `nest i`/`add`, `nest rm`, `nest ls`. `nest` looks for `nest.toml` in the current folder, and one level up from `src/`. If there's no such file, `nest install package` creates it in the current folder.

### Updates

A repeated `nest install math` doesn't download anything again. It updates the index and compares the version of the code in the index with the downloaded one. If the package's code has changed, `nest` asks:

```text
nest: the source code of package math has changed. Update? [Y/n]
```

Enter or "y" downloads the new version, "n" keeps the old one. Without a connection `nest` warns and works with what was downloaded before.

`nest` never touches a local copy (`--local`): a repeated `install --local` only adds it to `nest.toml` again.

## `nest.toml`

```toml
[package]
name = "hello"
version = "0.1.0"

[deps]
math = "~/.tori/packs/math/src"   # a global package
vec = "vec"                       # a local copy: the ./vec folder
```

* `[deps]` is what the compiler reads: `name = "folder"`. It's the same as `--pkg=name=folder`. If a package is given both by a flag and in `nest.toml`, the flag wins.
* `~/` is the home folder: `$HOME` on Linux, `%USERPROFILE%` on Windows. So one `nest.toml` works on both OSes, and you can commit it to git with the project.
* A relative folder is resolved from the folder of `nest.toml`.
* `"folder"` is the folder containing the package's `lib.tr`. If the package has `src/lib.tr`, `nest` writes the path to `src` itself.
* `tori` looks for `nest.toml` in the main file's folder and one level up: `tori run src/main.tr` from the project root and `tori run main.tr` from `src/` find the same file.
* **Dependencies of dependencies.** A package may have its own `nest.toml`. The compiler reads it too: that's how the `math` package pulls in its `vec`. When names collide, the one closer to the project wins, so your own copy of `vec` (`--local`) also replaces `vec` inside `math`. `nest install math` downloads `math`'s dependencies too.
* Other sections (`[package]` and so on) are skipped by the compiler.

## Where things live

| Folder | What's there |
| :--- | :--- |
| `~/.tori/index` | a copy of the package index (a git clone) |
| `~/.tori/packs/name` | a downloaded package: `nest.toml` points here |
| `~/.tori/git/name` | a git clone of a package that has its own repository (see below) |
| `project/name` | a local copy of a package after `--local` |

On Windows `~` is `%USERPROFILE%`, e.g. `C:\Users\name\.tori\packs\math`.

## The package index

The index is the git repository [torilang/tori-index](https://github.com/torilang/tori-index). Another index (a mirror, your company's own) is set with the `NEST_INDEX` variable: any address `git clone` understands will do, a local folder included.

The index has a folder per package, named after it. It holds `pack.toml` and the code itself:

```text
tori-index/
  math/
    pack.toml
    nest.toml        # if the package has dependencies
    src/
      lib.tr         # use math
      trig.tr        # use math/trig
  vec/
    pack.toml
    lib.tr
```

```toml
[package]
name = "math"
author = "torilang"
version = "0.1.0"
description = "squares, roots and trigonometry"
```

* The folder name is the package name, the one used in `use`: Latin letters, digits and `_`, not starting with a digit.
* `pack.toml` is laid out like `nest.toml`: a `[package]` section, `key = "value"` lines. `nest` reads `author`, `version` and `git`; the other fields are for humans.
* `lib.tr` sits in the folder root or in `src/`.
* The version used for updates is the folder's content: a package counts as changed when any of its files changes in the index.

Right now the index has `math` (integer math) and `shoji` (user interfaces: windows, widgets, fonts, PNG, scaling, input in any language; [documentation](https://github.com/torilang/tori-index/blob/main/shoji/docs/README.md)).

### A package in its own repository

If the code lives in a separate repository, the index keeps only a `pack.toml` with a `git` line:

```toml
[package]
name = "ext"
author = "someone"
git = "https://github.com/someone/tori-ext"
```

Then `nest` clones that repository into `~/.tori/git/ext` and copies the code into `~/.tori/packs/ext` (without `.git`), putting the `pack.toml` from the index next to it. An update is a new commit on the default branch.

### Publishing a package

1. Make the package: `lib.tr` (or `src/lib.tr`) with `pub` declarations, and, if it has dependencies, a `nest.toml` with `[deps]`.
2. Fork [tori-index](https://github.com/torilang/tori-index) and add a `name/` folder with `pack.toml` and the code (or just a `pack.toml` with `git`).
3. Open a pull request. Once it's merged, the package is available to everyone through `nest install name`.

## Building `nest`

Ready `nest` and `nest.exe` binaries are on the [nest releases page](https://github.com/torilang/nest/releases). To build from source:

```bash
git clone https://github.com/torilang/nest
cd nest
tori bld nest.tr                  # nest (Linux)
tori bld nest.tr --os=win         # nest.exe
```

Put `nest` next to `tori` somewhere on your `PATH`.

## Messages

| Message | What to do |
| :--- | :--- |
| nest: git not found — install it (https://git-scm.com) and try again | install git |
| nest: no package 'name' in the index | check the name; a fresh index is fetched on every `install` |
| nest: couldn't update … (no connection?) — using the earlier download | not an error: work continues with the earlier download |
| nest: no nest.toml here — this is not a project folder | go to the project folder or run `nest new` |
| nest: a package name is Latin letters, digits and _, not starting with a digit | a package name is written like a name in `use` |
| nest: folder name/ already exists in the project — it's your copy, leaving it alone | not an error: a local copy is never overwritten |
| nest: name — no folder … (local package …) | after a `git clone` of the project there's no local copy: `nest install name --local` |
