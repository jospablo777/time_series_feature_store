# The presentation and the tutorial

This folder has the source of our [website](https://jospablo777.github.io/time_series_feature_store/). We write in the `.qmd` files, and [Quarto](https://quarto.org/) turns them into the pages of `docs/`, which GitHub Pages publishes.

| File | What it has |
| --- | --- |
| `index.qmd` | The presentation, the first page of the website |
| `tutorial.qmd` | The tutorial |
| `code.lua` | Puts the code of the project in both. The code that you read is always the one that runs |
| `diagrams/` | The drawings and the charts, made with Python |
| `interactive/` | The chart that you can move, in JavaScript and without libraries. Both pages have it |
| `img/` | The drawings that come out of `diagrams/`, and the pictures |
| `styles/` | The colors and the fonts, for light and dark mode |

## Render the website

You need Quarto 1.10 or newer. From the main folder of the repository:

```bash
quarto render communication      # writes docs/
quarto preview communication     # opens it in your browser, and updates it while you write
```

If you change a file of the project and one of the lines that we show disappears, the render stops and tells you which one.

Quarto doesn't remove the old files of `docs/`. From time to time, delete `docs/site_libs` before you render.

## In the presentation

Press `S` to open the notes of each slide, `D` to change between light and dark, `F` for the full screen, and `O` to see all the slides together. If you want a PDF, add `?print-pdf` to the address and print the page.

## Change a drawing

The drawings are code too. Each one is a function in `diagrams/`, and there is always a version for light mode and another for dark mode:

```bash
cd communication/diagrams
uv run --with fonttools --with uharfbuzz python draw.py                 # all of them
uv run --with fonttools --with uharfbuzz python draw.py season leak     # only these two
```

The charts take their numbers from `diagrams/chart_data`. If you ran the pipelines with newer sales, calculate them again:

```bash
cd data_movement_and_transformation
uv run python ../communication/diagrams/get_numbers.py
```

## Licenses

| What | Where it comes from | License |
| --- | --- | --- |
| Work Sans | [The project of Wei Huang](https://github.com/weiweihuanghuang/Work-Sans) | [OFL 1.1](diagrams/fonts/WorkSans-OFL.txt) |
| JetBrains Mono | [JetBrains](https://github.com/JetBrains/JetBrainsMono) | [OFL 1.1](diagrams/fonts/JetBrainsMono-OFL.txt) |
| The icons | [Tabler Icons](https://github.com/tabler/tabler-icons) | [MIT](diagrams/icons/Tabler-MIT.txt) |
| The logos of DuckDB, Jupyter, MLflow, Parquet, Polars, and Python | [Simple Icons](https://github.com/simple-icons/simple-icons) | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| The logo of Feast | [Feast](https://github.com/feast-dev/feast) | [Apache 2.0](https://github.com/feast-dev/feast/blob/master/LICENSE) |
| The teddy bear | [Irasutoya](diagrams/irasutoya/README.md), by Takashi Mifune | Free to use with [its terms](https://www.irasutoya.com/p/terms.html). The author keeps the copyright |
| The logo of MageML | [MageML](https://github.com/jospablo777/mage-ml) | [Apache 2.0](https://github.com/jospablo777/mage-ml/blob/main/LICENSE) |

The logos are trademarks of their owners. We use them to say which tool does each thing.
