#!/usr/bin/env python3
"""Turns bench/programs.dsl into the same programs in Tori, Rust and C++.

    python3 bench/gen.py            # -> bench/programs/<name>.tr / .rs / .cpp

Each program uses only i64 values and i64 arrays, so the three versions are
line-for-line the same algorithm. C++ includes only <cstdio> (for printf),
Rust uses only println!, Tori uses say. No other dependencies.
"""
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "programs"


def parse(text):
    """-> (libs, programs): name -> list of lines (indentation stripped)."""
    libs, progs, cur = {}, {}, None
    for raw in text.split("\n"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^(lib|program)\s+(\w+)$", line)
        if m:
            cur = []
            (libs if m.group(1) == "lib" else progs)[m.group(2)] = cur
            continue
        cur.append(line)
    return libs, progs


def split_args(s):
    out, depth, start = [], 0, 0
    for i, ch in enumerate(s):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif ch == "," and depth == 0:
            out.append(s[start:i].strip())
            start = i + 1
    if s[start:].strip():
        out.append(s[start:].strip())
    return out


class Lang:
    ext = ""

    def __init__(self):
        self.out, self.depth, self.arrays = [], 0, set()

    def emit(self, s):
        self.out.append("    " * self.depth + s)

    def expr(self, e):
        e = re.sub(r"@(\w+)", lambda m: self.ref(m.group(1)), e)
        return self.index(e)

    def index(self, e):
        return e

    def stmt(self, line):
        w = line.split(None, 1)
        kw, rest = w[0], (w[1] if len(w) > 1 else "")
        if kw == "fn":
            self.fn(rest)
        elif kw in ("var", "let"):
            name, val = [x.strip() for x in rest.split("=", 1)]
            self.var(kw == "var", name, self.expr(val))
        elif kw == "arr":
            name, size = rest.split()
            self.arr(name, size)
        elif kw == "set":
            lhs, val = [x.strip() for x in rest.split("=", 1)]
            self.assign(self.expr(lhs), self.expr(val))
        elif kw == "call":
            self.call(self.expr(rest))
        elif kw == "return":
            self.ret(self.expr(rest) if rest else "")
        elif kw in ("break", "continue"):
            self.simple(kw)
        elif kw == "if":
            self.if_(self.expr(rest))
        elif kw == "elif":
            self.depth -= 1
            self.elif_(self.expr(rest))
        elif kw == "else":
            self.depth -= 1
            self.else_()
        elif kw == "while":
            self.while_(self.expr(rest))
        elif kw == "for":
            name, rng = rest.split(None, 1)
            a, b = [x.strip() for x in rng.split("..")]
            self.for_(name, self.expr(a), self.expr(b))
        elif kw == "end":
            self.depth -= 1
            self.emit("}")
            return
        elif kw == "print":
            parts = [x.strip() for x in rest.split("$")]
            self.print_(parts[0], [self.expr(p) for p in parts[1:]])
        else:
            raise SyntaxError(line)
        if kw in ("fn", "if", "elif", "else", "while", "for"):
            self.depth += 1

    def fn_sig(self, rest):
        m = re.match(r"^(\w+)(?:\((.*)\))?\s*(->\s*int)?$", rest)
        name, params, ret = m.group(1), m.group(2) or "", bool(m.group(3))
        ps = [(p[1:], True) if p.startswith("@") else (p, False) for p in split_args(params)]
        return name, ps, ret

    def render(self, lines):
        self.prologue(lines)
        for ln in lines:
            self.stmt(ln)
        self.epilogue()
        return "\n".join(self.out) + "\n"

    def prologue(self, lines):
        pass

    def epilogue(self):
        pass


class Tori(Lang):
    ext = "tr"

    def ref(self, name):
        return f"&{name}[0]"

    def fn(self, rest):
        name, ps, ret = self.fn_sig(rest)
        args = ", ".join(f"{p}: *i64" if arr else f"{p}: i64" for p, arr in ps)
        self.emit(f"fn {name}({args})" + (" -> i64" if ret else "") + " {")

    def var(self, mut, name, val):
        self.emit(f"var {name} = {val}" if mut else f"{name} := {val}")

    def arr(self, name, size):
        self.emit(f"var {name}: [{size}]i64")

    def assign(self, lhs, val):
        self.emit(f"{lhs} = {val}")

    def call(self, e):
        self.emit(e)

    def ret(self, e):
        self.emit(f"return {e}".rstrip())

    def simple(self, kw):
        self.emit(kw)

    def if_(self, c):
        self.emit(f"if {c} {{")

    def elif_(self, c):
        self.emit(f"}} else if {c} {{")

    def else_(self):
        self.emit("} else {")

    def while_(self, c):
        self.emit(f"for {c} {{")

    def for_(self, i, a, b):
        self.emit(f"for {i} in {a}..{b} {{")

    def print_(self, label, vals):
        args = [label] + [x for v in vals for x in ('" "', v)]
        self.emit(f"say({', '.join(args)})")


class Rust(Lang):
    ext = "rs"

    def prologue(self, lines):
        self.emit("#![allow(warnings)]")

    def ref(self, name):
        return f"&mut {name}[..]"

    def index(self, e):
        # a[expr] -> a[(expr) as usize]; slices `[..]` stay as they are
        out, i = [], 0
        while i < len(e):
            ch = e[i]
            if ch == "[" and i > 0 and (e[i - 1].isalnum() or e[i - 1] == "_"):
                depth, j = 1, i + 1
                while depth:
                    depth += {"[": 1, "]": -1}.get(e[j], 0)
                    j += 1
                inner = e[i + 1:j - 1]
                out.append("[..]" if inner == ".." else f"[({self.index(inner)}) as usize]")
                i = j
                continue
            out.append(ch)
            i += 1
        return "".join(out)

    def fn(self, rest):
        name, ps, ret = self.fn_sig(rest)
        args = ", ".join(f"{p}: &mut [i64]" if arr else f"{p}: i64" for p, arr in ps)
        self.emit(f"fn {name}({args})" + (" -> i64" if ret else "") + " {")

    def var(self, mut, name, val):
        self.emit(f"let {'mut ' if mut else ''}{name}: i64 = {val};")

    def arr(self, name, size):
        self.emit(f"let mut {name} = [0i64; {size}];")

    def assign(self, lhs, val):
        self.emit(f"{lhs} = {val};")

    def call(self, e):
        self.emit(f"{e};")

    def ret(self, e):
        self.emit(f"return {e};".replace("return ;", "return;"))

    def simple(self, kw):
        self.emit(f"{kw};")

    def if_(self, c):
        self.emit(f"if {c} {{")

    def elif_(self, c):
        self.emit(f"}} else if {c} {{")

    def else_(self):
        self.emit("} else {")

    def while_(self, c):
        self.emit(f"while {c} {{")

    def for_(self, i, a, b):
        self.emit(f"for {i} in ({a}) as i64..({b}) as i64 {{")

    def print_(self, label, vals):
        fmt = " ".join(["{}"] * (len(vals) + 1))
        self.emit(f'println!("{fmt}", {", ".join([label] + vals)});')


class Cpp(Lang):
    ext = "cpp"

    def prologue(self, lines):
        self.emit("#include <cstdio>")
        self.emit("typedef long long i64;")
        protos = []
        for ln in lines:
            if ln.startswith("fn ") and not re.match(r"^fn main\b", ln):
                protos.append(self.sig(ln[3:]) + ";")
        if protos:
            self.emit("")
            for p in protos:
                self.emit(p)
        self.emit("")

    def ref(self, name):
        return name

    def sig(self, rest):
        name, ps, ret = self.fn_sig(rest)
        args = ", ".join(f"i64* {p}" if arr else f"i64 {p}" for p, arr in ps)
        return f"{'i64' if ret else 'void'} {name}({args})"

    def fn(self, rest):
        if re.match(r"^main\b", rest):
            self.emit("int main() {")
        else:
            self.emit(self.sig(rest) + " {")

    def var(self, mut, name, val):
        self.emit(f"{'' if mut else 'const '}i64 {name} = {val};")

    def arr(self, name, size):
        self.emit(f"i64 {name}[{size}] = {{0}};")

    def assign(self, lhs, val):
        self.emit(f"{lhs} = {val};")

    def call(self, e):
        self.emit(f"{e};")

    def ret(self, e):
        self.emit(f"return {e};".replace("return ;", "return;"))

    def simple(self, kw):
        self.emit(f"{kw};")

    def if_(self, c):
        self.emit(f"if ({c}) {{")

    def elif_(self, c):
        self.emit(f"}} else if ({c}) {{")

    def else_(self):
        self.emit("} else {")

    def while_(self, c):
        self.emit(f"while ({c}) {{")

    def for_(self, i, a, b):
        self.emit(f"for (i64 {i} = {a}; {i} < {b}; {i}++) {{")

    def print_(self, label, vals):
        fmt = " ".join(["%s"] + ["%lld"] * len(vals))
        self.emit(f'printf("{fmt}\\n", {", ".join([label] + vals)});')


def main():
    libs, progs = parse((HERE / "programs.dsl").read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    for name, lines in progs.items():
        full = []
        for ln in lines:
            if ln.startswith("use "):
                full += libs[ln.split()[1]]
            else:
                full.append(ln)
        for cls in (Tori, Rust, Cpp):
            (OUT / f"{name}.{cls.ext}").write_text(cls().render(full), encoding="utf-8")
    print(f"gen: {len(progs)} programs x 3 languages -> {OUT}")


if __name__ == "__main__":
    main()
