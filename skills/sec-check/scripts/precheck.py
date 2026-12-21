#!/usr/bin/env python3
# wnstack:ignore-file  (this file holds the patterns it scans for)
"""wnstack security pre-pass: regex leads on added lines. No network, no tokens.

  precheck.py diff [worktree|staged|branch|commit <sha>|range <a..b>|since <rev>]
  precheck.py hook-edit     PostToolUse on Edit|MultiEdit|Write|NotebookEdit (hook JSON on stdin)
  precheck.py hook-commit   PostToolUse on Bash after `git commit` (hook JSON on stdin)

Env: WNSTACK_SEC=off silences both hooks; WNSTACK_SEC_COMMIT=off silences the commit note.
A line containing `wnstack:ignore` is skipped. A file with `wnstack:ignore-file` in its first 5000 characters is skipped.
Hits are leads for a reviewer, not findings.
"""
import json
import os
import re
import shlex
import subprocess
import sys
import time

PY = (".py", ".ipynb")
JS = (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte")
YAML = (".yml", ".yaml")

# (id, category, pattern, extensions or None). A named group `v` is the part to redact.
SECRETS = [
    ("aws-access-key", r"\b(?P<v>(?:AKIA|ASIA)[0-9A-Z]{16})\b", None),
    ("private-key", r"(?P<v>-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----)", None),
    ("github-token", r"\b(?P<v>gh[pousr]_[A-Za-z0-9]{36,})", None),
    ("slack-token", r"\b(?P<v>xox[abprs]-[A-Za-z0-9-]{10,})", None),
    ("stripe-live-key", r"\b(?P<v>[sr]k_live_[A-Za-z0-9]{20,})", None),
    ("anthropic-key", r"\b(?P<v>sk-ant-[A-Za-z0-9_-]{20,})", None),
    ("openai-key", r"\b(?P<v>sk-(?:proj-)?[A-Za-z0-9_-]{32,})", None),
    ("google-api-key", r"\b(?P<v>AIza[0-9A-Za-z_-]{35})", None),
    ("jwt", r"\b(?P<v>eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})", None),
    ("hardcoded-credential",
     r"""(?i)(?<![a-z0-9])(?:pass(?:word|wd)?|secret|api[_-]?key|access[_-]?key|auth[_-]?token|client[_-]?secret|private[_-]?key)(?![a-z0-9])["']?\s*[:=]\s*["'](?P<v>[^"'\s]{8,})["']""",
     None),
]

SINKS = [
    ("code-injection", "py-eval-exec", r"(?<![\w.])(?:eval|exec)\s*\(", PY),
    ("command-injection", "py-shell-true", r"\bshell\s*=\s*True\b", PY),
    ("command-injection", "py-os-system", r"\bos\.(?:system|popen)\s*\(", PY),
    ("deserialization", "py-pickle", r"\b(?:pickle|cPickle|dill|marshal|shelve)\.(?:loads?|open)\s*\(", PY),
    ("deserialization", "py-yaml-load", r"\byaml\.(?:load|load_all|unsafe_load)\s*\((?![^)]*SafeLoader)", PY),
    ("code-injection", "js-eval", r"(?<![\w.])eval\s*\(|\bnew\s+Function\s*\(", JS),
    ("command-injection", "js-child-process", r"(?<![\w.])(?:exec|execSync)\s*\(|\bshell\s*:\s*true\b", JS),
    ("xss", "raw-html",
     r"dangerouslySetInnerHTML|\.(?:innerHTML|outerHTML)\s*=[^=]|\binsertAdjacentHTML\s*\(|\bdocument\.write\s*\(|\bv-html\b|\{@html\b|\|\s*safe\b|\bmark_safe\s*\(|\bMarkup\s*\(",
     None),
    ("sql-injection", "sql-string-build",
     r"""(?i)\b(?:execute|executemany|query|raw|exec_driver_sql|prepare)\s*\(\s*(?:f["']|["'][^"']*["']\s*(?:%|\+|\.format\b))""",
     None),
    ("sql-injection", "sql-interpolation",
     r"""(?i)(?:\bf["']|`)\s*(?:select|insert|update|delete|with)\s[^"'`]*(?:\{|\$\{)""",
     None),
    ("sql-injection", "sql-concat", r"""(?i)["'`]\s*(?:select|insert\s+into|update|delete\s+from)\s[^"'`]*["'`]\s*\+\s*\w""", None),
    ("command-injection", "go-shell", r"""exec\.Command(?:Context)?\([^)]*"(?:sh|bash)"\s*,\s*"-c\"""", (".go",)),
    ("supply-chain", "curl-pipe-shell", r"\b(?:curl|wget)\b[^|\n]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b", None),
    ("crypto", "tls-verify-off",
     r"\bverify\s*=\s*False\b|rejectUnauthorized\s*:\s*false|InsecureSkipVerify\s*:\s*true|NODE_TLS_REJECT_UNAUTHORIZED|CURLOPT_SSL_VERIFYPEER\s*,\s*(?:0|false)|\bcurl\b[^\n]*\s(?:-k|--insecure)\b",
     None),
    ("crypto", "weak-hash",
     r"""\bhashlib\.(?:md5|sha1)\s*\(|createHash\(\s*['"](?:md5|sha1)['"]|MessageDigest\.getInstance\(\s*"(?:MD5|SHA-?1)"|\bDigestUtils\.(?:md5|sha1)""",
     None),
    ("crypto", "weak-random",
     r"(?i)(?:token|secret|nonce|salt|otp|passw|session|csrf|reset).{0,60}(?:Math\.random\(|\brandom\.(?:random|randint|choice|getrandbits)\(|\brand\.Intn?\()"
     r"|(?:Math\.random\(|\brandom\.(?:random|randint|choice|getrandbits)\().{0,60}(?:token|secret|nonce|salt|otp|passw|session|csrf)",
     None),
    ("web-config", "cors-wildcard",
     r"""Access-Control-Allow-Origin['"]?\s*[:,]\s*['"]\*|\borigins?\s*:\s*['"]\*['"]|allow_origins\s*=\s*\[\s*['"]\*""",
     None),
    ("auth", "jwt-no-verify",
     r"""(?i)verify_signature['"]?\s*:\s*False|algorithms?\s*[=:]\s*\[?\s*['"]none['"]|\bjwt\.decode\([^)]*verify\s*=\s*False|ignoreExpiration\s*:\s*true""",
     None),
    ("permissions", "world-writable", r"\bchmod\s+(?:-R\s+)?0?777\b|\b0o777\b|\bos\.chmod\([^)]*0o?777", None),
    ("config", "debug-on", r"^\s*DEBUG\s*=\s*True\b|\bapp\.run\([^)]*debug\s*=\s*True", None),
    ("ci", "gha-pull-request-target", r"\bpull_request_target\b", YAML),
    ("ci", "gha-untrusted-expression",
     r"\$\{\{\s*github\.(?:event\.(?:issue|pull_request|comment|review|review_comment|head_commit|commits|pages|discussion)|head_ref)\b[^}]*\}\}",
     YAML),
    ("infra", "open-to-world",
     r"""0\.0\.0\.0/0|::/0|"Action"\s*:\s*"\*"|"Principal"\s*:\s*"\*"|\bacl\s*=\s*"public-read""",
     None),
]

SECRET_RULES = [(i, re.compile(p), e) for i, p, e in SECRETS]
SINK_RULES = [(c, i, re.compile(p), e) for c, i, p, e in SINKS]

PLACEHOLDER = re.compile(
    r"(?i)example|sample|dummy|placeholder|changeme|change_me|your[_-]|xxx|\*\*\*|<[^>]*>|\$\{|\{\{|%\(|"
    r"process\.env|os\.environ|getenv|test|fake|redacted|todo|secret_?here|\.\.\.")
DOC_OR_TEST = re.compile(
    r"(?i)(^|/)(tests?|__tests__|specs?|fixtures?|examples?|docs?|testdata|mocks?)/"
    r"|(_test|\.test|\.spec|_spec)\.[a-z0-9]+$|(^|/)test_[^/]*$|\.(md|mdx|rst|txt|adoc)$")
SURFACE_NAME = re.compile(
    r"(?i)auth|login|logout|session|token|oauth|saml|jwt|passw|credential|crypto|cipher|secret|"
    r"permission|rbac|acl|policy|policies|admin|middleware|upload|webhook|payment|billing|checkout|"
    r"sql|migrat|serializ|parser|sanitiz|redirect|proxy|cors|csrf|cookie")
SURFACE_DEPS = re.compile(
    r"(^|/)(package\.json|package-lock\.json|pnpm-lock\.yaml|yarn\.lock|bun\.lockb?|requirements[^/]*\.txt|"
    r"pyproject\.toml|poetry\.lock|uv\.lock|Pipfile(\.lock)?|go\.(mod|sum)|Cargo\.(toml|lock)|Gemfile(\.lock)?|"
    r"composer\.(json|lock)|pom\.xml|build\.gradle(\.kts)?)$")
SURFACE_INFRA = re.compile(
    r"(^|/)\.github/workflows/|(^|/)\.gitlab-ci\.ya?ml$|(^|/)Dockerfile[^/]*$|(^|/)docker-compose[^/]*\.ya?ml$|"
    r"\.tf$|\.tfvars$|(^|/)(k8s|kubernetes|helm|charts|terraform|infra|deploy)/|nginx[^/]*\.conf$")
SURFACE_SECRET_FILE = re.compile(r"(^|/)\.env(\.[^/]*)?$|\.(pem|key|p12|pfx|jks|keystore)$")

MAX_FILE_BYTES = 1_000_000


def redact(text, start, end):
    value = text[start:end]
    return text[:start] + value[:4] + "…" + text[end:]


def scan_lines(path, lines):
    """lines: iterable of (lineno or None, text). Returns a list of hit dicts."""
    skip_sinks = bool(DOC_OR_TEST.search(path))
    ext = os.path.splitext(path)[1].lower()
    hits = []
    for lineno, text in lines:
        if "wnstack:ignore" in text or len(text) > 2000:
            continue
        # Every secret on the line is masked in `shown`, which is the only text any hit on this line prints.
        shown, secret_rule = text, None
        for rule_id, rx, exts in SECRET_RULES:
            if exts and ext not in exts:
                continue
            for m in reversed(list(rx.finditer(shown))):
                if rule_id == "hardcoded-credential" and PLACEHOLDER.search(m.group("v")):
                    continue
                shown = redact(shown, m.start("v"), m.end("v"))
                secret_rule = secret_rule or rule_id
        if secret_rule:
            hits.append({"path": path, "line": lineno, "category": "secret", "rule": secret_rule,
                         "snippet": shown.strip()})
        if skip_sinks:
            continue
        for category, rule_id, rx, exts in SINK_RULES:
            if exts and ext not in exts:
                continue
            if rx.search(text):
                hits.append({"path": path, "line": lineno, "category": category, "rule": rule_id,
                             "snippet": shown.strip()})
    return hits


def surface_reason(path):
    if SURFACE_SECRET_FILE.search(path):
        return "secrets file"
    if SURFACE_INFRA.search(path):
        return "ci/infra"
    if SURFACE_DEPS.search(path):
        return "dependencies"
    if DOC_OR_TEST.search(path):
        return None
    m = SURFACE_NAME.search(path)
    return f"name: {m.group(0).lower()}" if m else None


def git(args, cwd):
    return subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=cwd,
                          capture_output=True, text=True, errors="replace")


