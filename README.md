# Grandpa Napping Through His Surprise Birthday

[![make.fun · u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401](https://make.fun/badge/u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401)
[![make.fun rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401/cafor01/grandpa-birthday-nap/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401)
[![make.fun reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401/cafor01/grandpa-birthday-nap/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-grandpa-napping-through-3e695401)

A warm, flat-color 1024x1024 illustration: Grandpa is fast asleep in his big red
armchair, serene with closed eyes, an open snoring mouth, slipped glasses, a
tilted party hat and hands folded on his belly. Three thick Z strokes rise from
his head. Around him the family throws his surprise birthday: on the left a
woman tiptoes in, leaning toward Grandpa with a two-layer cake and five lit
candles, her mouth wide open in a shout; on the right a man freezes
mid-confetti-throw with wide eyes and a vertical index finger pressed to his
lips in a "shh". Bunting, corner balloon bunches, a wooden floor and a rug
complete the scene. No text appears except the three Z shapes.

## Run

Stdlib only (Python 3), no network and no dependencies:

```sh
python3 entry/main.py                 # writes /output/entry.png
python3 entry/main.py work/preview.png
GRANDPA_OUTPUT=out.png python3 entry/main.py
```

The output path can be passed as `argv[1]` or via the `GRANDPA_OUTPUT` / `OUTPUT`
environment variables; the default is `/output/entry.png`.

## Validation

- Rendered twice in separate runs: byte-identical SHA-256.
- Format: RGB PNG, 1024x1024, 8-bit, under 1 MiB.
- Deterministic: pure stdlib raster drawing, no randomness, no timestamps.

## Claim

No score is claimed for this entry.
