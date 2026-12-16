---
name: figures
description: Make or review a chart, plot or other figure so that it is simple, readable by people with colour-vision deficiencies, and reproducible. Use whenever code creates or changes a figure, and when the researcher asks for feedback on one.
---

# Figures

## Before drawing

1. Say in one sentence what the figure must show, and which part of the research design it serves. If you cannot, ask the researcher before drawing anything.
2. Choose the simplest form that shows it: a bar chart for comparing amounts, a line chart for change over time or across ordered values, a scatter plot for the relation between two measures, a table for a few exact numbers. Each figure has one message; if there are two, make two figures.
3. For a main result, show the design: put the groups that the research question compares next to each other on the same axis, with the other conditions in colour or in panels (Experimentology 15.1.1 and 15.1.2, https://experimentology.io/015-viz.html#principle-1-show-the-design).

## Show the data and the uncertainty

- Show the individual observations, or their distribution, together with the summary (Experimentology 15.1.3, https://experimentology.io/015-viz.html#principle-3-show-the-data).
- Say in the caption what every error bar is (standard error, 95% confidence interval, bootstrapped interval, range over runs) and over which unit it is computed: texts, authors, annotators, prompts, model runs. The unit is the one the claim is about (design-review A5).
- For results from models, show the variation across runs, prompts or models when there is any (M10).

## Colours

- Categories: use the Okabe-Ito palette, which stays distinguishable for the common forms of colour blindness: #E69F00 orange, #56B4E9 sky blue, #009E73 bluish green, #F0E442 yellow, #0072B2 blue, #D55E00 vermillion, #CC79A7 reddish purple, #000000 black. Use no more than five categories in one figure; group the rest as "other" or split the figure.
- Ordered values (a scale from low to high): viridis or cividis. Values around a midpoint: a diverging palette that is safe for colour blindness, such as ColorBrewer's RdBu or PuOr.
- Never use rainbow or jet colour maps, and never let red against green carry the meaning.
- Do not rely on colour alone: add a second cue (marker shape, line style, or a label next to the line or bar).
- You can get these palettes in Python with `matplotlib.style.use("tableau-colorblind10")`, `seaborn.color_palette("colorblind")`, `cmap="viridis"`, or the hex values above, and in R with `palette.colors(palette = "Okabe-Ito")` (base R 4.0 or later) or `scale_colour_viridis_d()` / `scale_fill_viridis_c()` in ggplot2.
- Define the palette once, in one place in the code, and reuse it, so that one category has the same colour in every figure of the paper.

## Keep it simple

- No 3D, no shadows, no background images, no decorative gridlines; light grey gridlines only where they help reading values.
- No pie or donut charts with more than three slices, no dual y-axes, no stacked bars when the reader must compare the middle segments.
- Bar charts start at zero. Panels that are compared share the same axis scales.
- Label axes in words, with units. Label lines and bars directly instead of using a legend where possible. Order categories by value or by a meaningful order, not alphabetically by default.
- Size the figure for its place in the paper: the venue's column or text width (for example, the ACL templates have two columns), and text of at least 8 pt at that size.
- The caption, written by the researcher, says what the figure shows and where the data come from. Do not write interpretations into the figure title.

## Save and check

- Save from code to results/figures/, as PDF or SVG (vector) for the paper and PNG at 300 dpi for previews and slides, with a fixed size in inches or centimetres; add a "# -> Figure ??" comment and a row in "Results map" in README.md.
- Check the saved file in greyscale, and if possible with a colour-blindness simulator (for example the free Color Oracle). Report whether every category can still be told apart.
- When reviewing a figure, list what breaks the points above, most serious first, and propose changes; do not redraw it until the researcher agrees.
