# Designing fraud-prevention systems that keep analysts in the loop

A fraud team has rules, a model and some analysts, and each of the three fails in its own way. The rules only know what somebody already wrote. The model returns a probability, and a probability doesn't say what to do with the payment. The analysts see what the other two miss, but they have time for some tens of cases a day.

This repository has a design pattern that joins them. Its long name is ML-enabled human-in-the-loop triage: ML is machine learning, and a triage sorts the cases by the attention that they need. The rules take the explicit cases, the model gives a score to the rest, and a policy turns each score into an action. The analysts review the cases in the middle, where their time pays for itself, and their answers go back to the other parts.

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 599px)" srcset="docs/figures/short-path-phone-dark.svg">
  <source media="(max-width: 599px)" srcset="docs/figures/short-path-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/short-path-dark.svg">
  <img src="docs/figures/short-path-light.svg" alt="The path of a payment, as a line with stations. The rules (pink) have what we already know, the model (teal) says how probable a fraud is, and the policy (purple) decides what we do. From there, three lines leave: block (red), approve (green), and the analysts (amber), who find out what is behind the case. The line of the analysts returns to the beginning.">
</picture>

We wrote it for people who work in fraud, risk, data science and software architecture. You can use it in three ways:

- [The article](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html), with a chart where you move your costs and see which cases go to the analysts
- [The PDF](docs/technical_article.pdf), with the same text in 36 pages and a table to write the numbers of your company
- [The code](pattern), to calculate your thresholds and to copy the records of a decision

> [!NOTE]
> We presented the pattern at [Nerdearla Chile](https://nerdearla.com/chile/schedule/prevencion-de-fraude-machine-learning-y-patrones-de-diseno-manten-a-tus-analistas-en-el-loop/) on April 17, 2026. The [original slides](Nerdearla-fraud_prevention_ML_and_architecture.pdf) and the [recording](https://nerdearla.com/nerdflix/tHTcBGFZgZ4/) are in Spanish. In December we read the sources again, corrected the references, and wrote the parts that didn't fit in the talk. The article and the figures of April are in the [version of the talk](https://github.com/jospablo777/fraud_ml_design_pattern/tree/nerdearla-chile-2026).

## Twenty cases on a Monday

On Monday morning, twenty cases wait for a team of three analysts, and each one takes an hour. When the day ends, two of them are still there. A model answers the twenty in less than a minute, but it doubts in five. One of those is a payment from a hotel in Lima at three in the morning. The model says 40%, and nobody knows what to do with that number. With the pattern, the model closes the fifteen clear cases and the analysts spend five hours on the others, so they finish before lunch.

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 599px)" srcset="docs/figures/twenty-cases-phone-dark.svg">
  <source media="(max-width: 599px)" srcset="docs/figures/twenty-cases-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/twenty-cases-dark.svg">
  <img src="docs/figures/twenty-cases-light.svg" alt="Three rows. By hand: the day of the team has 18 places of one hour, the twenty cases fill all of them, and two cases wait until Tuesday. The model alone: it answers the twenty cases in less than a minute, 10 clear customers, 5 clear frauds and 5 answers that nobody trusts, and the day of the analysts is empty. The pattern: the model closes the 15 clear cases, and the other 5 take 5 of the 18 hours of the analysts. The numbers are invented.">
</picture>

The idea fits in one paragraph, and the work is in its details. The article has a section for each one:

