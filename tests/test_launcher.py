import unittest
import socket
import errno
from unittest.mock import patch, call
from launcher import open_local_server, self_test, url_for


class LauncherTests(unittest.TestCase):
    def test_packaged_contract_source_mode(self):
        result = self_test()
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["calculators"], 29)
        self.assertEqual(result["local_assets"], 3)

    def test_loopback_binding(self):
        with open_local_server(0) as server:
            self.assertEqual(server.server_address[0], "127.0.0.1")
            self.assertTrue(url_for(server).startswith("http://127.0.0.1:"))

    def test_occupied_port_fallback(self):
        with socket.socket() as blocker:
            blocker.bind(("127.0.0.1", 0))
            blocker.listen(1)
            used = blocker.getsockname()[1]
            with open_local_server(used) as server:
                self.assertNotEqual(server.server_address[1], used)
                self.assertEqual(server.server_address[0], "127.0.0.1")

    def test_windows_unavailable_port_codes(self):
        for code in (10013, 10048):
            with self.subTest(code=code):
                exc = OSError(errno.EACCES, "simulated Windows unavailable port")
                exc.winerror = code
                alternate = object()
                with patch("launcher.make_server", side_effect=[exc, alternate]) as make:
                    self.assertIs(open_local_server(8000), alternate)
                    self.assertEqual(make.call_args_list, [call(8000), call(0)])

    def test_unrelated_permission_error_propagates(self):
        with patch("launcher.make_server", side_effect=PermissionError(errno.EACCES, "denied")) as make:
            with self.assertRaises(PermissionError):
                open_local_server(8000)
            make.assert_called_once_with(8000)

    def test_os_assigned_port_failure_propagates(self):
        with patch("launcher.make_server", side_effect=OSError(errno.EADDRINUSE, "unavailable")) as make:
            with self.assertRaises(OSError):
                open_local_server(0)
            make.assert_called_once_with(0)

    def test_fallback_failure_propagates(self):
        with patch("launcher.make_server", side_effect=[OSError(errno.EADDRINUSE, "busy"), PermissionError(errno.EACCES, "denied")]) as make:
            with self.assertRaises(PermissionError):
                open_local_server(8000)
            self.assertEqual(make.call_args_list, [call(8000), call(0)])