def parse_diff(text):
    """Added lines per file from a unified diff with -U0: {path: [(lineno, text), ...]}."""
    files, path, lineno, in_header = {}, None, 0, False
    for line in text.splitlines():
        if line.startswith("diff --git "):
            in_header, path = True, None
        elif in_header and line.startswith("+++ "):
            p = line[4:].strip().strip('"')
            path = None if p == "/dev/null" else (p[2:] if p.startswith("b/") else p)
            if path is not None:
                files.setdefault(path, [])
        elif line.startswith("@@"):
            in_header = False
            m = re.match(r"@@ -\S+ \+(\d+)", line)
            lineno = int(m.group(1)) if m else 0
        elif not in_header and path is not None:
            if line.startswith("+"):
                files[path].append((lineno, line[1:]))
                lineno += 1
            elif line.startswith(" "):
                lineno += 1
    return files


def read_text(abspath):
    try:
        if os.path.getsize(abspath) > MAX_FILE_BYTES:
            return None
        with open(abspath, "rb") as f:
            data = f.read()
    except OSError:
        return None
    if b"\0" in data[:8192]:
        return None
    return data.decode("utf-8", errors="replace")


def file_head(root, rev, path):
    """Start of a file as the scope sees it. rev None: the working tree; "": the index; else a commit."""
    if rev is None:
        return (read_text(os.path.join(root, path)) or "")[:5000]
    r = git(["show", f"{rev}:{path}"], root)
    return r.stdout[:5000] if r.returncode == 0 else ""


