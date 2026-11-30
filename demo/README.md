# Demo

Recorded solver games and the scripts that turn them into a video.

| File | What it is |
|---|---|
| `demo.mp4` | the depth 3 game: seed 29, score 61020, 2838 moves, reaches 4096 |
| `game.json` | every move and board of that game |
| `demo_depth2.mp4` | a depth 2 game: seed 3, score 52920, 2406 moves, reaches 4096 |
| `game_d2.json` | every move and board of that game |
| `preview.gif` | the depth 3 game in 16 seconds, used in the main README |
| `record.py` | plays one solver game and saves it as json |
| `render.py` | turns a json recording into an mp4 |

Both games are among the best of their agent, not typical ones.
Typical numbers are in the [main README](../README.md#results) and in [`results/README.md`](../results/README.md).
Both use the snake score, so they are games of the agents "d3 snake only" and "d2 snake only" ("depth 3, snake" and "depth 2, snake" in the paper).

Run from the repository root.

```
python3 -m demo.record --depth 3 --seed 29 --out demo/game.json
python3 -m demo.render demo/game.json demo/demo.mp4 --seconds 45
```

`record` needs no packages. The depth 3 game above took about 20 minutes to play, the depth 2 game about 15 seconds.
`render` needs pillow and the ffmpeg program.

The json files are also used outside the demo. `experiments.timing` takes its boards from `game_d2.json`. `experiments.verify` replays all of `game_d2.json` and the first 60 moves of `game.json`.
