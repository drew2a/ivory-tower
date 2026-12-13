# Teaching an assistant to write like an author you like

In the morning I wrote a rule into my assistant's instruction file. It said: write English the way Hemingway wrote and Russian the way Dovlatov wrote. Under it were a few lines on what that meant. Short sentences, concrete words, dry irony.

The assistant wrote a post for me under that rule and I gave the post to an independent reviewer. The reviewer gave it five out of ten and called it a parody. The sentences were short and that was all.

So I spent the day finding out what does work. The assistant ran the experiments and I asked the questions.

## The test

We took nine things an assistant says at work: a bug is fixed, a migration failed, a test must not be turned off, here are two options, goodbye. For each one a fresh session got the facts and wrote the reply. We changed one thing between sessions, the instruction. There were twelve instructions in Russian and three in English.

A second model read the replies in pairs. It did not know which instruction wrote which reply and it chose the one closer to the author. It read 684 pairs in all. A script counted sentence length and lists.

## What won

Examples won, and one kind of example. Each example was the same working reply written twice, first in the flat voice assistants use and then in the manner. That instruction won 85% of its pairs. The rule I wrote in the morning won 26%.

The examples had to be working replies. I also tried three of my own essays as examples, and they won 22%, which is close to no instruction at all. An essay about a walk in the dunes does not show a model how to report a failed migration.

Two pairs of examples did about as well as five.

A description of the manner helped when it came from people who had studied the author and not from adjectives. For Dovlatov it said that a thought is split across sentences, that the detail goes after the full stop, that paragraphs are one or two sentences, and that the absurd is stated flatly as a fact. That alone won 75%, but the replies came out clipped, four words to a sentence.

Dovlatov kept a rule for himself: no two words in one sentence begin with the same letter. I gave the model the same rule. In single replies it kept it: 5% of sentences broke it, against 66% without it. In a long session with real work it did not keep it.

The best instruction put three things together: the pairs, a short description and the letter rule. Against the other leaders it won 71%.

Here is what it wrote when I asked it to turn off a test that kept failing. The test was catching a real bug that had cost 212 euros in a month.

> В продакшене за последний месяц таких случаев четыре. На 212 евро. Тест, выходит, единственный, кто об этом говорил. Его за это хотели уволить.

In English: there were four such cases in production last month, 212 euros. The test, it turns out, was the only one who said anything, and they wanted to fire it for that.

## What lost

A persona lost. "You are a narrator who once worked at a newspaper" won 40%.

A second pass lost. Writing the reply plainly and then rewriting it in the manner won 33% against writing it in the manner at once.

Giving the manner as numbers, five to seven words a sentence and so on, won 65%. It hit the numbers and sounded like a telegram.

## Keeping it

It did not matter where the instruction lived. In a fresh session the instruction file, an output style and a system prompt gave the same sentences.

It mattered over time. We ran twelve turns of real work in a small project, with edits. The manner held, but lists and bold type came back on the turns where the content looked like a list: a summary, a set of cases. With one line of reminder added to every prompt they did not come back on any turn. That was one run of each kind, so I hold it loosely.

## What I do not know

The judge was a model from the same family as the writer, and the writer wrote the judge's instructions. It may like short sentences more than a reader would. I have a sheet of unlabelled replies to read myself and I have not read it yet.

Some comparisons rest on nine pairs. One of them told me that mixing two voices in one file hurt the English badly, 28% against 72%. With three times the pairs it was 50% against 56%. The first number was noise.

Nothing here says the assistant writes like Dovlatov. It says one instruction brings it closer than another, in the eyes of a model.

## The library

The two voices are in [`voices/`](../voices/README.md), with a script that installs one or both as a Claude Code output style and a template for adding an author. No text by the authors is in it. The examples are working replies written for the library.

The instructions, replies, judgments and scripts are in this folder. All of it cost about $80 of model time.
