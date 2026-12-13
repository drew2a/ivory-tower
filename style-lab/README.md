# Style lab: teaching an assistant to write in an author's manner

The experiments behind [`../voices/`](../voices/README.md). Run on 2026-12-13.
The write-up is in [`ARTICLE.md`](ARTICLE.md).

## Setup

- Nine working situations in Russian (`tasks/ru.json`) and the same nine in English
  (`tasks/en.json`): a bug fixed, a failed migration, a choice to put to the user, a comparison
  of tools, a goodbye with a loose end, an explanation, a refusal, a progress note, advice.
- One instruction file per hypothesis in `conditions/`. Two replies per situation per file,
  written by fresh headless Claude Code sessions on Claude Fable 5.2 (`generate.py`).
- `metrics.py` counts sentence length, lists, bold type, parts of speech and how many sentences
  break Dovlatov's own rule (no two words in a sentence start with the same letter).
- `pairs.py` puts replies to the same situation side by side, unlabelled and in random order,
  and a separate Claude Opus 5.5 session picks the one closer to the author
  (`rubric-dovlatov.md`, `rubric-hemingway.md`). It also marks lost facts.
- 1,045 model calls in all, about $80 at list prices.

## Results

Round 1, Russian, ten conditions, 405 blind pairs. Share of pairs won:

| Condition | Won | Mean sentence, words | Sentences breaking the letter rule |
|---|---|---|---|
| c7 pairs: the same reply flat and in the manner | 85% | 6.6 | 43% |
| c6 examples of working replies in the manner | 81% | 6.2 | 42% |
| c3 description of the manner from philology | 75% | 4.7 | 20% |
| c10 prose rule plus the letter rule | 68% | 6.5 | 5% |
| c4 the manner given as numbers | 65% | 4.6 | 2% |
| c8 a narrator persona | 40% | 9.0 | 52% |
| c2 the adjective rule rewritten as prose | 37% | 9.9 | 56% |
| c1 the adjective rule as bullets | 26% | 11.1 | 66% |
| c5 three of the user's own essays as examples | 22% | 9.2 | 59% |
| c0 no instruction | 0% | 14.3 | 84% |

Round 2, Russian, the leaders and three new conditions, 135 blind pairs: c11 (pairs + short
description + letter rule) 71%, c6 58%, c13 (two pairs instead of five) 49%, c7 49%, c3 40%,
c9 (write plainly, then rewrite in the manner) 33%.

English, Hemingway, 54 blind pairs: e11 (pairs + description) 89%, e1 (adjective rule) 61%,
no instruction 0%.

Where the instruction lives (appended system prompt, CLAUDE.md, output style): no difference in
sentence metrics on a fresh one-turn session (`mechanism.py`).

A long session (`drift.py`): 12 turns of real edits in a toy project, one run per variant.
With the instruction in CLAUDE.md, lists and bold type came back on turns 1, 6 and 11; as an
output style, on turns 1, 6, 9 and 11; as an output style plus a one-line reminder on every
prompt, on no turn. Sentence length stayed between 5 and 12 words in all three and did not
grow with the turn number. The letter rule did not survive real work: on most turns a third to two thirds of sentences
broke it, in every variant.

Two voices in one style: Russian replies were judged the same as with the Russian voice alone
(56% against 44%, 18 pairs). English looked worse at first (28% against 72%, 18 pairs) and the
same when repeated with more pairs (50% and 44% against 56%, 54 pairs). The first number was
noise.

Lost facts: the judge flagged none in Russian and raised 5 flags in the 54 English pairs of
the first English round. Read by hand, the flagged replies keep every fact.

## Limits

- The judge is a model of the same family as the writer, and the same model wrote its rubric.
  The description-only condition (c3) writes four-word sentences and still came third, so the
  judge may simply reward short sentences. A blind reading by a person is not done yet
  (`private/` holds the sheet).
- The sheet made for that reading (five replies to each of three situations) was ranked three
  times by the writer model itself, unlabelled. Mean rank out of five: in-genre examples 1.67,
  contrastive pairs 2.0, the letter rule 3.0, the feature description 4.11, the bulleted rule
  4.22. The description came last here, where the Opus judge put it third; all three runs
  called its replies chopped for the sake of chopping. A model judging its own writing is
  still not a person.
- Head-to-head comparisons in round 2 rest on nine pairs each. Only the top and the bottom of
  that table are safe to read.
- The long-session result is one run per variant.
- The example replies were written by the model, not by the authors, and no text by the authors
  was used. The measure is "closer to the author in a model judge's eyes", not "is the author".

## Research notes

`research/` holds what was read first: features of Dovlatov's and Hemingway's prose with
sources, prior art (no library of this kind was found), and what papers say about style
imitation by language models.
