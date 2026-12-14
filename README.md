# songs

The World Revolving (ish) — a 2:30 tune in D minor at 160 BPM, made for Isaac.

- Live page: <https://isaacdasigma.github.io/songs/>
- MIDI: [`midi/the-world-revolving-ish.mid`](midi/the-world-revolving-ish.mid) — 49,684 bytes, 150.00 s

The page is a single `index.html` with no build step. It loads the MIDI player
([html-midi-player](https://github.com/cifkao/html-midi-player), built on
[@magenta/music](https://github.com/magenta/magenta-js/tree/master/music)) from a CDN only
when you press Play. It does not autoplay.

## Make the MIDI

The tune is written by a standard-library Python script. It writes the `.mid` file next to itself.

```sh
cd tools
python3 make_song.py    # prints 49684 bytes and 150.00 s = 2:30.00
mv the-world-revolving-ish.mid ../midi/
```

## Sections

| Section | Bars |
|---------|------|
| intro | 1–4 |
| A theme | 5–20 |
| B theme | 21–36 |
| A | 37–52 |
| bridge | 53–60 |
| C | 61–76 |
| final A | 77–92 |
| outro | 93–100 |

## Tracks

lead, comp, bass, bell, drums (MIDI channel 10).
