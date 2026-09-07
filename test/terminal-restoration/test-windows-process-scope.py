#!/usr/bin/env python3
import unittest
from windows_matrix_processes import select_desktops


class ProcessScopeTests(unittest.TestCase):
    app = r"C:\test-build\Code - OSS.exe"
    profile = r"C:\test-profile\user-data"

    def process(self, pid=1, app=None, args=None):
        return {"ProcessId": pid, "ExecutablePath": app or self.app,
                "Arguments": args if args is not None else
                [self.app, "--user-data-dir=" + self.profile]}

    def selected(self, processes):
        return [p["ProcessId"] for p in select_desktops(processes, self.app, self.profile)]

    def test_only_exact_desktop(self):
        self.assertEqual(self.selected([
            self.process(), self.process(2, r"C:\personal\Code.exe"),
            self.process(3, r"C:\Windows\System32\OpenSSH\ssh.exe"),
            self.process(4, args=[self.app, "--user-data-dir=" + self.profile, "--type=renderer"]),
            self.process(5, args=[self.app, "--user-data-dir=" + self.profile + "-other"]),
        ]), [1])

    def test_windows_path_normalization(self):
        self.assertEqual(self.selected([self.process(app="c:/TEST-BUILD/Code - OSS.exe",
            args=[self.app, "--user-data-dir=c:/TEST-PROFILE/user-data"])]), [1])

    def test_separate_profile_argument(self):
        self.assertEqual(self.selected([self.process(args=[self.app, "--user-data-dir", self.profile])]), [1])

    def test_no_profile_is_not_owned(self):
        self.assertEqual(self.selected([self.process(args=[self.app])]), [])

    def test_unknown_executable_is_not_owned(self):
        p = self.process()
        p["ExecutablePath"] = None
        self.assertEqual(self.selected([p]), [])

    def test_multiple_desktops_are_not_silently_collapsed(self):
        self.assertEqual(self.selected([self.process(1), self.process(2)]), [1, 2])


if __name__ == "__main__":
    unittest.main()
