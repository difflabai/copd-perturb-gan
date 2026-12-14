# Held-family predictions

[Decision and endpoint specification](PROTOCOL.md) · [Image inputs](INPUTS.md) · [Fitting code](kernels.py) · [Disease readouts](panels.py) · [Choices](choices.py)

The common script fits each disease separately. All matching, family construction and label restrictions occur before prediction. The graphs span 62 airway parents in 40 families, 133 neuron parents in 122 families and 114 bone parents in 96 families. The largest connected components have 12, 8 and 5 members respectively. No external bone measurement or later neuron repeat is loaded here.

Average precision will use the registered rank order with ties broken by key. This matters for the constant training mean in the bone transfer. We also report tie-grouped precision as a sensitivity. For thresholds with uncertain readings, retained ranks use the plotted mean and slot counts use the interval. Lower and upper yields assume that all uncertain selections fail or succeed.

Use [forecasts.csv](forecasts.csv) for held predictions and [comparators.csv](comparators.csv) only for exploratory projections. The latter includes extra compounds with no response, drawn from the three programs, keeping all relatives out of the training pool for their own predictions. A prediction outside a library is never a confirmation. [subsamples.csv.gz](subsamples.csv.gz) keeps 20 draws at each partial training size, rounding up the number of families. The omission sensitivity removes the nearest chemical neighbor after excluding the query family, with ties broken by parent key. The exact and seven-source subsets are refitted from scratch.

Use the same instructions from this directory for all three projects. Set AIRWAY, BONE and NEURON to the respective repository roots. Set BLAS and OpenMP threads to one for identical floating-point replay. Run without `--write` to check the frozen outputs. The tests include changing all outcomes in a query's family and every external label to a large number and checking that the forecasts are identical.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B choices.py copd "$AIRWAY"
python -B choices.py osteo "$BONE"
python -B choices.py alz "$NEURON"
python -B -m unittest test_models
```
