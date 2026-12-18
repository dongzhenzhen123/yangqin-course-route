# Yangqin course route

When a pitch is playable at two places on your yangqin, the closer choice for the next strike can leave a longer reach later in the phrase. Enter the sounding pitches, assigned hands and measured strike positions to find the lowest total straight-line travel for the whole passage. Runs offline with Python 3.8+.

```sh
python route.py phrase.json
python -m unittest -v test_route
```

In the sample, the right hand plays A3, D4 and G4. Going through position A for D4 takes 28 cm (20 → 32 → 48). Going through B takes 60 cm (20 → 64 → 48). The left hand travels 5 cm from its supplied start to C5, giving 33 cm for both hands. The sample uses an illustrative chart. Use your own instrument's course map to check the pitches and octaves. [Compare two bridge positions in the browser](https://chineseinstrumentguide.com/resources/practical-guides/yangqin-duplicate-note-bridge-position-practice-planner.html)

## Measure a passage

1. Pick a fixed origin on the instrument. Under `courses`, map each sounding pitch to its labeled strike points, using horizontal and front-to-back coordinates in centimetres. Negative coordinates work if your origin is near the center. Reuse pitch labels consistently.
2. List each strike in `phrase` as a hand and pitch, in playing order. Repeated notes are separate strikes. Enter the hand assignments from your sticking. You can exclude a position from the chart if its timbre or clearance makes it unsuitable for this exercise.
3. Supply `start_cm` for a hand if you know its position before the passage. An omitted start makes its first strike free to choose. Each hand retains its last position while the other plays.

The output gives the selected course for every strike and the travel in centimetres for each hand. The program keeps the lowest accumulated distance for each candidate course at each step, then traces the selected route backward. Equal costs use course labels to break ties. Check hand crossings, vertical clearance, tone and tempo on the instrument before settling on a route. Code, example and tests are MIT licensed.