def default_branch(cwd):
    r = git(["symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD"], cwd)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    for name in ("main", "master", "origin/main", "origin/master"):
        if git(["rev-parse", "--verify", "-q", name], cwd).returncode == 0:
            return name
    return None


def resolve_scope(argv, cwd):
    """Returns (description, shown diff command, git args for patch, git args for names, include untracked,
    rev whose files the diff ends at: see file_head)."""
    kind = argv[0] if argv else "worktree"
    has_head = git(["rev-parse", "--verify", "-q", "HEAD"], cwd).returncode == 0
    if kind == "worktree":
        base = ["HEAD"] if has_head else ["--cached"]
        return ("worktree (uncommitted + untracked)", "git diff " + " ".join(base),
                ["diff", *base], ["diff", "--name-only", *base], True, None)
    if kind == "staged":
        return ("staged", "git diff --cached", ["diff", "--cached"], ["diff", "--name-only", "--cached"], False, "")
    if kind == "branch":
        target = default_branch(cwd)
        if not target:
            raise SystemExit("precheck: no default branch found (tried origin/HEAD, main, master)")
        base = git(["merge-base", "HEAD", target], cwd).stdout.strip()
        if not base:
            raise SystemExit(f"precheck: no merge base between HEAD and {target}")
        return (f"branch (since merge-base with {target})", f"git diff {base[:12]} HEAD",
                ["diff", base, "HEAD"], ["diff", "--name-only", base, "HEAD"], False, "HEAD")
    if kind == "commit" and len(argv) > 1:
        sha = argv[1]
        # A merge's default combined diff (`diff --cc`) is not parsed; show it against its first parent.
        show = ["show", "--format=", "-m", "--first-parent"]
        return (f"commit {sha}", f"git show -m --first-parent {sha}",
                [*show, sha], [*show, "--name-only", sha], False, sha)
    if kind == "range" and len(argv) > 1:
        rng = argv[1]
        end = (rng.split("..", 1)[1].lstrip(".") or "HEAD") if ".." in rng else None
        return (f"range {rng}", f"git diff {rng}", ["diff", rng], ["diff", "--name-only", rng], False, end)
    if kind == "since" and len(argv) > 1:
        rev = argv[1]
        return (f"since {rev} (working tree + untracked)", f"git diff {rev}",
                ["diff", rev], ["diff", "--name-only", rev], True, None)
    raise SystemExit("usage: precheck.py diff [worktree|staged|branch|commit <sha>|range <a..b>|since <rev>]")