| What you need | Where it is |
| --- | --- |
| Two thresholds that come from your costs | [Choosing the thresholds](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#sec-thresholds) |
| The number of cases that your team can take, and a plan for the day of the big sale | [How many cases fit in a day](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#sec-capacity) |
| An answer for the payments that arrive while the model is down | [When the score is late](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#sec-late) |
| The errors in the decisions that nobody looked at | [Checking what nobody looked at](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#sec-sampling) |
| An experiment to know if the score helps your analysts | [Analysts are a runtime component](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#analysts-are-a-runtime-component) |
| What the GDPR and the new law of Chile ask from an automated decision | [What the law asks](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#sec-law) |
| Companies that tell how they do it | [Who uses it](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#sec-who) |
| The situations where something simpler is better | [What it improves, and what it costs](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#what-the-pattern-improves-and-what-it-costs) |
| A list of tasks to start on Monday | [A plan for next week](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#sec-blueprint) |

## Calculate your thresholds

Each decision has a price. In our example, approving a fraud costs $200, blocking a good customer costs $40, and ten minutes of an analyst cost $5. When a fraud is very improbable, the cheapest action is to approve. When it's almost sure, it's to block. Between the two there's a zone where asking a person costs less than guessing:

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 599px)" srcset="docs/figures/thresholds-phone-dark.svg">
  <source media="(max-width: 599px)" srcset="docs/figures/thresholds-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/thresholds-dark.svg">
  <img src="docs/figures/thresholds-light.svg" alt="A chart with the probability of fraud from 0 to 100% and the cost from 0 to 50 dollars. The line of approving starts at 0 and grows fast, 2 dollars for each point. The line of blocking falls from 40 dollars to 0. The line of asking an analyst goes from 7 dollars to 25. Approving is the cheapest action under 3.8%, asking an analyst between 3.8% and 57%, and blocking over 57%. The space between the lines, in the middle, is what the review saves, and it's largest at 16.7%. The numbers are invented.">
</picture>

The file [`policy.py`](pattern/policy.py) finds the two ends of that zone. It needs Python 3.12 or newer, and no packages. Our analysts make mistakes too (they approve 10% of the frauds and block 5% of the good customers), so we include them. Try it in the folder `pattern`:

```python
from policy import Costs, decide

costs = Costs(loss=200, friction=40, review=5, missed=0.10, stopped=0.05)

costs.band()         # an analyst reviews the payments between 0.038 and 0.569
decide(0.40, costs)  # Decision(action='review', reason='ambiguous')
decide(0.02, costs)  # Decision(action='approve', reason='low risk')
```

The formula needs a score that is a real probability, and many models return a number that only looks like one. Read [how to check yours](https://jospablo777.github.io/fraud_ml_design_pattern/technical_article.html#sec-thresholds) before you use it with real payments.

## What it saves

We compared five ways of working with the same day of 20,000 payments and 20 frauds. The model alone costs $2,397. The pattern costs $1,842 with the time of the analysts included, which is 23% less.

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 599px)" srcset="docs/figures/comparison-phone-dark.svg">
  <source media="(max-width: 599px)" srcset="docs/figures/comparison-phone-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/comparison-dark.svg">
  <img src="docs/figures/comparison-light.svg" alt="Five bars. Approve everything: 4,000 dollars, with 4,000 of frauds, 0 of good customers that we blocked and 0 of reviews. Only the rules: 3,199 dollars, with 2,400 of frauds, 799 of good customers that we blocked and 0 of reviews. Only the model: 2,397 dollars, with 1,944 of frauds, 453 of good customers that we blocked and 0 of reviews. The pattern: 1,842 dollars, with 1,362 of frauds, 162 of good customers that we blocked and 318 of reviews. The pattern, with weak reviews: 2,394 dollars, with 1,939 of frauds, 438 of good customers that we blocked and 18 of reviews. The numbers are invented.">
</picture>

The last bar has the same model and the same queue, with analysts who recognize 36% of the frauds, like the ones of [an experiment with real payments](https://arxiv.org/abs/2101.08758). There the pattern saves three dollars, so measure your team before you build the queue. The company is invented, and all its numbers are in [`example.py`](pattern/example.py). Change them for yours.

## The code of the pattern

| File | What it has |
| --- | --- |
| [`policy.py`](pattern/policy.py) | The thresholds, the cases to take when the queue is full, and the random sample. This is the part to copy |
| [`contract`](pattern/contract) | Four JSON Schemas: the score, the decision, the review, and the truth that arrives weeks later. Each one has an example |
| [`example.py`](pattern/example.py) | Our invented company, and its day with each way of working |
| [`test_pattern.py`](pattern/test_pattern.py) | 16 tests. One of them simulates a day, payment by payment, and compares it with the formulas |
| [`check_numbers.py`](pattern/check_numbers.py) | The 45 sentences of the article with a number that we calculated. With `--print` it shows all of them |

## Create the page, the PDF and the figures

You need [Quarto](https://quarto.org/docs/get-started/) 1.11 or newer, which has Typst inside, and [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs the Python packages of each script. With both, one command does everything:

```bash
git clone https://github.com/jospablo777/fraud_ml_design_pattern.git
cd fraud_ml_design_pattern/communication/Quarto
quarto render
```

On our laptop it takes six seconds. It writes the page, the PDF and the figures in `docs`, which is the folder that GitHub Pages publishes. The page and the PDF come from the same file, [`technical_article.qmd`](communication/Quarto/technical_article.qmd). Make your changes there, because the next render writes over `docs`. The folder [`communication`](communication) has the rest:

| Folder | What it has |
| --- | --- |
| [`Quarto`](communication/Quarto) | The text, the references, the fonts, and the design of the page |
| [`Typst`](communication/Typst) | The design of the PDF, and the complete document that Quarto writes for Typst in each render |
| [`diagrams`](communication/diagrams) | The Python code of the figures, with the icons, the logos and the drawings |

With Typst and uv, you can create the PDF from that document without Quarto:

```bash
cd communication/Typst
uv run ../diagrams/draw.py
typst compile --root .. --font-path ../Quarto/fonts technical_article.typ
```

A browser doesn't load the scripts of the chart if you open the page with a double click. Go back to the main folder, start a small server, and open <http://localhost:8000/technical_article.html>:

```bash
python3 -m http.server --directory docs
```

The figures are Python code that writes SVG, in light and dark, for a computer and for a phone. When you work on one of them, write its name and the others stay as they are:

```bash
uv run communication/diagrams/draw.py queue
```

Before we publish a change, we run four checks:

```bash
uv run communication/Quarto/compare.py         # the page and the PDF say the same
uv run communication/diagrams/check_colors.py  # contrast and color blindness
uv run pattern/test_pattern.py                 # the code of the pattern
python3 pattern/check_numbers.py               # the numbers of the article
```

## The tools

| Tool | Version | License | What it does here |
| --- | --- | --- | --- |
| [Quarto](https://quarto.org/) | 1.11.10 | MIT | Creates the page and the PDF from one file |
| [Typst](https://typst.app/) | 0.15.1 | Apache 2.0 | Makes the PDF, with [our design](communication/Typst/design.typ) |
| [Python](https://www.python.org/) | 3.14.6 | PSF | Draws the figures and calculates the numbers |
| [uv](https://docs.astral.sh/uv/) | 0.11.29 | MIT or Apache 2.0 | Installs the packages, with the exact versions that each script has in its first lines |
| [uharfbuzz](https://github.com/harfbuzz/uharfbuzz) and [fontTools](https://github.com/fonttools/fonttools) | 0.57.0 and 4.69.1 | Apache 2.0 and MIT | Measure the letters, so a text doesn't leave its box |
| [resvg-py](https://github.com/baseplate-admin/resvg-py) | 0.6.0 | MIT | Makes the image that appears when you share the link |
| [Segno](https://github.com/heuer/segno) | 1.6.6 | BSD | Draws the QR codes of the PDF |
| [pdfminer.six](https://github.com/pdfminer/pdfminer.six) and [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) | 20260107 and 4.15.0 | MIT | Read the PDF and the page to compare them |
| [jsonschema](https://github.com/python-jsonschema/jsonschema) | 4.26.0 | MIT | Checks the records against their schemas |

We tried two more and left them out. With [Closeread](https://closeread.dev/) a figure changes while you scroll, but it only replaces a drawing with another one, and we wanted to move the same twenty cases. The charts of [Observable](https://quarto.org/docs/interactive/ojs/) need 1.4 MB of scripts, and a part of them comes from another server. The scripts that we wrote weigh 30 KB.

## Licenses

The code, the text and our figures have the [MIT License](LICENSE), so you can use them in your slides and in your systems. These pieces belong to other people:

| What | Who made it | License |
| --- | --- | --- |
| The drawings of people | Takashi Mifune, in [Irasutoya](https://www.irasutoya.com/) | © Takashi Mifune, with [the terms of the site](https://www.irasutoya.com/p/terms.html). [Our list](communication/diagrams/irasutoya/README.md) has the link of each drawing |
| The icons | [Tabler](https://tabler.io/icons) | [MIT](communication/diagrams/icons/Tabler-MIT.txt) |
| The logos of the companies | [Simple Icons](https://simpleicons.org/) | [CC0](communication/diagrams/logos/Simple-Icons-CC0.md). The brands belong to their companies |
| The logo of Nerdearla | [Nerdearla](https://nerdearla.com/) | It belongs to them. We use it because the article comes from their event |
| Fraunces, Literata, Work Sans and JetBrains Mono | Their authors, in [Google Fonts](https://fonts.google.com/) | [SIL Open Font License 1.1](communication/Quarto/fonts) |
| The style of the references | [Citation Style Language](https://citationstyles.org/) | CC BY-SA 3.0 |

If our work helps you, you can cite it like this:

> Barrantes, J. P. (2026). *Designing fraud-prevention systems that keep analysts in the loop*. Nerdearla Chile 2026. https://github.com/jospablo777/fraud_ml_design_pattern

## If you want to read more

The article has 62 references, with the page where each idea is. You can read these ones for free:

- Bolton and Hand (2002), [Statistical fraud detection: A review](https://doi.org/10.1214/ss/1042727940). It explains why a detector that is right 99% of the time gives so many false alerts.
- Elkan (2001), [The foundations of cost-sensitive learning](https://www.ijcai.org/Proceedings/01/IJCAI-2001-k.pdf#page=146), on page 146 of that file. The threshold of a company without analysts comes from here.
- Hendrickx et al. (2024), [Machine learning with a reject option: A survey](https://arxiv.org/abs/2107.11277). Five decades of models that can answer "I don't know".
- Jesus et al. (2021), [How can I choose an explainer?](https://arxiv.org/abs/2101.08758), and Amarasinghe et al. (2024), [On the importance of application-grounded experimental design](https://doi.org/10.1609/aaai.v38i19.30082). Two experiments with the same three analysts, and opposite answers about the score.
- Dobbe and Wolters (2024), [Toward sociotechnical AI](https://doi.org/10.1007/s11023-024-09668-y). What happened when two Dutch banks put a model next to their analysts.
- Kelsey (2025), [Building a reactive fraud prevention platform](https://monzo.com/blog/build-a-reactive-fraud-prevention-platform). A bank explains how it keeps the detection and the action apart.
- Kästner (2025), [Machine learning in production](https://mlip-cmu.github.io/book/). A complete book about the systems that live around a model.

## Contact

I'd be glad to hear from you, above all if you run a review queue and something here doesn't match what you see.

- LinkedIn: [José Pablo Barrantes](https://www.linkedin.com/in/jose-barrantes/)
- BlueSky: [doggofan77.bsky.social](https://bsky.app/profile/doggofan77.bsky.social)
