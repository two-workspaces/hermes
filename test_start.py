"""Run the Railway command against a temporary volume without starting Hermes."""

import json
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest


class StartupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = self.root / "data"
        self.data.mkdir()
        self.config = self.data / "config.yaml"
        self.hook = self.root / "03-railway-plugins"
        (self.root / "cli-config.yaml.example").write_text("model: {}\n")
        # Record the watcher command that would be passed to the image's init.
        (self.root / "docker").mkdir()
        init = self.root / "docker/entrypoint-dispatch.sh"
        init.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > watcher\n')
        init.chmod(0o755)
        cfg = json.loads(Path(__file__).with_name("template-config.json").read_text())
        self.command = next(iter(cfg["services"].values()))["deploy"]["startCommand"]

    def boot(self, limit, **env):
        (self.root / "memory.max").write_text(limit)
        command = self.command.replace("/sys/fs/cgroup", str(self.root))
        command = command.replace("/opt/data", str(self.data)).replace("/opt/hermes", str(self.root))
        command = command.replace("/etc/cont-init.d", str(self.root))
        subprocess.run(shlex.split(command), cwd=self.root, env=env, check=True, timeout=5)
        self.assertTrue((self.root / "watcher").is_file())

    def test_small_first_boot_and_customized_restart(self):
        self.boot("536870912")
        self.assertEqual(self.config.read_text(), "model: {}\n\ndashboard:\n  sessions: legacy\n")
        custom = "dashboard:\n  sessions: gateway\n"
        self.config.write_text(custom)
        self.boot("512000000")
        self.assertEqual(self.config.read_text(), custom)

    def test_leave_defaults_for_larger_or_unknown_limits(self):
        for limit in ("536870913", "1073741824", "max", "", "invalid", "0"):
            with self.subTest(limit=limit):
                self.boot(limit)
                self.assertFalse(self.config.exists())
                self.assertFalse(self.hook.exists())

    def test_wait_for_installer_before_starting_dashboard(self):
        self.boot("499998720")
        # The installer passes its module through runpy, with flags before _child.
        probe = self.root / "pgrep"
        probe.write_text("""#!/bin/sh
test ! -e checked || exit 1
touch checked
echo "python -I -c runpy.run_module('hermes_cli.default_plugins', alter_sys=True) _child --run-id x" | grep -Eq "$2"
""")
        probe.chmod(0o755)
        output = subprocess.check_output([self.hook], cwd=self.root, text=True, timeout=5,
                                         env={"PATH": f"{self.root}:/usr/bin:/bin"})
        self.assertIn("Waiting for plugin setup", output)

    def test_keep_gateway_for_channels_and_jobs(self):
        self.boot("536870912", TELEGRAM_BOT_TOKEN="test")
        self.assertFalse(self.config.exists())
        (self.data / "cron").mkdir()
        (self.data / "cron/jobs.json").write_text('{"jobs":[{"id":"test"}]}')
        self.boot("536870912")
        self.assertFalse(self.config.exists())
        app = self.root / "hermes"
        app.write_text('#!/bin/sh\necho "$@"\n')
        app.chmod(0o755)
        watcher = (self.root / "watcher").read_text().splitlines()
        output = subprocess.check_output(watcher, env={"PATH": f"{self.root}:/usr/bin:/bin"},
                                         text=True, timeout=5)
        self.assertEqual(output.strip(), "gateway run")


if __name__ == "__main__":
    unittest.main()
