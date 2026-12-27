# Overwound

A 3D racing game about tin wind-up toys on a toymaker's bench at night. Runs in the browser on phone and desktop. No install, no engine, no store-bought assets.

![Overwound](public/icons/share.jpg)

**Play:** https://overwound.vercel.app

Hold **Wind** in a corner and the toy slides while its spring tightens. Let go for a boost. Hold too long and the spring slips.

| | Gas | Steer | Wind | Brake |
|---|---|---|---|---|
| Phone | Gas button | Left slider | Roll onto the dial | Brake button |
| Keyboard | W or Up | A D or arrows | Space | S |

On iPhone, use Share, then Add to Home Screen, to play full screen and offline.

## How it is built

- `public/js/sim.js` driving, rivals and rules. No graphics, so it runs in Node for tests.
- `public/js/view.js` materials, toys, particles, camera and post effects, on three.js.
- `public/js/audio.js` the score and every sound effect, synthesised live.
- `public/js/main.js` input, menus, HUD and layouts.
- `art/` the scripts that model, paint and light everything, using Blender's Python module.
- `tests/` balance, steering and control response checks. Try `node tests/balance.mjs`.

Run `python3 build.py` before pushing a change to `public/`, so players' offline copies update.

## Credits

three.js and meshoptimizer (MIT). Fonts: Shrikhand and Barlow Condensed (SIL Open Font License).
