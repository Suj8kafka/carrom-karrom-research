# Design rationale

The published redesign emphasized a small package, legibility on older displays, and access to local play. The author describes using original Figma artwork and restrained visual effects, alongside pass-and-play and AI modes. The questions below can guide follow-up evaluation of those choices. [Preprint, Section 3](https://doi.org/10.5281/zenodo.24742185)

The author reports exporting artwork at the lowest resolution judged crisp, using a restrained palette for older displays, and maintaining local and AI modes that could be played without matchmaking. The published results describe the shipped APK footprint and sampled runtime PSS, with gameplay memory increasing in both device configurations. The design intent and artifact measurements support a discussion of trade-offs. Usability or accessibility benefits still require a play study. [Preprint §§3 and 5](https://doi.org/10.5281/zenodo.24742185)

| Area | Question | Evidence to record |
| --- | --- | --- |
| Turn interaction | Can a player tell how to aim, set force, and release a shot? | Interaction sequence, learnability observations, and errors |
| Visual clarity | Are the board, pieces, and current turn legible on the sampled displays? | Captures from the tested display configurations and notes |
| Asset budget | What detail or animation can be simplified while preserving useful feedback? | Build diffs, asset size, and runtime observations |
| Compatibility | What graphics and input behavior does the game need across sampled hardware? | Install, launch, and match-entry outcomes by device |

For each decision, record the alternatives considered, the reason for selection, the build or mockup where it appears, and any observed consequences. Mark a rationale as retrospective when it was reconstructed later.