def scan_scope(argv, cwd):
    top = git(["rev-parse", "--show-toplevel"], cwd)
    if top.returncode != 0:
        raise SystemExit("precheck: not inside a git repository")
    root = top.stdout.strip()
    desc, shown, patch_args, name_args, untracked_too, end_rev = resolve_scope(argv, root)
    patch = git([*patch_args, "-U0", "--no-color", "--no-ext-diff"], root)
    if patch.returncode != 0:
        raise SystemExit("precheck: " + (patch.stderr.strip() or "git diff failed"))
    added = parse_diff(patch.stdout)
    changed = [p for p in git(name_args, root).stdout.splitlines() if p.strip()]
    untracked = []
    if untracked_too:
        untracked = [p for p in git(["ls-files", "--others", "--exclude-standard"], root).stdout.splitlines() if p]
        for p in untracked:
            text = read_text(os.path.join(root, p))
            if text is not None:
                added[p] = list(enumerate(text.splitlines(), 1))

    hits, surface = [], []
    for p in sorted(set(changed) | set(untracked)):
        reason = surface_reason(p)
        if reason:
            surface.append((p, reason))
    for p, lines in sorted(added.items()):
        found = scan_lines(p, lines)  # read the file head only when needed: one git call per file with hits
        if found and "wnstack:ignore-file" not in file_head(root, None if p in untracked else end_rev, p):
            hits.extend(found)
    return {
        "root": root, "scope": desc, "diff_command": shown, "changed": changed, "untracked": untracked,
        "added_lines": sum(len(v) for v in added.values()), "surface": surface, "hits": hits,
    }


def format_hit(h):
    where = f"{h['path']}:{h['line']}" if h.get("line") else h["path"]
    snippet = h["snippet"] if len(h["snippet"]) <= 160 else h["snippet"][:157] + "..."
    return f"{where} [{h['category']}] {h['rule']}: {snippet}"


def cmd_diff(argv):
    r = scan_scope(argv, os.getcwd())
    out = [
        f"scope: {r['scope']}",
        f"diff: {r['diff_command']}" + (" (plus untracked files)" if r["untracked"] else ""),
        f"files: {len(r['changed'])} changed, {len(r['untracked'])} untracked, +{r['added_lines']} lines",
    ]
    if r["untracked"]:
        out.append("untracked:")
        out += [f"  {p}" for p in r["untracked"][:50]]
    out.append("surface:" if r["surface"] else "surface: none")
    out += [f"  {p} — {why}" for p, why in r["surface"]]
    out.append("hits:" if r["hits"] else "hits: none")
    out += ["  " + format_hit(h) for h in r["hits"][:60]]
    if len(r["hits"]) > 60:
        out.append(f"  ... {len(r['hits']) - 60} more")
    print("\n".join(out))


