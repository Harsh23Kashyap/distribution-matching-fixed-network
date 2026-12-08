# UI spec: resampled versus fixed embedding network in distribution matching

## Audience and job

A reader who knows machine learning but not this paper, most likely the paper's author or a reviewer of an application. In under a minute the page must answer three things: what distribution matching does, how close our reduced run came to the paper's MNIST number, and whether drawing a fresh random network at every iteration matters (our extension). The one task the page supports is inspecting a single condensation seed: pick a seed, read its 10 accuracies, compare it with another seed, step through its matching loss and export a record that a bundled checker accepts.

## Direction

- Product: a study page that shows one paper's claim, one reduced reproduction of it and one controlled extension, with the per-seed evidence.
- Character: exact, patient, plain.
- World: handwriting sample forms, the kind of paper where digits are written one per box. MNIST was cut from such forms (NIST special databases), so the page takes their grey ruled paper, blue-black ballpoint ink and comb boxes.
- Moments: the paired-difference chart (every seed's gap with the 95 % interval, against the 2.5 point margin and the 3.0 point target) and the seed form in the bench.
- Signature: comb boxes. Key figures on the first screen and in the seed form are set one character per box, like a filled-in form field. Used only for the figures that matter, nowhere else.

## Type pairing

System stacks only, no web font fetch.

- Headings and text: Charter, then Iowan Old Style, then Georgia. A book face fits a page that is mostly careful prose about a method.
- Labels and controls: Avenir Next, then Segoe UI, then system sans. Short, sentence case, weight 500.
- Figures: Menlo, then SF Mono, then ui-monospace, tabular numbers. Used in the comb boxes, the chart labels and the seed table.
- Scale: 14, 16, 20, 25, 32, 40 px; weights 400 and 500, 600 only on the headline figure.

## Palette with contrast

Neutrals are a graphite ramp tilted a little toward blue-grey form paper; the accent is ink.

| Role | Light | Dark |
|---|---|---|
| Page | #f5f6f4 | #14171c |
| Raised surface | #ffffff | #1c2027 |
| Text | #1d2228 | #e6e8eb |
| Secondary text | #444b55 | #b8bec7 |
| Muted text | #5b626c | #9aa1ab |
| Accent ink (selection, the one key figure, the interval) | #203860 | #a9bde3 |
| Margin band fill (ui) | #dde3ec | #2a3444 |
| Hairline | text at 12 % | text at 16 % |

Every text and line pair is declared in palette.json and checked with `prt contrast`: text pairs reach 4.5 to 1, ui pairs 3 to 1.

## Spacing

4 px grid: 4, 8, 12, 16, 24, 32, 48, 64. Cards pad 24, the bench pads 16, sections are 48 apart. Comb boxes are 1.6em wide so they grow with text size.

## Layout archetype

Sample-form split. First screen: question, the paper's Table 1 result and our extension verdict on the left; one saved seed (seed 100, the clean rerun seed) as a filled form on the right with the action "Open the seed bench". Below: the paper half beside our half, each under a heading that names its setting (paper: full budget, Table 1; ours: reduced budget, 8 seeds). Then the one chart. Then the seed bench (the single application view). Then closed disclosures: methods, limits, evidence and checks, sources and licenses. At 200 % and 250 % text everything stacks into one column.

## Signature visualisation

A paired-difference strip drawn in SVG from data.json: x axis is accuracy points (fresh minus fixed), a shaded band for the plus or minus 2.5 point equivalence margin, a dashed rule at the 3.0 point target, one dot per seed, the mean with its 95 % interval in ink. The selected seed in the bench is ringed on the chart. It shows the whole verdict in one picture: every dot right of zero, all of them inside the margin, none near the target.

## Control states

Buttons and seed rows are 44 px tall. Hover: surface step. Focus: 3 px ink outline with 2 px offset. Selected seed: ink left rule and aria-pressed. Disabled: muted text, no pointer. Loading: status line with aria-busy. Error: plain sentence and a Retry button.

## Motion

One finite, user-started step-through of the 5 logged matching-loss points for the selected seed (Play, Pause, Reset). It stops at the last point, pauses when the tab is hidden, and under reduced motion the Play button is hidden and the final state is shown. No other motion.

## Copy tone

Plain declarative sentences, numbers with denominators, sentence case, no exclamation marks, no hype. Every number comes from claims.json or from the per-seed evidence file that claims C1, C2 and C6 cite. The tie is stated as a tie; the paper is not said to be wrong.

## References used

1. NIST handwriting sample forms (the source of MNIST): comb boxes and blue-black ink, which set the signature and the accent.
2. Unslop by Damir Sokolovsky (CC BY 4.0), signs list: quiet chrome, one accent, one main chart, sentence case labels.
3. The /ui skill's design-lead method: token plan first, then critique against defaults; this moved the page off a cream and terracotta default to grey form paper and ink.
4. Edward Tufte's dot plots for paired comparisons: one dot per unit on a shared axis instead of bars, which shaped the chart.
