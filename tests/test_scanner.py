import os
import tempfile
import time
import unittest
from pathlib import Path

from cleaner.scanner import delete_files, find_matching_files


class TestFileCleaner(unittest.TestCase):
    def test_dry_run_does_not_delete_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            log_file = tmp_path / "app.log"
            log_file.write_text("error line\n", encoding="utf-8")

            matches = find_matching_files(tmp_path, extensions=[".log"])
            self.assertEqual(len(matches), 1)

            delete_files(matches, dry_run=True)
            self.assertTrue(log_file.exists())

    def test_filter_empty_and_extension(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            empty_tmp = tmp_path / "empty.tmp"
            empty_tmp.touch()

            non_empty_tmp = tmp_path / "full.tmp"
            non_empty_tmp.write_text("data", encoding="utf-8")

            matches = find_matching_files(tmp_path, extensions=[".tmp"], only_empty=True)
            self.assertEqual([Path(m.path).name for m in matches], ["empty.tmp"])

    def test_execute_deletes_matching_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            old_log = tmp_path / "old.log"
            old_log.write_text("old", encoding="utf-8")

            old_timestamp = time.time() - (10 * 86400)
            os.utime(old_log, (old_timestamp, old_timestamp))

            matches = find_matching_files(tmp_path, extensions=[".log"], min_age_days=7)
            delete_files(matches, dry_run=False)
            self.assertFalse(old_log.exists())


if __name__ == "__main__":
    unittest.main()