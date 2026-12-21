"""Regressionstest: sauberer Stopp der App bei SIGTERM.

Vor 1.7.1 lief die Neustart-Schleife direkt in run.sh als PID 1 ohne
Signal-Handler. SIGTERM wurde ignoriert, Docker beendete den Container nach
dem Timeout hart (Exit 137) und der Supervisor meldete "error" statt
"stopped". supervise.sh muss SIGTERM an den Python-Prozess weitergeben und mit
Exit-Code 0 enden.

Aufruf:  python3 tests/test_supervise_shutdown.py
Benoetigt nur /bin/sh und Python; ein Teil laeuft zusaetzlich als PID 1 in
einem eigenen PID-Namespace, wenn `unshare` das erlaubt.
"""
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUPERVISE = ROOT / "smartify_person_detection" / "supervise.sh"
RUN_SH = ROOT / "smartify_person_detection" / "run.sh"
DOCKERFILE = ROOT / "smartify_person_detection" / "Dockerfile"

# Long-running stand-in for app.py that records when it receives SIGTERM.
CHILD = """
import signal, sys, time
from pathlib import Path
marker = Path(sys.argv[1])
def stop(*_):
    marker.write_text("terminated")
    sys.exit(0)
signal.signal(signal.SIGTERM, stop)
Path(sys.argv[2]).write_text("started")
while True:
    time.sleep(0.1)
"""


def wait_for(path, timeout=10.0):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if path.exists():
            return True
        time.sleep(0.05)
    return False


class SuperviseShutdownTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.child = self.tmp / "child.py"
        self.child.write_text(CHILD)
        self.marker = self.tmp / "terminated"
        self.started = self.tmp / "started"

    def start(self, prefix=()):
        return subprocess.Popen(
            [*prefix, "/bin/sh", str(SUPERVISE), sys.executable, str(self.child),
             str(self.marker), str(self.started)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def test_sigterm_stops_child_and_exits_zero(self):
        proc = self.start()
        self.assertTrue(wait_for(self.started), "Kindprozess startete nicht")
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=10)
        self.assertEqual(proc.returncode, 0, out)
        self.assertTrue(self.marker.exists(), "SIGTERM wurde nicht weitergegeben")
        self.assertIn("Stopp angefordert", out)
        self.assertNotIn("starte in 3s neu", out)

    def test_crashing_child_is_restarted_and_stop_still_clean(self):
        flag = self.tmp / "crashed-once"
        crash_then_run = self.tmp / "crash.py"
        crash_then_run.write_text(
            "import sys, runpy\nfrom pathlib import Path\n"
            f"flag = Path({str(flag)!r})\n"
            "if not flag.exists():\n    flag.write_text('x'); sys.exit(3)\n"
            f"sys.argv = [{str(self.child)!r}] + sys.argv[1:]\n"
            f"runpy.run_path({str(self.child)!r}, run_name='__main__')\n")
        proc = subprocess.Popen(
            ["/bin/sh", str(SUPERVISE), sys.executable, str(crash_then_run),
             str(self.marker), str(self.started)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        self.assertTrue(wait_for(self.started, 15), "kein Neustart nach Absturz")
        proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=10)
        self.assertEqual(proc.returncode, 0, out)
        self.assertIn("starte in 3s neu", out)
        self.assertTrue(self.marker.exists())

    def test_sigterm_as_pid1_in_own_namespace(self):
        unshare = shutil.which("unshare")
        if not unshare:
            self.skipTest("unshare nicht vorhanden")
        probe = subprocess.run([unshare, "--user", "--map-root-user", "--pid", "--fork",
                                "/bin/sh", "-c", "test $$ -eq 1"], capture_output=True)
        if probe.returncode != 0:
            self.skipTest("eigener PID-Namespace hier nicht erlaubt")
        proc = self.start((unshare, "--user", "--map-root-user", "--pid", "--fork"))
        self.assertTrue(wait_for(self.started), "Kindprozess startete nicht")
        # Signal the shell that runs as PID 1 inside the namespace, like Docker does.
        children_file = Path(f"/proc/{proc.pid}/task/{proc.pid}/children")
        try:
            children = children_file.read_text().split()
        except FileNotFoundError:
            # Some procfs implementations expose status but not task/children.
            # Identify the same direct child by PPid; keep the PID-1 signal test.
            children = []
            for entry in Path("/proc").iterdir():
                if not entry.name.isdigit():
                    continue
                try:
                    status = (entry / "status").read_text()
                except (FileNotFoundError, ProcessLookupError, PermissionError):
                    continue
                if any(line.startswith("PPid:") and line.split()[1] == str(proc.pid)
                       for line in status.splitlines()):
                    children.append(entry.name)
        self.assertEqual(len(children), 1, children)
        os.kill(int(children[0]), signal.SIGTERM)
        out, _ = proc.communicate(timeout=10)
        self.assertEqual(proc.returncode, 0, out)
        self.assertTrue(self.marker.exists(), "PID 1 gab SIGTERM nicht weiter")

    def test_run_sh_hands_pid1_to_supervisor_and_image_ships_it(self):
        run_sh = RUN_SH.read_text()
        self.assertIn("exec /app/supervise.sh python3 /app/app.py", run_sh)
        self.assertNotIn("while true", run_sh)
        docker = DOCKERFILE.read_text()
        self.assertIn("COPY supervise.sh /app/supervise.sh", docker)
        self.assertRegex(docker, r"chmod \+x [^\n]*/app/supervise\.sh")
        self.assertTrue(os.access(SUPERVISE, os.X_OK))


if __name__ == "__main__":
    unittest.main()
