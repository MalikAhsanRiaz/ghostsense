# 👻 GhostSense Lab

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

## Roadmap

- [ ] Real CSI capture with commodity WiFi hardware (e.g. ESP32 / Nexmon)
- [ ] Counting people and recognizing activities, not just presence
- [ ] ML classifier instead of a variance threshold
- [ ] Stronger defenses: beamforming randomization, dummy traffic shaping

## Ethics

Lab-only simulation for privacy education and defense research. Sensing people
without consent is a serious privacy violation — study it to defend against it.

## License

MIT — built by [Malik Ahsan Riaz](https://github.com/Malik-Ahsan-Riaz).
See also [EvoRed](https://github.com/Malik-Ahsan-Riaz/evored) and
[PromptWorm](https://github.com/Malik-Ahsan-Riaz/promptworm).
