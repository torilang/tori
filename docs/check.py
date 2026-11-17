#!/usr/bin/env python3
"""Checks the Tori documentation examples with the real compiler.

    python3 docs/check.py            # every .md in docs/
    python3 docs/check.py 03-control.md
    TORI=/path/to/tori python3 docs/check.py

Markup rules in .md files:
  * Every ```tori block must compile (`tori chk` -> "tori: ok").
    A block without fn main is wrapped automatically: top-level declarations
    (fn struct enum const var) get an empty fn main() appended, statements are wrapped in fn main() { ... }.
  * If a ```tori block is followed (after blank lines) by a ```text block,
    that is the expected output of `tori run` (stdout + stderr). Compile errors are checked this way too.
  * <!-- input: line1\\nline2 --> between them — what to type into the terminal.
    The program runs in a pseudo-terminal (pty). The next line is fed when the program
    waits for input (blocks in read(0)). When the input lines run out, EOF (Ctrl-D) is sent.
    So ```text holds exactly what the terminal shows, including the echo of typed lines.
  * <!-- args: one two --> — command-line arguments for `tori run t.tr one two`
    (the program runs from a temp folder as t.tr, which is its argv[0]).
  * The line "tori: built in 0.36 ms" that `tori run` prints to stderr before the program's
    output is removed from the output: the time differs every run.
  * <!-- skip --> before a ```tori block — don't check it (a deliberately incomplete fragment).

Links are checked too: [text](file.md#anchor) must point to an existing file,
and the anchor to a heading in it (anchors are computed the way GitHub does).
"""
import os
import pathlib
import pty
import re
import select
import signal
import subprocess
import sys
import tempfile
import time

DOCS = pathlib.Path(__file__).resolve().parent
TORI = os.environ.get("TORI", str(DOCS.parent / "tori"))
FENCE = re.compile(r"^(\s*)```(\w*)\s*$")
MARK = re.compile(r"^\s*<!--\s*(input|args|skip)\s*:?\s*(.*?)\s*-->\s*$")
TOPDECL = re.compile(r"^(fn|struct|enum|const|var) ")
TIMING = re.compile(r"\Atori: built in \d+\.\d\d ms\n")   # build time from `tori run`


def items(text):
    """Code blocks and markers: (kind, start_line, end_line, lang/value, body)."""
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = FENCE.match(lines[i])
        if m:
            ind, lang, j, body = m.group(1), m.group(2), i + 1, []
            while j < len(lines) and lines[j].strip() != "```":
                ln = lines[j]
                body.append(ln[len(ind):] if ln.startswith(ind) else ln.lstrip())
                j += 1
            out.append(("code", i, j, lang, "\n".join(body)))
            i = j + 1
            continue
        mk = MARK.match(lines[i])
        if mk:
            out.append(("mark", i, i, mk.group(1), mk.group(2)))
        elif lines[i].strip():
            out.append(("text", i, i, "", ""))
        i += 1
    return out


def program(src):
    if re.search(r"^fn main\b", src, re.M):
        return src
    if any(TOPDECL.match(ln) for ln in src.split("\n")):
        return src + "\nfn main() {\n}\n"
    return "fn main() {\n" + src + "\n}\n"


def write_src(src, tmp):
    path = os.path.join(tmp, "t.tr")
    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    return path


def chk(src, tmp):
    r = subprocess.run([TORI, "chk", write_src(src, tmp)], stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, cwd=tmp, timeout=20)
    return r.stdout.decode("utf-8", "replace")


def waits_stdin(pid):
    """Is the process blocked in read(0, ...)? (/proc/PID/syscall: call number 0 = read, first argument — fd)"""
    try:
        with open(f"/proc/{pid}/syscall") as f:
            parts = f.read().split()
        return len(parts) > 1 and parts[0] == "0" and int(parts[1], 16) == 0
    except (OSError, ValueError):
        return False


