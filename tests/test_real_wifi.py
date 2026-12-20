import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from real_wifi import (detect_interface_iw, parse_iw_link, parse_netsh,
                       parse_proc_wireless, percent_to_dbm, sample_signal,
                       verdict)

NETSH_SAMPLE = """
There is 1 interface on the system:

    Name                   : Wi-Fi
    Description            : Intel(R) Wi-Fi 6 AX201
    State                  : connected
    SSID                   : HomeNet
    Signal                 : 87%
    Radio type             : 802.11ax
"""

IW_LINK_SAMPLE = """Connected to aa:bb:cc:dd:ee:ff (on wlan0)
\tSSID: HomeNet
\tfreq: 5180
\tsignal: -52 dBm
\ttx bitrate: 866.7 MBit/s
"""

PROC_WIRELESS_SAMPLE = """Inter-| sta-|   Quality        |   Discarded packets               | Missed | WE
 face | tus | link level noise |  nwid  crypt   frag  retry   misc | beacon | 22
 wlan0: 0000   70.  -40.  -256        0      0      0      0      0        0
"""

IW_DEV_SAMPLE = """phy#0
\tInterface wlan0
\t\tifindex 3
\t\ttype managed
"""


class TestParsers(unittest.TestCase):
    def test_parse_netsh(self):
        self.assertEqual(parse_netsh(NETSH_SAMPLE), 87)

    def test_parse_netsh_missing(self):
        self.assertIsNone(parse_netsh("State : disconnected"))

    def test_percent_to_dbm(self):
        self.assertEqual(percent_to_dbm(100), -50.0)
        self.assertEqual(percent_to_dbm(0), -100.0)
        self.assertAlmostEqual(percent_to_dbm(87), -56.5)

    def test_parse_iw_link(self):
        self.assertEqual(parse_iw_link(IW_LINK_SAMPLE), -52.0)

    def test_parse_iw_link_missing(self):
        self.assertIsNone(parse_iw_link("Not connected."))

    def test_parse_proc_wireless(self):
        self.assertEqual(parse_proc_wireless(PROC_WIRELESS_SAMPLE), -40.0)

    def test_detect_interface(self):
        self.assertEqual(detect_interface_iw(IW_DEV_SAMPLE), "wlan0")


class TestSamplingAndVerdict(unittest.TestCase):
    def test_sample_signal_collects(self):
        values = iter([-50.0, -51.0, -49.0])
        readings = sample_signal(samples=3, interval=0,
                                 reader=lambda: next(values),
                                 sleep=lambda s: None)
        self.assertEqual(readings, [-50.0, -51.0, -49.0])

    def test_verdict_still_room(self):
        variance, present = verdict([-50.0] * 20)
        self.assertEqual(variance, 0.0)
        self.assertFalse(present)

    def test_verdict_movement(self):
        readings = [-50.0, -58.0] * 15
        variance, present = verdict(readings)
        self.assertGreater(variance, 1.0)
        self.assertTrue(present)


    def test_main_rejects_too_few_samples(self):
        from real_wifi import main
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main(["--samples", "1"])


if __name__ == "__main__":
    unittest.main()
