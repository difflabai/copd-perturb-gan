# Reproduce the PANTHEON calculation

The scripts use the [paper PDF](https://pulmoclear.in/studies/5.pdf), page 5, Figure 3 and the two reported annual totals. Its SHA-256 is locked in the [plan](PROTOCOL.md). Use Python 3.11 with PyMuPDF 2.2 for the vector check. Use Pillow 13.0.0 and Poppler 26.01.0 for the independent raster check and matplotlib 3.10.9 to redraw the summary. Keep the PDF outside the repository. From this directory set `PDF` to that file and run

```sh
python -B pantheon.py "$PDF"
python -B counts.py "$PDF"
python -B raster.py "$PDF"
python -B -m unittest test_pantheon
python -B figure.py
```

The first three commands verify the committed tables. Append `--write` in a separate checkout to build them. The tests use only the repository tables and standard library. The plotting script redraws the chart.

1. [Vector extraction](pantheon.py) checks curve colors against the legend, risk counts against text and all axis elements against the expected scale. Read from left to right, interpolating between x ticks and using the last y at each step. Divide vertical distance from the top tick by plot height for cumulative probability. [Axes](axes.csv) show minor backward segments in two traces (largest 0.203 points, less than one line width). Use the running maximum of horizontal position at those segments, without moving the response up or down. No ordinate reversed. End positions extend beyond day 360. [Milestones](milestones.csv) retain the reading bounds and numbers at risk by arm and event order.
2. [Raster extraction](raster.py) independently renders page 5 at 720 dpi with Poppler. Locate the tick centers from dark pixels and the curve centers from red or blue pixels in three columns around each tick. Compare with the vector estimates only after extraction. At day 30 the blue line in the third panel was indistinguishable under the red line. Retain missingness. [Raster table](raster.csv)
3. [Additional count check](counts.py) uses the [interval assumptions](COUNTS.md) fixed after the first curve calculation. For the first event alone, bound the survival ratio between consecutive readings. Use the full reading limits on both endpoints separately. Round lower limits down and upper limits up, allowing wider bounds than integer rounding toward the feasible set. Retain the maxima imposed by falling risk counts. [Intervals](intervals.csv) · [Per-arm limits](limits.csv) · [Gap limits](counts.csv). The last drawn values correspond roughly to days 379 and 377. The smaller upper limit on the number with any event assumes this covers the annual count window. Fractions for components of signed differences can exceed one if the other component has the opposite sign.
