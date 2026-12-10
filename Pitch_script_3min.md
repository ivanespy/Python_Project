# Nature's Ecosystem: 3-minute pitch script

**Before you start:** run `python main.py`, type **28** in the seed field, press **Use seed**, set the speed to **10**, and leave it paused. Open `Ecosystem_pitch.pptx` in a second window.

**The rule for these 3 minutes:** the program is the product, and the slides only set it up. Spend about half the time in the live app.

---

### 0:00–0:20 · Slide 1: the hook
> "Most games script their animals. In mine, nobody does.
> This is a world of 400 cells with grass, rabbits and foxes, and only **four rules**.
> Everything you're about to see, the booms, the hunts, the crashes, isn't written anywhere in the code. **It emerges.**"

### 0:20–0:40 · Slide 2: the four rules
> "Grass regrows. Rabbits eat grass and breed when they're well fed. Foxes eat a rabbit next to them and breed when they're well fed. And living costs one energy every tick. At zero, you die.
> That's the whole game. Let me show you what those four rules do."

**→ Switch to the app.**

### 0:40–1:55 · LIVE DEMO (Slide 3 behind you), in two separate parts

**Golden rule: never press Add rabbit or Add fox in seed 28.** Adding an animal picks its cell with the game's own generator. That uses up random numbers and shifts every choice after it, so the world branches off. Part 1 shows that the replay is exact. Part 2 shows how you can change the story, in a different world.

**Part 1: Replay (seed 28, only Play / Pause / Step / Reset)**
1. **Play.** "Rabbits explode while there's grass… the field turns brown… and now the foxes catch up." Point at the graph: "This curve is drawn live. Nobody wrote it."
2. **Pause around tick 90, then Step to tick 100.** Read the status line: **69 rabbits, 2 foxes**.
3. **Reset.** The same 5 rabbits and 3 foxes reappear on the same cells. **Play, Pause, Step to tick 100: 69 rabbits, 2 foxes again.**
   > "Same seed, same story, tick for tick."

| Seed 28, untouched | tick 25 | tick 50 | tick 75 | tick 100 |
|---|---|---|---|---|
| rabbits / foxes | 20 / 3 | 32 / 1 | 53 / 1 | 69 / 2 |

**Part 2: Rewrite (seed "wild")**

4. Type **wild**, press **Use seed**, then **Play**.
   > "In this world the foxes die out by tick 40, and the rabbits start eating the field bare."
5. When there are **45+ rabbits (around tick 100 or later)**, press **Add fox three times**.
   > "Now I rewrite it."

   Within 4–5 seconds the orange line climbs, the rabbit line falls and the green comes back.
6. > "This isn't the 'wild' world anyone else gets anymore. My clicks used the generator too, so the story branched. The exact numbers depend on the tick I clicked, but the effect doesn't."

*Why this works whenever you click:* I tested 172 runs that added 3 foxes at random moments after tick 90. In 170 of them there were fewer rabbits 40 ticks later. In all 172, the foxes took hold and the grass came back. In seed 28, the same three clicks can do almost nothing if they land after tick 150, when the rabbits are already crashing.

**→ Back to the slides.**

### 1:55–2:10 · Slide 4: seeds
> "That's the seed. Like Minecraft, every world has one. The game owns its own random generator, and every decision asks it in the same order: where animals start, every step, every hunt, every birth. Send a friend the word 'rabbits' and they get your exact world, as long as nobody plays god in it."

### 2:10–2:30 · Slide 5: proof
> "Here's seed 28 over 300 ticks. Rabbits go **from 5 to 70** in under a hundred ticks. Foxes follow, peak at 15, and eat 162 rabbits. Then they starve, and the rabbits come back. That's the classic predator–prey cycle, and nobody coded it.
> It's also balanced: in **82 of the first 100 worlds**, both species are still alive after 300 ticks."

### 2:30–2:50 · Slide 6: under the hood
> "Under the hood: a five-step tick algorithm. It loops over a copy of the animals, so a rabbit eaten mid-tick never moves, and a Tkinter timer keeps the window responsive.
> Five of my own classes. Rabbit and Fox inherit from Animal, and the loop just calls `animal.act()`.
> A 2D grid of regrow countdowns, and a dictionary of lists that feeds the graph.
> And matplotlib embedded live inside the Tkinter window."

### 2:50–3:00 · Slide 7: close
> "Next: wolves, which just plug into the species registry, then seasons, and a seed gallery that also records when you added animals, so even a rewritten world replays exactly.
> **Pick a seed. Watch a world.** Thank you!"

---

**If you're running long:** skip Slide 4. The Reset step in the demo already proves the seed.
**If the demo misbehaves:** go straight to Slide 5. It's the same seed-28 run, so the story still works.

**Why seed 28?** It was already the seed in your original deck and screenshot, so I checked whether it deserves the spotlight. Out of seeds 1–300, only 24 tell the full story (a rabbit boom of 60+, 10+ foxes at their peak, a comeback of 20+, and both species alive at tick 300). Seed 28 is one of them, with the joint-highest fox peak of those 24 (15). The word seed "rabbits" also tells the full story (58 rabbits at the peak, 15 foxes, a comeback of 47), which is why the seeds slide uses it as the example.

All numbers were checked against the real program (seed 28, 300 ticks: peak of 70 rabbits at tick 97, 15 foxes at peak, 162 rabbits eaten; seeds 1–100: both species alive after 300 ticks in 82 of them).
