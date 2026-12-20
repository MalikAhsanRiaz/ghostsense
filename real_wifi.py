"""GhostSense real mode: read real WiFi signal strength on your own machine.

Samples your own WiFi connection's signal strength (RSSI) repeatedly and
measures how much it fluctuates. A person moving between you and the router
disturbs the signal, so variance rises -- the same principle as the
simulation, but with your real radio.

Honest limits: RSSI from netsh/iw is coarse (often quantized to a few dB or
percent steps) compared with true channel state information (CSI). Expect a
noisy, environment-dependent signal: calibrate in your own room first
(empty room vs person walking) before trusting the verdict. ESP32 CSI
capture is on the roadmap for research-grade sensing.

Only measure your own network/devices. Sensing people without consent is a
serious privacy violation -- study this to defend against it.

Usage:
    python3 real_wifi.py [--samples 60] [--interval 0.5] [--iface wlan0]
"""
import argparse
import platform
import re
import statistics
import subprocess
import sys
import time

# RSSI variance (dB^2) above this suggests movement. Calibrate locally:
# run once in an empty room, once with someone walking, compare variances.
DEFAULT_THRESHOLD = 1.0


class WifiError(RuntimeError):
    pass


# ---------------- parsers (unit-tested) ----------------

def parse_netsh(output: str):
    """Parse `netsh wlan show interfaces` output -> signal percent (int)
    or None. Windows reports Signal as a percentage, e.g. 'Signal : 87%'."""
    match = re.search(r"Signal\s*:\s*(\d+)\s*%", output)
    return int(match.group(1)) if match else None


def percent_to_dbm(percent: int) -> float:
    """Windows' rough mapping: 100% ~= -50 dBm, 0% ~= -100 dBm."""
    return percent / 2.0 - 100.0


def parse_iw_link(output: str):
    """Parse `iw dev <iface> link` output -> signal dBm (float) or None.
    Example line: 'signal: -52 dBm'."""
    match = re.search(r"signal:\s*(-?\d+(?:\.\d+)?)\s*dBm", output)
    return float(match.group(1)) if match else None


def parse_proc_wireless(output: str):
    """Parse /proc/net/wireless -> signal level dBm (float) or None.
    The 'level' column is the 4th field of the interface row."""
    for line in output.splitlines():
        if ":" not in line or "Inter" in line or "face" in line:
            continue
        parts = line.split(":", 1)[1].split()
        # status, link, level, noise, ...
        if len(parts) >= 3:
            try:
                return float(parts[2].rstrip("."))
            except ValueError:
                continue
    return None


def detect_interface_iw(output: str):
    """Parse `iw dev` output -> first interface name or None."""
    match = re.search(r"Interface\s+(\S+)", output)
    return match.group(1) if match else None


# ---------------- live reading ----------------

def _run(cmd):
    try:
        result = subprocess.run(cmd, capture_output=True, text=True,
                                timeout=10)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise WifiError(f"Could not run {' '.join(cmd)}: {exc}") from exc
    return result.stdout


def read_signal_dbm(iface=None, system=None) -> float:
    """Read current WiFi signal strength in dBm (approx. on Windows)."""
    system = system or platform.system()
    if system == "Windows":
        percent = parse_netsh(_run(["netsh", "wlan", "show", "interfaces"]))
        if percent is None:
            raise WifiError(
                "No WiFi signal found. Are you connected to WiFi? "
                "Check with: netsh wlan show interfaces")
        return percent_to_dbm(percent)
    # Linux / Kali
    try:
        if iface is None:
            iface = detect_interface_iw(_run(["iw", "dev"]))
        if iface:
            dbm = parse_iw_link(_run(["iw", "dev", iface, "link"]))
            if dbm is not None:
                return dbm
    except WifiError:
        pass  # iw not installed / failed: fall through to /proc
    try:
        with open("/proc/net/wireless") as fh:
            dbm = parse_proc_wireless(fh.read())
    except OSError:
        dbm = None
    if dbm is None:
        raise WifiError(
            "No WiFi signal found. Are you connected to WiFi? "
            "On Kali check: iw dev  (find interface), then "
            "iw dev <iface> link. Or pass --iface <name>.")
    return dbm


def sample_signal(samples: int = 60, interval: float = 0.5, iface=None,
                  reader=None, sleep=time.sleep, on_sample=None):
    """Collect `samples` RSSI readings, `interval` seconds apart."""
    reader = reader or (lambda: read_signal_dbm(iface=iface))
    readings = []
    for i in range(samples):
        value = reader()
        readings.append(value)
        if on_sample:
            on_sample(i + 1, value)
        if i < samples - 1:
            sleep(interval)
    return readings


def verdict(readings, threshold: float = DEFAULT_THRESHOLD):
    """Return (variance, person_likely)."""
    if len(readings) < 2:
        return 0.0, False
    variance = statistics.pvariance(readings)
    return variance, variance > threshold


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="real_wifi",
        description="GhostSense real mode: presence sensing from your own "
                    "WiFi signal fluctuations (lab only, your own network)")
    parser.add_argument("--samples", type=int, default=60)
    parser.add_argument("--interval", type=float, default=0.5,
                        help="seconds between samples")
    parser.add_argument("--iface", default=None,
                        help="WiFi interface name (Linux/Kali, e.g. wlan0)")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD,
                        help="variance threshold for 'person present'")
    args = parser.parse_args(argv)
    if args.samples < 2:
        parser.error("--samples kam az kam 2 hona chahiye, warna variance "
                     "ka koi matlab nahi")
    if args.interval < 0:
        parser.error("--interval negative nahi ho sakta")

    print("GhostSense real mode: sampling your WiFi signal...")
    print("Calibration tip: first run in an empty room, then run again "
          "while someone walks between you and the router. "
          "Compare the variances.\n")
    try:
        readings = sample_signal(
            samples=args.samples, interval=args.interval, iface=args.iface,
            on_sample=lambda i, v: print(f"  sample {i}: {v:.1f} dBm",
                                         flush=True))
    except WifiError as exc:
        print(f"\nError: {exc}", file=sys.stderr)
        return 1
    variance, present = verdict(readings, args.threshold)
    print(f"\nSamples: {len(readings)}  "
          f"mean {statistics.mean(readings):.1f} dBm  "
          f"min {min(readings):.1f}  max {max(readings):.1f}")
    print(f"Signal variance: {variance:.2f} (threshold {args.threshold})")
    print("Verdict: " + ("PERSON LIKELY PRESENT / MOVING 🔴" if present
                         else "room likely empty / still 🟢"))
    print("\nNote: RSSI is coarse compared with CSI; treat this as a "
          "calibration experiment, not proof. See README.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
