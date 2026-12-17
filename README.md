[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/afox63375-maker/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/afox63375-maker/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

# It Wasn't Me

A one-frame picture-book gag: a big orange tabby is caught sitting on a
computer keyboard, one paw raised in a "wasn't me" gesture with the toe
beans showing, the other paw still planted on the glowing keys. Its huge
sideways-glancing eyes, raised brows and tiny "o" mouth sell the innocent
denial, underlined by a speech bubble: "ME? NO!"

Behind the cat, the monitor shows the evidence — three lines of typed
gibberish (`ASDFJKL;;;`, `QWERTYUIOP`, `ZXCVBNM;;;`) — and the funny
twist: a red "DELETE ALL FILES?" dialog with a paw-shaped cursor hovering
over the YES button.

## Why it reads at thumbnail size

- One dominant subject: the cat's head fills the centre-left of the frame
  with bold ink outlines and flat, high-contrast colours.
- The story is told by three oversized props only: raised paw, keyboard
  across the whole bottom edge, and the monitor in the upper right.
- All text is set large in a chunky bitmap face, so "ME? NO!", the
  gibberish and "DELETE ALL FILES?" survive shrinking.
- Warm background against the dark keyboard and monitor frame keeps the
  silhouette separated at any size.

## How to run

Python 3, standard library only (no Pillow). The scene is rasterised into
a bytearray with hand-written shape helpers and a 5x7 bitmap font, then
written as a 1024x1024 PNG using `zlib` + `struct`.

```sh
python3 main.py
# writes output/entry.png

MAKEFUN_OUTPUT_DIR=/path/to/out python3 main.py
# writes /path/to/out/entry.png
```

The output is deterministic: repeated runs produce byte-identical PNGs.
