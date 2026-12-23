# InfraRush

Open [prototype.html](prototype.html) directly or run `npm run dev` from the Dorai project root and open the homepage or `/game`. Pick a track or mix both. The checklist supports search, difficulty and completion filters. On smaller screens, tap **Checklist**.

- **Code Carousel** hides complete Python lines. Indentation is provided. Tab between the blanks.
- **Bug Hunter** changes one line. Select it and type the corrected line.

Press **Ctrl + Enter** or **⌘ + Enter** to run four cases. Replay with the circular arrow. Each first clear per mode earns 100 XP, reduced to 90 with a hint or zero after revealing the answer. Manual checklist changes do not award XP. Drafts, timers, XP and separate checklists are saved in browser storage. The standalone file and the hosted page have separate saves.

The first run loads Pyodide from jsDelivr. If it is unavailable, the reference check compares text and cannot grade alternate solutions or award XP.

## Practice tracks

| Distributed systems | ML infrastructure |
| --- | --- |
| Write quorum, read repair, vector clocks, Raft commit index | Epoch sharding, padding waste, point-in-time features, pipeline critical path |
| Hash ring lookup, retry schedule, token bucket, sliding window limit | Gradient accumulation, weighted all-reduce, gradient buckets, pipeline balancing |
| Idempotent replay, consumer offsets, watermarks, checkpoint barriers | KV cache blocks, GPU placement, dynamic batching, continuous decoding |

These are deterministic simulations using small inputs. Each prompt defines the assumptions for that exercise.

## Editing the game

Edit [cards.py](game-src/cards.py) for prompts, reference functions, one-line bug variants and expected outputs. Keep titles unique and stable because they identify saved progress. The interface lives in [game-src](game-src).

Run `python3 game/game-src/build.py` from the repository root after editing. It runs the trusted reference solutions, verifies every bug fails a case and generates the self-contained HTML used by Astro. Commit the generated file with its sources. Run `npm run build` to check the integrated site.
