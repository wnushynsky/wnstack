# wnstack:ignore-file  (fixtures below contain the patterns the pre-pass looks for)
"""Run: python3 -I tests/test_precheck.py"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "skills", "sec-check", "scripts", "precheck.py")
spec = importlib.util.spec_from_file_location("precheck", SCRIPT)
precheck = importlib.util.module_from_spec(spec)
spec.loader.exec_module(precheck)

# Built by concatenation so this file holds no literal secret.
AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
GH = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"


def run(args, cwd, stdin=None):
    return subprocess.run([sys.executable, "-I", SCRIPT, *args], cwd=cwd, input=stdin,
                          capture_output=True, text=True)


def rules(hits):
    return {h["rule"] for h in hits}


class ScanLines(unittest.TestCase):
    def test_secret_found_and_redacted(self):
        hits = precheck.scan_lines("app/config.py", [(3, f'KEY = "{AWS}"')])
        self.assertEqual(rules(hits), {"aws-access-key"})
        self.assertNotIn(AWS, hits[0]["snippet"])

    def test_placeholder_credential_ignored(self):
        lines = [(1, 'password = "changeme123"'), (2, 'api_key: "<your-key-here>"')]
        self.assertEqual(precheck.scan_lines("settings.py", lines), [])

    def test_real_looking_credential_flagged(self):
        hits = precheck.scan_lines("settings.py", [(1, 'db_password = "Tr0ub4dor&3xq"')])
        self.assertEqual(rules(hits), {"hardcoded-credential"})

    def test_sql_fstring_flagged_in_python(self):
        hits = precheck.scan_lines("db.py", [(9, 'cur.execute(f"SELECT * FROM users WHERE id={uid}")')])
        self.assertIn("sql-string-build", rules(hits))

    def test_parameterized_sql_clean(self):
        hits = precheck.scan_lines("db.py", [(9, 'cur.execute("SELECT * FROM users WHERE id = %s", (uid,))')])
        self.assertEqual(hits, [])

    def test_js_regex_exec_not_flagged(self):
        self.assertEqual(precheck.scan_lines("a.ts", [(1, "const m = /x/.exec(s)")]), [])

    def test_sinks_skipped_in_tests_but_secrets_kept(self):
        lines = [(1, "eval(payload)"), (2, f'token = "{GH}"')]
        self.assertEqual(rules(precheck.scan_lines("tests/test_x.py", lines)), {"github-token"})

    def test_ignore_marker(self):
        self.assertEqual(precheck.scan_lines("a.py", [(1, "eval(x)  # wnstack:ignore trusted constant")]), [])

    def test_secret_masked_in_sink_snippet_too(self):
        hits = precheck.scan_lines("x.sh", [(1, f'curl -k -H "Authorization: token {GH}" -H "X: {AWS}" https://x')])
        self.assertEqual(rules(hits), {"aws-access-key", "tls-verify-off"})
        for h in hits:
            self.assertNotIn(GH, h["snippet"])
            self.assertNotIn(AWS, h["snippet"])

    def test_notebook_gets_python_rules(self):
        self.assertIn("py-os-system", rules(precheck.scan_lines("nb.ipynb", [(1, '    "os.system(c)\\n",')])))

    def test_extension_scoping(self):
        self.assertEqual(precheck.scan_lines("notes.go", [(1, "eval(x)")]), [])
        self.assertIn("py-eval-exec", rules(precheck.scan_lines("a.py", [(1, "eval(x)")])))


class Surface(unittest.TestCase):
    def test_reasons(self):
        self.assertEqual(precheck.surface_reason("src/auth/session.ts"), "name: auth")
        self.assertEqual(precheck.surface_reason("package.json"), "dependencies")
        self.assertEqual(precheck.surface_reason(".github/workflows/ci.yml"), "ci/infra")
        self.assertEqual(precheck.surface_reason(".env.local"), "secrets file")
        self.assertIsNone(precheck.surface_reason("src/ui/button.tsx"))
        self.assertIsNone(precheck.surface_reason("docs/auth.md"))


class Hooks(unittest.TestCase):
    def test_commit_hook_not_gated_on_command_prefix(self):
        # An "if": "Bash(git *)" gate misses commands rewritten by hooks like rtk ("rtk git commit").
        with open(os.path.join(HERE, "..", "hooks", "hooks.json")) as f:
            entries = json.load(f)["hooks"]["PostToolUse"]
        hook = next(h for e in entries for h in e["hooks"] if "hook-commit" in h["command"])
        self.assertNotIn("if", hook)


class GitRepo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        for args in (["init", "-q"], ["config", "user.email", "t@example.com"], ["config", "user.name", "t"],
                     ["config", "commit.gpgsign", "false"]):
            subprocess.run(["git", *args], cwd=self.root, check=True)
        self.write("README.md", "hello\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "init")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
        return path

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def test_diff_worktree_reports_line_numbers_and_untracked(self):
        self.write("README.md", "hello\nworld\n")
        self.write("app/login.py", "import os\n\nos.system(cmd)\n")
        out = run(["diff"], self.root).stdout
        self.assertIn("app/login.py:3 [command-injection] py-os-system", out)
        self.assertIn("app/login.py — name: login", out)
        self.assertIn("diff: git diff HEAD", out)

    def test_diff_clean_change(self):
        self.write("README.md", "hello\nworld\n")
        out = run(["diff"], self.root).stdout
        self.assertIn("surface: none", out)
        self.assertIn("hits: none", out)

    def test_diff_commit_scope(self):
        self.write("api/db.py", 'cur.execute("SELECT * FROM t WHERE id=" + uid)\n')
        self.git("add", "-A")
        self.git("commit", "-qm", "db")
        out = run(["diff", "commit", "HEAD"], self.root).stdout
        self.assertIn("api/db.py:1 [sql-injection]", out)

    def test_ignore_file_marker_read_from_file_head(self):
        self.write("tool.py", "# wnstack:ignore-file\n" + "x = 1\n" * 60)
        self.git("add", "-A")
        self.git("commit", "-qm", "tool")
        self.write("tool.py", "# wnstack:ignore-file\n" + "x = 1\n" * 60 + "eval(x)\n")
        self.git("commit", "-qam", "more")
        self.assertIn("hits: none", run(["diff", "commit", "HEAD"], self.root).stdout)

    def test_diff_merge_commit_scanned(self):
        self.git("checkout", "-qb", "side")
        self.write("a.py", "x = 1\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "side")
        self.git("checkout", "-q", "-")
        self.write("b.py", "y = 2\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "main")
        self.git("merge", "-q", "--no-commit", "side")
        self.write("b.py", "y = 2\neval(z)\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "merge")
        self.assertIn("b.py:2 [code-injection]", run(["diff", "commit", "HEAD"], self.root).stdout)

    def test_diff_since_includes_commits_and_untracked(self):
        base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.root, capture_output=True, text=True).stdout.strip()
        self.write("c.py", "eval(a)\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "c")
        self.write("new/upload.py", "os.system(cmd)\n")
        out = run(["diff", "since", base], self.root).stdout
        self.assertIn("c.py:1 [code-injection]", out)
        self.assertIn("new/upload.py:1 [command-injection]", out)

    def test_hook_edit_write(self):
        path = self.write("app/x.py", "data = pickle.loads(blob)\n")
        payload = {"tool_name": "Write", "cwd": self.root,
                   "tool_input": {"file_path": path, "content": "data = pickle.loads(blob)\n"}}
        out = run(["hook-edit"], self.root, json.dumps(payload)).stdout
        ctx = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("app/x.py:1 [deserialization] py-pickle", ctx)

    def test_hook_edit_line_number_for_edit(self):
        path = self.write("app/y.js", "a\nb\nel.innerHTML = msg\n")
        payload = {"tool_name": "Edit", "cwd": self.root,
                   "tool_input": {"file_path": path, "old_string": "x", "new_string": "el.innerHTML = msg"}}
        ctx = json.loads(run(["hook-edit"], self.root, json.dumps(payload)).stdout)
        self.assertIn("app/y.js:3 [xss]", ctx["hookSpecificOutput"]["additionalContext"])

    def test_hook_edit_silent_when_clean_or_disabled(self):
        path = self.write("app/z.py", "x = 1\n")
        payload = json.dumps({"tool_name": "Write", "cwd": self.root,
                              "tool_input": {"file_path": path, "content": "x = 1\n"}})
        self.assertEqual(run(["hook-edit"], self.root, payload).stdout, "")
        path = self.write("app/w.py", "eval(x)\n")
        payload = json.dumps({"tool_name": "Write", "cwd": self.root,
                              "tool_input": {"file_path": path, "content": "eval(x)\n"}})
        env = dict(os.environ, WNSTACK_SEC="off")
        r = subprocess.run([sys.executable, "-I", SCRIPT, "hook-edit"], input=payload, env=env,
                           capture_output=True, text=True)
        self.assertEqual(r.stdout, "")

    def test_hook_commit_nudges_on_surface(self):
        self.write("src/auth/guard.ts", "export const ok = true\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "auth")
        # Rewriting hooks such as rtk turn "git commit" into "rtk git commit".
        for cmd in ("git commit -m auth", "rtk git commit -m auth"):
            with self.subTest(cmd):
                payload = json.dumps({"cwd": self.root, "tool_input": {"command": cmd}})
                ctx = json.loads(run(["hook-commit"], self.root, payload).stdout)["hookSpecificOutput"]["additionalContext"]
                self.assertIn("sec-check", ctx)
                self.assertIn("src/auth/guard.ts", ctx)

    def test_hook_commit_quiet_for_docs(self):
        self.write("docs/guide.md", "words\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "docs")
        payload = json.dumps({"cwd": self.root, "tool_input": {"command": "git commit -m docs"}})
        self.assertEqual(run(["hook-commit"], self.root, payload).stdout, "")

    def test_hook_commit_follows_dash_c(self):
        self.write("src/auth/guard.ts", "export const ok = true\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "auth")
        with tempfile.TemporaryDirectory() as elsewhere:
            cmd = f'git -c commit.gpgsign=false -C "{self.root}" commit -m "fix commit bug"'
            payload = json.dumps({"cwd": elsewhere, "tool_input": {"command": cmd}})
            out = run(["hook-commit"], elsewhere, payload).stdout
        self.assertIn("src/auth/guard.ts", json.loads(out)["hookSpecificOutput"]["additionalContext"])

    def test_hook_commit_ignores_other_commands(self):
        self.write("src/auth/guard.ts", "export const ok = true\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "auth")
        for cmd in ("git status", "git merge --no-commit side", "git log --grep commit", "git checkout -b fix/commit"):
            payload = json.dumps({"cwd": self.root, "tool_input": {"command": cmd}})
            self.assertEqual(run(["hook-commit"], self.root, payload).stdout, "", cmd)


if __name__ == "__main__":
    unittest.main()