def emit_context(event, text):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))


def disabled(var):
    return os.environ.get(var, "").strip().lower() in ("off", "0", "false", "no")


def cmd_hook_edit():
    if disabled("WNSTACK_SEC"):
        return
    data = json.load(sys.stdin)
    tool, ti = data.get("tool_name"), data.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path") or ""
    if not path:
        return
    if tool == "Write":
        chunks = [ti.get("content") or ""]
    elif tool == "Edit":
        chunks = [ti.get("new_string") or ""]
    elif tool == "MultiEdit":
        chunks = [e.get("new_string") or "" for e in ti.get("edits") or []]
    elif tool == "NotebookEdit":
        chunks = [ti.get("new_source") or ""]
    else:
        return
    current = read_text(path) or ""
    if "wnstack:ignore-file" in current[:5000]:
        return
    lines = []
    for chunk in chunks:
        idx = current.find(chunk) if chunk else -1
        first = current.count("\n", 0, idx) + 1 if idx >= 0 else None
        for n, text in enumerate(chunk.splitlines()):
            lines.append((first + n if first else None, text))
    cwd = data.get("cwd") or os.getcwd()
    shown = os.path.relpath(path, cwd) if os.path.isabs(path) and path.startswith(cwd + os.sep) else path
    hits = scan_lines(shown, lines)
    if not hits:
        return
    body = "\n".join("  " + format_hit(h) for h in hits[:10])
    secret = any(h["category"] == "secret" for h in hits)
    emit_context("PostToolUse", (
        f"wnstack sec: {len(hits)} possible issue(s) in the text you just wrote:\n{body}\n"
        "Fix each one. If one is safe, say why in one sentence and add a `wnstack:ignore` comment to that line."
        + (" Never repeat a secret value; if it was real, tell the user to rotate it." if secret else "")))


def cmd_hook_commit():
    if disabled("WNSTACK_SEC") or disabled("WNSTACK_SEC_COMMIT"):
        return
    data = json.load(sys.stdin)
    command = (data.get("tool_input") or {}).get("command") or ""
    # Only global options may sit between `git` and `commit`, so `git merge --no-commit` does not count.
    m = re.search(r"""\bgit((?:\s+(?:-[Cc]\s+(?:"[^"]*"|'[^']*'|\S+)|--?[\w-]+(?:=\S+)?))*)\s+commit(?=\s|$)""", command)
    if not m:
        return
    cwd = data.get("cwd") or os.getcwd()
    try:
        opts = shlex.split(m.group(1))
    except ValueError:
        opts = []
    for flag, value in zip(opts, opts[1:]):
        if flag == "-C":  # git -C <path> commit: the commit lands in that repo
            cwd = os.path.join(cwd, os.path.expanduser(value))
    stamp = git(["log", "-1", "--format=%ct"], cwd)
    if stamp.returncode != 0 or time.time() - int(stamp.stdout.strip() or 0) > 120:
        return  # the commit failed, or HEAD is not the commit this call made
    sha = git(["rev-parse", "--short", "HEAD"], cwd).stdout.strip()
    try:
        r = scan_scope(["commit", sha], cwd)
    except SystemExit:
        return
    code_surface = [(p, why) for p, why in r["surface"] if why != "dependencies"]
    if r["hits"] or code_surface:
        listed = ", ".join(f"{p} ({why})" for p, why in code_surface[:8]) or "none"
        hits = "".join("\n  " + format_hit(h) for h in r["hits"][:10])
        emit_context("PostToolUse", (
            f"wnstack sec: commit {sha} touches the security surface: {listed}."
            + (f" Pre-pass hits:{hits}" if hits else "")
            + f"\nUnless /wnstack:sec-check already ran on these changes this session, run it now with scope"
              f" `commit {sha}` and tell the user the result."))
    elif r["surface"]:
        deps = ", ".join(p for p, _ in r["surface"])
        emit_context("PostToolUse", (
            f"wnstack sec: commit {sha} changes dependency manifests ({deps}). Check each added or bumped package:"
            " the real package, maintained, pinned, no unexpected install scripts, not a typosquat."))


def main():
    argv = sys.argv[1:]
    if not argv:
        raise SystemExit(__doc__)
    cmd, rest = argv[0], argv[1:]
    if cmd == "diff":
        cmd_diff(rest)
    elif cmd == "hook-edit":
        cmd_hook_edit()
    elif cmd == "hook-commit":
        cmd_hook_commit()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
