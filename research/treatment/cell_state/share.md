# Before using a cell model to choose compounds

**An ML methods result to share with screening teams.** Include the failed primary test, the measured-profile control and the experiment that would change the decision. The same cells and compounds recur across earlier comparisons. Treat this as one retrospective evaluation per assay.

![Each row shows the results at ranks one to five under three different assay rules. None of the first row’s choices succeeded.](choices.png)

## Suggested post

> We used ParticleGAN 0.18.0 and Google CellGemma E4B to choose five compounds per experiment. We excluded related chemical families from training. The primary combination of molecular structure and model-derived cell profiles returned zero qualifying choices in each of three laboratory screens. Hits were uncommon, so five random choices often miss too.
>
> A more useful lesson came from the controls. In bone, removing the structure term found two of three low formation-marker readings. A measured profile did equally well. In neuron cultures, checking six measurements directly on the first run identified two repeatable hits. We’re keeping those measurements in the decision. These are assay results. The tests cannot establish patient benefit.

## What the figure shows

- **[Airway growth](README.md)** required a high growth reading at the chosen concentration. Eleven of 115 compounds had high growth at one or both concentrations. Five random choices, including random concentrations, would miss 73% of the time.
- **[Bone formation warnings](https://github.com/difflabai/osteoporosis-perturb-gan/blob/bc1385f/research/treatment/cell_state/performance.csv)** used a separate laboratory. Three of 74 readable alkaline phosphatase measurements were low. Five more were missing. Random choices would miss 58–82% of the time depending on how missing readings turn out. This is a potential harm signal.
- **[Neuron and glia counts](https://github.com/difflabai/alz-perturb-gan/blob/2ff59d1/research/treatment/cell_state/performance.csv)** required a joint result in at least two later runs of a rat-cell experiment. Eight of 225 compounds qualified. Two lacked enough later observations to exclude success. Random choices would miss 80–83% of the time.

These are three different questions. Keep the denominators separate. The first row was primary. Each dot is the result at that rank within the displayed rule. The full tables include the additional text, assay and profile controls. The [chance estimates](decision.py) were added after scoring, with five distinct compounds per list. They describe scarcity. They are not significance tests.

**What would change the decision?** A new, prospectively fixed screen with more qualifying families, measured exposure, functional confirmation and a gain over both chemistry and the same method with measured cells. Do not choose the best-looking secondary result on these data as the next benchmark winner.

[Protocol](PROTOCOL.md) · [Sources and replay](REPLAY.md) · [Download the figure](choices.png)
