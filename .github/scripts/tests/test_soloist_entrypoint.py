"""soloist/soloist-entrypoint, run with stub curl and uname and a fake
Soloist binary inside the stub archives (the real one is never fetched)."""
import io
import os
import stat
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[3] / "soloist" / "soloist-entrypoint"
SEP = "\x1f"

# A fake Soloist: records each invocation (its version tag, then its
# arguments) and, for setup-api-key, its stdin.
FAKE_SOLOIST = """#!/bin/sh
d=$(dirname "$0")
if [ "$1" = "--version" ]; then echo "soloist {tag}"; exit 0; fi
if [ "$1" = "setup-api-key" ]; then cat > "$FAKE_LOG/stdin"; fi
printf '{tag}' >> "$FAKE_LOG/calls"
for a in "$@"; do printf '\\037%s' "$a" >> "$FAKE_LOG/calls"; done
echo >> "$FAKE_LOG/calls"
"""

FAKE_CURL = """#!/bin/sh
echo "$@" >> "$FAKE_LOG/curl_args"
out=""; url=""
while [ $# -gt 0 ]; do
  case "$1" in
    -o|--output) out="$2"; shift 2 ;;
    -*) shift ;;
    *) url="$1"; shift ;;
  esac
done
echo "$url" >> "$FAKE_LOG/curl"
case "$FAKE_CURL_MODE" in
  fail) exit 22 ;;
  truncated) head -c 40 "$FAKE_TARBALL" > "$out" ;;
  *) cat "$FAKE_TARBALL" > "$out" ;;
esac
"""

FAKE_UNAME = """#!/bin/sh
echo "$FAKE_ARCH"
"""


def executable(path, text):
    path.write_text(text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def tarball(path, tag):
    data = FAKE_SOLOIST.replace("{tag}", tag).encode()
    with tarfile.open(path, "w:gz") as tar:
        info = tarfile.TarInfo("soloist")
        info.size = len(data)
        info.mode = 0o755
        tar.addfile(info, io.BytesIO(data))


class SoloistEntrypointTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.data, self.cache, self.log, self.bin = (root / n for n in ("data", "cache", "log", "bin"))
        for d in (self.data, self.log, self.bin):
            d.mkdir()
        executable(self.bin / "curl", FAKE_CURL)
        executable(self.bin / "uname", FAKE_UNAME)
        self.tarball = root / "new.tar.gz"
        tarball(self.tarball, "new")
        self.env = {
            "PATH": f"{self.bin}:{os.environ['PATH']}",
            "FAKE_LOG": str(self.log),
            "FAKE_TARBALL": str(self.tarball),
            "FAKE_ARCH": "x86_64",
            "FAKE_CURL_MODE": "ok",
            "SOLOIST_API_KEY": "spak_test_key",
            "SOLOIST_DEVICE_NAME": "audiohub.cpx",
            "SOLOIST_DATA_DIR": str(self.data),
            "SOLOIST_CACHE_DIR": str(self.cache),
        }

    def run_script(self, *args, **env):
        e = {k: v for k, v in {**self.env, **env}.items() if v is not None}
        return subprocess.run(["sh", str(SCRIPT), *args], env=e, capture_output=True, text=True)

    def previous(self):
        """An earlier download, already in the data folder."""
        executable(self.data / "soloist", FAKE_SOLOIST.replace("{tag}", "old"))

    def calls(self):
        f = self.log / "calls"
        return [line.split(SEP) for line in f.read_text().splitlines()] if f.exists() else []

    def curl_urls(self):
        f = self.log / "curl"
        return f.read_text().split() if f.exists() else []

    def test_missing_api_key(self):
        for key in (None, ""):
            with self.subTest(key=key):
                r = self.run_script(SOLOIST_API_KEY=key)
                self.assertNotEqual(r.returncode, 0)
                self.assertIn("SOLOIST_API_KEY", r.stderr)
                self.assertEqual(self.curl_urls(), [])
                self.assertEqual(self.calls(), [])

    def test_downloads_and_runs(self):
        r = self.run_script("--audio-device", "snapcast")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.access(self.data / "soloist", os.X_OK))
        self.assertEqual((self.log / "stdin").read_text(), "spak_test_key")
        calls = self.calls()
        self.assertEqual(calls[0][:2], ["new", "setup-api-key"])
        self.assertEqual(calls[-1], [
            "new", "--device-name", "audiohub.cpx", "--data-dir", str(self.data),
            "--cache-dir", str(self.cache), "--audio-device", "snapcast",
        ])
        for call in calls:
            self.assertFalse(any("spak_test_key" in a for a in call), call)

    def test_url_by_arch(self):
        self.run_script()
        self.assertTrue(self.curl_urls()[-1].endswith("/soloist_release_x86_64.tar.gz"))
        self.run_script(FAKE_ARCH="aarch64")
        self.assertTrue(self.curl_urls()[-1].endswith("/soloist_release_arm64.tar.gz"))
        self.run_script(SOLOIST_URL="https://example.invalid/s.tar.gz")
        self.assertEqual(self.curl_urls()[-1], "https://example.invalid/s.tar.gz")

    def test_unknown_arch(self):
        r = self.run_script(FAKE_ARCH="riscv64")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("riscv64", r.stderr)
        self.assertEqual(self.calls(), [])

    def test_download_fails_uses_previous(self):
        self.previous()
        r = self.run_script(FAKE_CURL_MODE="fail")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("download", r.stderr.lower())
        self.assertEqual(self.calls()[-1][0], "old")

    def test_download_fails_without_previous(self):
        r = self.run_script(FAKE_CURL_MODE="fail")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.calls(), [])

    def test_partial_download_keeps_previous(self):
        self.previous()
        r = self.run_script(FAKE_CURL_MODE="truncated")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.calls()[-1][0], "old")
        self.assertIn('echo "soloist old"', (self.data / "soloist").read_text())

    def test_broken_download_keeps_previous(self):
        """A complete archive whose binary doesn't run (newer glibc, wrong
        architecture) must not replace a working one."""
        self.previous()
        broken = self.log.parent / "broken.tar.gz"
        data = b"#!/bin/sh\nexit 127\n"
        with tarfile.open(broken, "w:gz") as tar:
            info = tarfile.TarInfo("soloist")
            info.size = len(data)
            info.mode = 0o755
            tar.addfile(info, io.BytesIO(data))
        r = self.run_script(FAKE_TARBALL=str(broken))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.calls()[-1][0], "old")
        self.assertIn('echo "soloist old"', (self.data / "soloist").read_text())

    def test_download_has_time_limits(self):
        """A stalled CDN must fail the download, not hang the container."""
        self.run_script()
        args = (self.log / "curl_args").read_text().split()
        self.assertIn("--connect-timeout", args)
        self.assertIn("--max-time", args)

    def test_ws_optional(self):
        self.run_script(SOLOIST_WS="127.0.0.1:9090")
        call = self.calls()[-1]
        self.assertIn("--ws", call)
        self.assertEqual(call[call.index("--ws") + 1], "127.0.0.1:9090")
        (self.log / "calls").unlink()
        self.run_script()
        self.assertNotIn("--ws", self.calls()[-1])


if __name__ == "__main__":
    unittest.main()
