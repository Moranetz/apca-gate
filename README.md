# apca.py, a contrast gate that does not lie in the dark

<img src="docs/pass.jpg" width="440" alt="An eye chart in grey letters on dark blue reading CAN YOU READ THIS? PROBABLY, NOT FOR LONG, AND NOT AT NIGHT. A blue prize ribbon on it says PASS 4.52.">

<sub>The letters are `#868686` on `#1a1f2b`, the pair described below.</sub>

[![tests](https://github.com/Moranetz/apca-gate/actions/workflows/test.yml/badge.svg)](https://github.com/Moranetz/apca-gate/actions/workflows/test.yml)

The usual web standard asks for a contrast score of 4.5. Grey #868686 on a dark blue background scores 4.52, so a designer can tick the box and move on. APCA, a newer model of how people see contrast, gives the same pair 35.6 and asks for 60 when the text is meant to be read. On white, the same passing score is worth about twice as much.

This is one Python file for anyone building a dark screen. It prints both scores side by side and fails the pair that misses your level, so the disagreement is hard to scroll past. I ran it on WeighIt, my own app, and its small captions failed. My first lighter colour passed the old rule and failed the new one again.

APCA is a proposal, and a pass from this tool certifies nothing. It also can't account for a cheap screen, or for tired eyes.

`apca.py` prints the APCA value (Lc) for a text colour on a background with the WCAG 2 ratio beside it, and exits 1 when a pair misses the level you asked for. It has no dependencies and is tested on Python 3.10 to 3.14.

## Run it

You need Python 3.10 or newer. Download the one file, then give it two colours:

```
curl -O https://raw.githubusercontent.com/Moranetz/apca-gate/main/apca.py
python3 apca.py "#868686" "#1a1f2b" --require 60
```

```
#868686 on #1a1f2b
  APCA    Lc -35.6  (light text on dark)
  clears  Lc 30, absolute minimum for any text: placeholder, disabled and spot text only
  WCAG 2  4.52:1  PASS at 4.5:1
  ** DISAGREEMENT: passes WCAG 2 at 4.5:1, under the APCA minimum for content text (Lc 60).
  gate    needs Lc 60 -> FAIL
```

The first colour is the text and the second is the background. Lc is negative for light text on a dark ground, and the gate compares its magnitude.

To check a whole palette, list the pairs in a JSON file and pass it with `--tokens`. Add `--require 60` to set a level for pairs that don't have their own:

```
python3 apca.py --tokens tokens.example.json
```

```json
{
  "pairs": [
    { "label": "body text on base surface", "text": "#DEDEDE", "bg": "#121212", "require": 75 },
    { "label": "secondary label on card",   "text": "#748fb4", "bg": "#1a1f2b", "require": 60 }
  ]
}
```

`tokens.example.json` in this repository has four pairs, and two of them fail on purpose, so the command above exits 1.

| Exit code | Meaning |
|---|---|
| 0 | every pair with a `require` level cleared it |
| 1 | at least one pair fell short |
| 2 | the input could not be read, or no pair had a level to meet |

Colours are `#RGB` or `#RRGGBB`. Alpha is rejected, because the result would depend on what sits underneath.

## What the false pass costs

Greys on a `#1a1f2b` ground, with one light-mode row for comparison:

| Text on ground | WCAG 2 | APCA | Reading |
|---|---|---|---|
| `#767676` on `#ffffff` | 4.54 : 1 | Lc 71.6 | passes AA on white, 3.4 short of the body-text minimum |
| `#868686` on `#1a1f2b` | 4.52 : 1 | Lc -35.6 | passes AA, clears only the placeholder floor |
| `#9c9c9c` on `#1a1f2b` | 6.00 : 1 | Lc -46.8 | passes AA, headline sizes only |
| `#c0c0c0` on `#1a1f2b` | 9.05 : 1 | Lc -66.6 | passes AAA, still under the body-text minimum |
| `#cfcfcf` on `#1a1f2b` | 10.57 : 1 | Lc -75.5 | the first grey that clears body text |

The same 4.5:1 is worth Lc 72 on white and Lc 36 on this ground. Reaching Lc 75 with grey text takes 10.6:1 here, 11.7:1 on `#121212` and 12.9:1 on pure black.

## In a Swift app

`swift/APCA.swift` is the same calculation in one file. Copy it into an app and call `APCA.lc(text: 0x868686, background: 0x1a1f2b)`. It is checked against the same 512 reference values:

```
swiftc swift/APCA.swift swift/main.swift -o apca-swift && ./apca-swift tests/reference_apca_w3_0.1.9.json
```

## The ladder

Levels and wording are condensed from the APCA use-case levels published by its author. Font sizes assume a Helvetica-like face.

| Level | Use |
|---|---|
| Lc 90 | preferred level for body text, 14px/400 and up |
| Lc 75 | minimum for columns of body text at 18px/400 |
| Lc 60 | minimum for content text you intend people to read, 24px/400 or 16px/700 |
| Lc 45 | minimum for large headline text, 36px/400 or 24px/700 |
| Lc 30 | absolute minimum for any text: placeholder, disabled and spot text only |

Under Lc 30 the script reports the pair as unusable for text at any size.

## A real one

[WeighIt](https://github.com/Moranetz/WeighIt) is my own app. Its small captions scored Lc 32 on the first, nearly black sky, and Lc 26 after the sky turned blue. A lighter colour that passed WCAG 2 at 5.3:1 still only reached Lc 50. `#C9BEB2` reaches 61.

## Screens for the evening

`night.py` asks how much blue-ish light a colour pair could lose before it stops being readable:

```
python3 night.py "#000000" "#ffffff"
```

```
now        Lc 106.0, estimated night light 0.9000 (full white screen = 1)
could be   #000000 on #ffbf00, Lc 75.3, 4.9x less
```

The contrast half matches the reference below. The light half is an estimate from a textbook model of the eye and typical phone colours. Use it to compare two palettes. It can't tell you what a screen does to anyone's sleep.

## How it is verified

The expected values come from `apca-w3` 0.1.9, the reference JavaScript package. None were produced by this script.

- `python3 apca.py --selftest` computes ten pairs and compares them to the reference at a tolerance of 1e-9. Eight are the test vectors shipped in the package's own test file. It exits 1 on any mismatch.
- `tests/reference_apca_w3_0.1.9.json` holds 512 pairs generated by running the package with `tools/gen_reference.mjs`: a grid of greys in both polarities, arbitrary colours, and near-black pairs where the soft clamp applies. The test suite requires this file to match on every pair.
- CI runs the suite on Python 3.10, 3.12 and 3.14. A second job installs `apca-w3` from npm, regenerates the 512 values and fails if any differs from the committed file by more than 1e-9. The tolerance exists because `Math.pow` is not bit-identical across Node versions.
- The numbers in the tables above are parsed out of this README by the tests and recomputed.

```
python3 -m pip install pytest
python3 -m pytest
```

## Detail

Implements APCA-W3 0.1.9 (`0.0.98G-4g-base-W3`) by Andrew Somers / Myndex, for sRGB hex colours. It does not implement the font size and weight lookup table, alpha blending, or the Display P3 and Adobe RGB inputs that `apca-w3` offers.

The disagreement flag is printed when a pair reaches 4.5:1 and stays under Lc 60.

APCA is licensed by its author for use with W3/AGWG guidelines. This is an independent implementation for checking your own tokens, and a pass from it is no certification of conformance.
