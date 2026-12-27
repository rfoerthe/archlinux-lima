import unittest
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import plan_build as plan


class ReleasePlanTests(unittest.TestCase):
    def setUp(self):
        self.modified = datetime(2026, 8, 5, tzinfo=timezone.utc)
        self.digest = "a" * 32
        self.latest = {"published_at": "2026-08-04T00:00:00Z", "body": None}

    def test_existing_release_without_checksum(self):
        self.assertTrue(plan.needs_release(self.latest, self.digest, self.modified))
        self.latest["published_at"] = "2026-08-05T00:00:00Z"
        self.assertFalse(plan.needs_release(self.latest, self.digest, self.modified))

    def test_new_timestamp_requires_changed_content(self):
        self.latest["body"] = f"Rootfs MD5 `{self.digest}`"
        self.assertFalse(plan.needs_release(self.latest, self.digest, self.modified))
        self.assertTrue(plan.needs_release(self.latest, "b" * 32, self.modified))

    def test_next_daily_tag_accounts_for_failed_builds(self):
        self.assertEqual(plan.next_tag("20261227", []), "20261227-01")
        refs = [{"ref": "refs/tags/" + tag} for tag in
                ("20261227-10", "20261227-9", "20261227-test", "20261226-99")]
        self.assertEqual(plan.next_tag("20261227", refs), "20261227-11")

    @patch("plan_build.urlopen")
    def test_either_file_can_be_newer(self, urlopen):
        archive = MagicMock()
        checksum = MagicMock()
        checksum.read.return_value = f"{self.digest}  root.tar.gz\n".encode()
        for first, second in [(archive, checksum), (checksum, archive)]:
            first.headers = {"Last-Modified": "Tue, 04 Aug 2026 00:00:00 GMT"}
            second.headers = {"Last-Modified": "Wed, 05 Aug 2026 00:00:00 GMT"}
            urlopen.return_value.__enter__.side_effect = [checksum, archive]
            self.assertEqual(plan.read_mirror("https://mirror/root.tar.gz"),
                             (self.digest, self.modified))

    @patch("plan_build.urlopen")
    def test_rejects_wrong_checksum_filename(self, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = f"{self.digest}  another.tar.gz".encode()
        response.headers = {"Last-Modified": "Wed, 05 Aug 2026 00:00:00 GMT"}
        with self.assertRaises(ValueError):
            plan.read_mirror("https://mirror/root.tar.gz")
