# Lacuna

A puzzle adventure for phones, in the spirit of Myst and Riven. Somebody has cut a word out of the island of Thole: out of its stones, its bells and its water. You mend inscriptions. Find out what it was.

**Play:** https://updownupdown.github.io/lacuna/ (hold the phone sideways, headphones help, install it from the browser menu for full screen)

Drag to look around, tap to move or touch. Carvings you tap are kept as rubbings in your notebook. The notebook never explains them.

## How it is made
- Every place is a 360 degree picture rendered with Blender from scripts in [`art/`](art). There are no imported models or textures.
- The sea is live: each outdoor picture has a companion map of heights, and the water is poured into it by a shader, so the tide can rise and fall while you look around ([`viewer.js`](public/src/viewer.js)).
- All sound is synthesised in the browser ([`audio.js`](public/src/audio.js)).
- Plain JavaScript, no build step and no dependencies.

## Tests
`npm test` proves that every puzzle has exactly one answer and enough evidence, plays the game to the end in several orders, and checks that nobody can be stranded. It runs before every deploy.

`docs/SPOILERS.md` holds the full story and every solution.
