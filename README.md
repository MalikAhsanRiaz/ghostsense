# 👻 GhostSense Lab

![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![Tests](https://img.shields.io/badge/Tests-15%20passing-brightgreen) ![WiFi Sensing](https://img.shields.io/badge/WiFi%20Sensing-Privacy-red)


**Simulation: WiFi signal se deewar ke paar banda honay ka andaza — aur wo privacy defense jo isay rok deta hai.**

A person's body disturbs WiFi signals passing through a room. By measuring how
much the signal fluctuates (channel-state-information style sensing), an
attacker outside the wall can tell whether someone is inside — no camera, no
microphone, nothing installed in the room. GhostSense Lab **simulates** this
privacy risk and its defense so anyone can study both sides safely.
Simulation ke numbers neeche fixed seed ke saath hain, is liye har run mein
same atay hain; asal WiFi par numbers mukhtalif hongay (real mode neeche hai).

## Screenshots

![GhostSense running in terminal](docs/terminal.png)

Khali kamray mein signal variance 0.11 thi, banda mojood honay par 4.34. Defense on karne se detector 100% se gir kar 48% par aa gaya, matlab andazay ke barabar.

## Results (simulation)

| Scenario | Detector accuracy |
|---|---|
| No defense | **100%** — presence detected through the wall |
| Signal-randomization defense ON | **48%** — no better than a coin flip |

Example signal variance: empty room **0.11** vs person present **4.34**
(detection threshold 1.20).

## Run it

```bash
git clone https://github.com/MalikAhsanRiaz/ghostsense.git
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
hardware such as an ESP32 — that's on the roadmap. Windows par parser
English `Signal :` label dhoondta hai, doosri language walay Windows par
shayad na chale. Only measure your own network and devices.

## Roadmap

- [ ] Real CSI capture with commodity WiFi hardware (e.g. ESP32 / Nexmon)
- [ ] Counting people and recognizing activities, not just presence
- [ ] ML classifier instead of a variance threshold
- [ ] Stronger defenses: beamforming randomization, dummy traffic shaping

## Ethics

Lab-only simulation for privacy education and defense research. Sensing people
without consent is a serious privacy violation — study it to defend against it.

## Installation

Sirf Python 3.9 ya us se naya chahiye, koi extra library nahi lagti.

### Windows

1. [python.org](https://www.python.org/downloads/) se Python install karo
   aur setup mein **"Add Python to PATH"** par tick lagao.
2. Is page par green **Code** button, phir **Download ZIP**. ZIP extract kar lo.
3. Extract kiye hue folder mein jao, address bar par click karke `cmd`
   likho aur Enter dabao.
4. Check karo: `python --version`
5. Chalao:

   ```bat
   python ghostsense.py
   ```

   Visual demo ke liye `demo/index.html` browser mein khol lo.

### Kali / Linux

```bash
git clone https://github.com/MalikAhsanRiaz/ghostsense.git
cd ghostsense
python3 --version
python3 ghostsense.py
```

### Usage examples

```bash
# simulation chalao
python3 ghostsense.py

# tests
python3 -m unittest discover tests

# apni asal WiFi signal par test (pehle khali kamray mein, phir chalte hue)
python3 real_wifi.py --samples 60 --interval 0.5
python3 real_wifi.py --samples 60 --threshold 2.0
```

## License

MIT — built by [Malik Ahsan Riaz](https://github.com/MalikAhsanRiaz).
See also [EvoRed](https://github.com/MalikAhsanRiaz/evored) and
[PromptWorm](https://github.com/MalikAhsanRiaz/promptworm).
