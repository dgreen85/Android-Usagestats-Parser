"""Unit and CLI tests for parse_usagestats using Python standard library only."""

import csv
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "parse_usagestats.py"

sys.path.insert(0, str(REPO_ROOT))
import parse_usagestats  # noqa: E402


SAMPLE_DUMP = """\
    package=com.android.chrome totalTimeUsed="1:30:00" lastTimeUsed="2025-11-10 14:22:01" totalTimeVisible="1:45:00" lastTimeVisible="2025-11-10 14:22:01" appLaunchCount=42
    package=com.google.android.youtube totalTimeUsed="0:45:00" lastTimeUsed="2026-01-05 09:10:00" totalTimeVisible="0:50:00" lastTimeVisible="2026-01-05 09:10:00" appLaunchCount=12
    package=com.example.unused totalTimeUsed="00:00" lastTimeUsed="2025-05-01 10:00:00" totalTimeVisible="00:00" lastTimeVisible="2025-05-01 10:00:00" appLaunchCount=0
    package=com.example.epoch totalTimeUsed="00:10" lastTimeUsed="1969-12-31 19:00:00" totalTimeVisible="00:10" lastTimeVisible="1969-12-31 19:00:00" appLaunchCount=1
"""


class TestParseTimeDuration(unittest.TestCase):
    """Tests for parse_time_duration()."""

    def test_hours_minutes_seconds(self):
        self.assertAlmostEqual(parse_usagestats.parse_time_duration("1:30:30"), 90.5)
        self.assertAlmostEqual(parse_usagestats.parse_time_duration("0:05:00"), 5.0)
        self.assertAlmostEqual(parse_usagestats.parse_time_duration("12:00:00"), 720.0)

    def test_minutes_seconds(self):
        self.assertAlmostEqual(parse_usagestats.parse_time_duration("15:30"), 15.5)
        self.assertEqual(parse_usagestats.parse_time_duration("00:00"), 0.0)

    def test_unrecognized_format_returns_zero(self):
        self.assertEqual(parse_usagestats.parse_time_duration("invalid"), 0)


class TestGetAppFriendlyName(unittest.TestCase):
    """Tests for get_app_friendly_name()."""

    def test_known_apps(self):
        self.assertEqual(parse_usagestats.get_app_friendly_name("com.android.chrome"), "Chrome")
        self.assertEqual(
            parse_usagestats.get_app_friendly_name("com.google.android.youtube"), "YouTube"
        )
        self.assertEqual(
            parse_usagestats.get_app_friendly_name("com.samsung.android.messaging"),
            "Samsung Messages",
        )

    def test_unknown_package_fallback(self):
        self.assertEqual(parse_usagestats.get_app_friendly_name("com.example.myapp"), "Myapp")
        self.assertEqual(parse_usagestats.get_app_friendly_name("example.app"), "example.app")


class TestParseUsagestatsFile(unittest.TestCase):
    """Tests for parse_usagestats_file()."""

    def _write_temp(self, content):
        tmp = tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", encoding="utf-8", delete=False
        )
        tmp.write(content)
        tmp.close()
        self.addCleanup(lambda: os.path.exists(tmp.name) and os.unlink(tmp.name))
        return tmp.name

    def test_parses_active_apps_and_skips_zero_usage(self):
        path = self._write_temp(SAMPLE_DUMP)
        apps = parse_usagestats.parse_usagestats_file(path)

        self.assertIn("com.android.chrome", apps)
        self.assertIn("com.google.android.youtube", apps)
        self.assertNotIn("com.example.unused", apps)

        chrome = apps["com.android.chrome"]
        self.assertAlmostEqual(chrome["total_time_used_min"], 90.0)
        self.assertAlmostEqual(chrome["total_time_visible_min"], 105.0)
        self.assertEqual(chrome["last_used"], "2025-11-10 14:22:01")
        self.assertEqual(chrome["launch_count"], 42)

    def test_year_filter_excludes_other_years_and_est_epoch(self):
        path = self._write_temp(SAMPLE_DUMP)
        apps = parse_usagestats.parse_usagestats_file(path, filter_year=2025)

        self.assertEqual(list(apps.keys()), ["com.android.chrome"])

    def test_empty_and_malformed_files_return_empty_dict(self):
        empty_path = self._write_temp("")
        malformed_path = self._write_temp("not a valid dumpsys line\n")

        self.assertEqual(parse_usagestats.parse_usagestats_file(empty_path), {})
        self.assertEqual(parse_usagestats.parse_usagestats_file(malformed_path), {})

    def test_missing_file_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            parse_usagestats.parse_usagestats_file("does_not_exist_12345.txt")


class TestCliEndToEnd(unittest.TestCase):
    """End-to-end CLI tests run inside isolated temporary directories."""

    def _run_cli(self, args, cwd):
        env = os.environ.copy()
        # Avoid pre-existing Windows cp1252 issue tracked separately in issue #3.
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, str(SCRIPT_PATH), *args],
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_help_flag(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            result = self._run_cli(["--help"], tmpdir)
            self.assertEqual(result.returncode, 0)
            self.assertIn("--year", result.stdout)

    def test_exports_csv_sorted_by_visible_time(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            dump_path = Path(tmpdir) / "sample.txt"
            dump_path.write_text(SAMPLE_DUMP, encoding="utf-8")

            result = self._run_cli([str(dump_path)], tmpdir)
            self.assertEqual(result.returncode, 0)

            csv_path = Path(tmpdir) / "screen_time.csv"
            self.assertTrue(csv_path.exists())
            with csv_path.open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.reader(f))

            self.assertEqual(
                rows[0],
                [
                    "Rank",
                    "App Name",
                    "Package Name",
                    "Time Used (minutes)",
                    "Time Visible (minutes)",
                    "Time Visible (hours)",
                    "Last Used",
                    "Launch Count",
                ],
            )
            self.assertEqual(len(rows), 4)  # header + 3 non-zero apps
            self.assertEqual(rows[1][2], "com.android.chrome")
            self.assertEqual(rows[2][2], "com.google.android.youtube")
            self.assertEqual(rows[3][2], "com.example.epoch")

    def test_year_flag_exports_year_csv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            dump_path = Path(tmpdir) / "sample.txt"
            dump_path.write_text(SAMPLE_DUMP, encoding="utf-8")

            result = self._run_cli([str(dump_path), "--year", "2025"], tmpdir)
            self.assertEqual(result.returncode, 0)

            csv_path = Path(tmpdir) / "screen_time_2025.csv"
            self.assertTrue(csv_path.exists())
            with csv_path.open("r", encoding="utf-8", newline="") as f:
                rows = list(csv.reader(f))

            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[1][2], "com.android.chrome")

    def test_empty_malformed_and_missing_inputs_exit_nonzero(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            empty_path = Path(tmpdir) / "empty.txt"
            empty_path.write_text("", encoding="utf-8")
            malformed_path = Path(tmpdir) / "malformed.txt"
            malformed_path.write_text("garbage input", encoding="utf-8")

            empty_res = self._run_cli([str(empty_path)], tmpdir)
            self.assertEqual(empty_res.returncode, 1)
            self.assertIn("No apps found", empty_res.stdout)

            malformed_res = self._run_cli([str(malformed_path)], tmpdir)
            self.assertEqual(malformed_res.returncode, 1)
            self.assertIn("No apps found", malformed_res.stdout)

            missing_res = self._run_cli([str(Path(tmpdir) / "missing.txt")], tmpdir)
            self.assertEqual(missing_res.returncode, 1)
            self.assertIn("not found", missing_res.stdout)


if __name__ == "__main__":
    unittest.main()
