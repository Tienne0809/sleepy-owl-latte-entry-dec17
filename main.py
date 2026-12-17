#!/usr/bin/env python3
"""Print the Sleepy Owl Latte recipe.

A cozy, honeyed, cardamom-warmed latte with a drowsy owl poured
in the foam. Standard library only; run with: python3 main.py
"""

RECIPE = """\
THE SLEEPY OWL LATTE
A honeyed, cardamom-warmed latte with a drowsy owl poured on top
================================================================

This is a nightcap in a cup: a short, sweet espresso softened with steamed
milk, warmed with cardamom and a whisper of cinnamon, then finished with a
free-poured owl whose eyes are already half closed. It drinks like the last
page of a bedtime story - warm, round, and quietly spiced, never bitter,
never loud.

YIELD: 1 latte, 240 ml cup (8 oz), served at 60-63 C | TIME: 6 minutes,
plus 1 minute of admiring | CAFFEINE: one double shot (decaf = nightcap)

INGREDIENTS (weigh everything; the grams are the recipe)
----------------------------------------------------------------
  Espresso, finely ground      18.0 g in, 36.0 g out (1:2 ratio)
  Whole milk, cold from fridge 180.0 g (about 175 ml)
  Wildflower honey               8.0 g (about 1 tsp, heaped)
  Ground cardamom                0.3 g (a generous pinch)
  Ground cinnamon               0.2 g (a smaller pinch)
  Fine sea salt                  0.1 g (three or four grains)
  Vanilla extract                1.0 g (about 1/4 tsp)
  Cocoa powder, for the eyes     0.2 g (a dusting, nothing more)
  Orange zest, optional          0.5 g (two thin strips, no pith)

Why these numbers: 18 g in / 36 g out keeps the shot sweet, not sharp;
180 g milk fills the cup once foam counts; 8 g honey sweetens without
flattening the coffee; spices sit below "spiced drink" - warmth, not
spice; the salt is invisible and essential, rounding honey and acidity.

EQUIPMENT: espresso machine or moka pot, 350 ml milk pitcher, scale reading
to 0.1 g, thermometer, prewarmed 240 ml wide-mouthed cup, one toothpick.

METHOD
----------------------------------------------------------------
1. Warm the cup. Fill it with hot water and set it aside. A cold cup steals
   4-5 C and tightens the foam; a warm cup keeps the owl glossy for the
   full minute it deserves.
2. Dose and pull. Grind 18.0 g fresh, distribute, tamp level. Pull 36.0 g
   of espresso in 25-30 seconds; it should pour like warm honey and smell
   of toasted hazelnut. Under 22 seconds, grind finer; over 34, coarser.
   Sweetness lives in that window.
3. Season the shot. Empty the cup, add honey (8.0 g), cardamom (0.3 g),
   cinnamon (0.2 g), salt (0.1 g), and vanilla (1.0 g). Pull the espresso
   directly over them, or pour it in and stir 5 slow circles. The heat
   blooms the spices; the honey melts into the crema instead of sinking.
4. Steam the milk. Pour 180.0 g of cold whole milk into the pitcher. Purge
   the wand, submerge the tip just below the surface, and stretch for 3-4
   seconds only - this owl needs silk, not a cappuccino's cap. Then sink
   the tip and roll the milk in a quiet whirlpool to 60 C, never past
   65 C; above that the milk sugars scald and sweetness turns flat. The
   finished milk should look like wet paint and pour in a ribbon.
5. Groom the milk. Tap the pitcher once on the counter to pop large
   bubbles, then swirl 5 seconds. A surviving bubble becomes a wart on
   the owl. No warts.

THE OWL (pour and etch, about 40 seconds)
----------------------------------------------------------------
6. Set the canvas. Tilt the cup toward you. Pour milk from 8 cm above the
   surface in a thin, steady stream into the centre, swirling gently,
   until two-thirds full and the surface is an even caramel tan: the sky.
7. Pour the body. Lower the pitcher until the spout nearly touches the
   surface. Pour a wide, slow oval in the centre - the owl's round belly.
   Keep the flow generous so the white blooms rather than streaks.
8. Pour the head. Shift a finger's width toward the far rim and pour a
   second, smaller circle overlapping the body: belly below, head above.
9. Ears. Touch two tiny milk dots at the top corners of the head, then
   drag each outward 5 mm with the toothpick. Instant ear tufts.
10. Sleepy eyes. Dip the toothpick in cocoa (0.2 g is plenty) and draw two
    short, downward-curving arcs on the head, about 2 cm apart. Curved
    down means drowsy; curved up would mean startled, and this owl is not
    startled by anything. Add one tiny cocoa triangle between and below
    them for the beak. Rest the orange zest on the saucer if using - its
    scent lifts each sip without entering the drink.
11. Wings, optional but encouraged. Drag the toothpick from each side of
    the belly inward in one smooth arc. The owl tucks in.

SERVING AND TASTING NOTES
----------------------------------------------------------------
Serve immediately, saucer underneath, spoon on the right. The first sip
should come through the owl's head, where foam, cocoa, and spiced espresso
meet. Drink within 5 minutes; after that the owl melts into a pleasant but
anonymous cloud. Pair with a butter biscuit, dark chocolate, or nothing.
First taste: warm honey and toasted nuts. Middle: cardamom like a held
breath, cinnamon far behind. Finish: clean milk sweetness, no bitter tail.
The texture is the point - liquid velvet, because the milk was stretched
for seconds, not minutes.

VARIATIONS
----------------------------------------------------------------
- True nightcap: decaf espresso, same grams, plus 5 g more honey.
- Oat version: 180.0 g barista oat milk, steam to 58 C only (oat thins
  above 62 C); skip the salt.
- Brown-butter twist: 8.0 g brown sugar instead of honey, plus 2.0 g
  melted brown butter in the cup before the shot.
- Iced sleepy owl: shot over honey and spices, stir, pour over 120 g ice,
  top with 120 g cold milk and a spoonful of cold foam as the head.
- Extra drowsy: 0.3 g more cardamom, 180 ml cup, 140 g milk - shorter,
  warmer, sleepier.

TROUBLESHOOTING
----------------------------------------------------------------
Bitter? Shot ran long or milk passed 65 C - shorten the pull, watch the
thermometer. Thin? Milk stretched too long or not rolled; aim for wet
paint. Owl streaks? Pitcher too high in step 7 - spout down to the surface.
Eyes vanished? Cocoa went on wet foam; wait 5 seconds, then etch.

A NOTE ON THE BEANS: choose a medium-roast blend with chocolate or
hazelnut notes (Brazil, Colombia, Italian-style). Light fruity roasts
fight the honey and cardamom; very dark roasts turn the finish ashy. If
the bag smells like dessert, the cup will taste like one.

Brewed slowly, poured gently, drunk warm. Goodnight, owl - see you at dawn,
or, more honestly, at the next cup.
"""


def main() -> None:
    """Print the full Sleepy Owl Latte recipe to stdout."""
    print(RECIPE)


if __name__ == "__main__":
    main()
