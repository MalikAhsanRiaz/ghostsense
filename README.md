# 👻 GhostSense Lab

![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![Tests](https://img.shields.io/badge/Tests-14%20passing-brightgreen) ![WiFi Sensing](https://img.shields.io/badge/WiFi%20Sensing-Privacy-red)


**Through-wall human presence detection from WiFi signals — and the privacy defense that defeats it.**

A person's body disturbs WiFi signals passing through a room. By measuring how
much the signal fluctuates (channel-state-information style sensing), an
attacker outside the wall can tell whether someone is inside — no camera, no
microphone, nothing installed in the room. GhostSense Lab simulates this
privacy risk and its defense so students and researchers can study both sides
safely.

## Results (simulation)

| Scenario | Detector accuracy |
|---|---|
| No defense | **100%** — presence detected through the wall |
| Signal-randomization defense ON | **48%** — no better than a coin flip |

Example signal variance: empty room **0.11** vs person present **4.34**
(detection threshold 1.20).

## Run it

```bash
git clone https://github.com/Malik-Ahsan-Riaz/ghostsense.git
cd ghostsense
python3 ghostsense.py
```

Or open `demo/index.html` in a browser and switch between *Empty room*,
*Person behind the wall*, and *Person + privacy defense* to see the waveform.

Run the tests:

```bash
python3 -m unittest discover tests
```

## How it works

- **Attack:** observe a window of WiFi signal samples; if the variance is
  above a threshold, someone is moving in the room.
- **Defense:** the access point randomizes its transmit signal, adding
  artificial fluctuations whether or not anyone is present. Fluctuations no
  longer leak presence, so the detector collapses to chance.

## Real mode: your own WiFi signal 🆕

`real_wifi.py` samples **your real WiFi signal strength** and measures how
much it fluctuates — the same variance principle as the simulation, but with
your actual radio. Windows is read via `netsh wlan show interfaces`, Kali /
Linux via `iw dev <iface> link` (falling back to `/proc/net/wireless`).

```bash
python3 real_wifi.py --samples 60 --interval 0.5
```

**Calibrate first:** run once in an empty room, then again while someone
walks between you and the router, and compare the variances. Tune with
`--threshold` for your room.

**Honest limits:** RSSI from netsh/iw is coarse (quantized to a few dB or
percent steps) compared with true channel state information (CSI), so
expect noisy, environment-dependent results. This is a calibration
experiment, not proof of presence. Research-grade sensing needs CSI
hardware such as an ESP32 — that's on the roadmap. Only measure your own
network and devices.

## Roadmap

- [ ] Real CSI capture with commodity WiFi hardware (e.g. ESP32 / Nexmon)
- [ ] Counting people and recognizing activities, not just presence
- [ ] ML classifier instead of a variance threshold
- [ ] Stronger defenses: beamforming randomization, dummy traffic shaping

## Ethics

Lab-only simulation for privacy education and defense research. Sensing people
without consent is a serious privacy violation — study it to defend against it.

## Installation

**Requirements:** Python 3.9+ only. No dependencies, nothing to install
beyond Python itself.

### Windows
1. Install Python from [python.org](https://www.python.org/downloads/) and tick **"Add Python to PATH"**.
2. On this repo page, click the green **Code** button → **Download ZIP**, then extract it.
   (Or with Git installed: `git clone https://github.com/Malik-Ahsan-Riaz/ghostsense.git`)
3. Open the extracted folder, click the address bar, type `cmd`, press Enter.
4. Run:
   ```powershell
   python ghostsense.py
   ```
   Or double-click `demo/index.html` for the visual demo.

### Kali / Linux
```bash
git clone https://github.com/Malik-Ahsan-Riaz/ghostsense.git
cd ghostsense
python3 ghostsense.py
```

## License

MIT — built by [Malik Ahsan Riaz](https://github.com/Malik-Ahsan-Riaz).
See also [EvoRed](https://github.com/Malik-Ahsan-Riaz/evored) and
[PromptWorm](https://github.com/Malik-Ahsan-Riaz/promptworm).
