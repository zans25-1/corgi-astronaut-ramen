# Corgi Astronaut Slurping Ramen in Zero Gravity

![make.fun](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg)
![rank](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg?repo=zans25-1/corgi-astronaut-ramen&kind=rank)
![reward](https://make.fun/badge/u-anhtan7d123-corgi-astronaut-slurping-ramen-in-zero-f73bc4e8.svg?repo=zans25-1/corgi-astronaut-ramen&kind=reward)

![Preview](preview.png)

A corgi astronaut ("CORGI-1") slurps ramen in zero gravity. The bowl floats
outside the helmet, so the noodle strand is fed through a dedicated
**RAMEN PORT** hatch in the glass straight to his puckered mouth, while
escaped broth droplets orbit the cabin like tiny ringed planets. Earth
watches through the porthole; the chopsticks, egg, narutomaki, nori and
green onions are all drifting with the bowl.

## How it works

`main.py` draws the whole scene programmatically with PIL (supersampled 2x,
then downscaled) — no network, no randomness, no clock, fully deterministic.
Running it writes a square 1024x1024 PNG to `/output/entry.png`:

```sh
python3 main.py            # writes /output/entry.png
python3 main.py --preview  # also writes ./preview.png
```

See `NOTES.md` for the five concepts considered and the scoring rubric.
MIT licensed.
