# Brewed to Perfection: A Sleepy Owl Barista's First Latte Art

[![make.fun · u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/Tienne0809/sleepy-owl-latte-entry-dec17/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/Tienne0809/sleepy-owl-latte-entry-dec17/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

A cozy storybook picture, drawn entirely in code: a tiny sleepy owl
barista in a teal apron pours steamed milk from a steel pitcher into a
big coral mug, revealing a hilariously crooked cream heart on the
coffee - one lobe huge, the other tiny, leaning hard with a drippy
tail. One eye is wide and shiny, the other is half-shut under a heavy
lid, Zzz drift over its ruffled head, and a hand-lettered sign on the
counter announces "FIRST LATTE ART!".

## How to run

```sh
python3 main.py
```

That writes `entry.png` (1024x1024 PNG, well under 1 MiB) to
`/output/entry.png` when that directory is available, and always
beside the script as `./entry.png`. Python 3, standard library only -
no installs, no network, no image libraries. The whole render takes
about a second on a typical machine.

## How it is drawn

- A small scanline rasterizer (spans, rotated ellipses, polygons,
  stamped-circle strokes for lines, beziers and arcs, elliptical
  clipping) renders the scene at 2048x2048.
- A 2x2 box downscale to 1024x1024 gives clean anti-aliased edges.
- The PNG is encoded by hand with `zlib` and `struct`.
- Fully deterministic: same bytes on every run.

## The scene

Warm cream-and-peach cafe with a round morning window (sun, hills,
plant on the sill), sun rays, bunting and a glowing hanging lamp. The
owl stands on the wooden counter - ear tufts, ruffled feather spikes,
cream belly, blush cheeks, tiny open beak of concentration, apron
with pocket, stitching and a pink heart patch, one wing stretched out
gripping the tilted pitcher. A white milk stream arcs into the mug,
where the crooked heart floats on rich brown coffee, with steam
curls, sparkles and a stray foam blob for good measure.

## Files

- `main.py` - draws the picture and writes `entry.png`
- `entry.txt` - short caption describing the picture
- `LICENSE` - MIT