def run_tty(src, lines, args, tmp):
    """`tori run` in a pseudo-terminal: output together with the echo of typed lines, as a human sees it."""
    write_src(src, tmp)
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(tmp)
        os.execv(TORI, [TORI, "run", "t.tr"] + args)
    out, todo, deadline = b"", list(lines), time.time() + 20
    while time.time() < deadline:
        r, _, _ = select.select([fd], [], [], 0.03)
        if r:
            try:
                data = os.read(fd, 65536)
            except OSError:               # EIO: the program has exited
                break
            if not data:
                break
            out += data
            continue
        if waits_stdin(pid):              # output went quiet and the program waits for input
            os.write(fd, (todo.pop(0) + "\n").encode() if todo else b"\x04")
    else:
        os.kill(pid, signal.SIGKILL)
        out += "\n[timeout]\n".encode()
    os.close(fd)
    os.waitpid(pid, 0)
    text = out.decode("utf-8", "replace").replace("\r\n", "\n")
    return TIMING.sub("", text, count=1)


def check_file(md, tmp):
    its = items(md.read_text(encoding="utf-8"))
    ok = bad = 0
    for n, it in enumerate(its):
        kind, start, end, lang, body = it
        if kind != "code" or lang != "tori":
            continue
        if n > 0 and its[n - 1][0] == "mark" and its[n - 1][3] == "skip":
            continue
        where = f"{md.name}:{start + 1}"
        src = program(body)
        # expected output: the next ```text block, only markers in between
        stdin, args, expect = "", [], None
        for nxt in its[n + 1:]:
            if nxt[0] == "mark" and nxt[3] == "input":
                stdin = nxt[4].replace("\\n", "\n")
                continue
            if nxt[0] == "mark" and nxt[3] == "args":
                args = nxt[4].split()
                continue
            if nxt[0] == "code" and nxt[3] == "text":
                expect = nxt[4] + "\n"
            break
        if expect is None:
            got = chk(src, tmp)
            if got.strip() == "tori: ok":
                ok += 1
            else:
                bad += 1
                print(f"FAIL {where}: does not compile\n{got}")
            continue
        got = run_tty(src, stdin.split("\n") if stdin else [], args, tmp)
        if got == expect:
            ok += 1
        else:
            bad += 1
            print(f"FAIL {where}: output differs\n--- expected:\n{expect}--- got:\n{got}---")
    return ok, bad


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def slug(heading):
    """A heading anchor, the way GitHub builds it."""
    h = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return h.replace(" ", "-")


def anchors(md):
    seen, out, in_code = {}, set(), False
    for ln in md.read_text(encoding="utf-8").split("\n"):
        if FENCE.match(ln):
            in_code = not in_code
            continue
        m = re.match(r"^#{1,6}\s+(.*)$", ln)
        if m and not in_code:
            s = slug(m.group(1))
            n = seen.get(s, 0)
            seen[s] = n + 1
            out.add(s if n == 0 else f"{s}-{n}")
    return out


def check_links(md):
    bad, in_code = 0, False
    for i, ln in enumerate(md.read_text(encoding="utf-8").split("\n"), 1):
        if FENCE.match(ln):
            in_code = not in_code
            continue
        if in_code:
            continue
        for target in LINK.findall(ln):
            if re.match(r"^[a-z]+:", target):          # http:, mailto: — not ours
                continue
            path, _, anchor = target.partition("#")
            dest = (md.parent / path).resolve() if path else md
            if not dest.exists():
                bad += 1
                print(f"FAIL {md.name}:{i}: no file {target}")
            elif anchor and dest.suffix == ".md" and anchor not in anchors(dest):
                bad += 1
                print(f"FAIL {md.name}:{i}: no heading #{anchor} in {dest.name}")
    return bad


def main():
    names = sys.argv[1:] or sorted(p.name for p in DOCS.glob("*.md"))
    tot_ok = tot_bad = links_bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for name in names:
            ok, bad = check_file(DOCS / name, tmp)
            lb = check_links(DOCS / name)
            tot_ok += ok
            tot_bad += bad
            links_bad += lb
            print(f"{'ok  ' if bad + lb == 0 else 'FAIL'} {name}: examples {ok + bad}, failed {bad}"
                  + (f", broken links {lb}" if lb else ""))
    print(f"total: {tot_ok} ok, {tot_bad} failed, broken links {links_bad}")
    sys.exit(1 if tot_bad or links_bad else 0)


if __name__ == "__main__":
    main()
