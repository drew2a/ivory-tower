# Voices

A small library of author voices for Claude Code. Pick a voice and the assistant writes its
replies in that author's manner: reports, questions, bad news, advice.

| Voice | Language | Author |
|---|---|---|
| `dovlatov-ru` | Russian | Sergei Dovlatov |
| `hemingway-en` | English | Ernest Hemingway |

## Use

    voices/use                              # list the voices
    voices/use dovlatov-ru                  # install one
    voices/use dovlatov-ru hemingway-en     # one per language, in a single style

The script writes one Claude Code output style to `~/.claude/output-styles/` and prints the
command that switches to it, for example `/output-style dovlatov-ru+hemingway-en`. Switch back
with `/output-style default`. It changes no settings by itself.

## Keep it from fading

In a long working session the manner holds, but lists and bold type come back on turns whose
content looks like a list. A one-line reminder on every prompt stopped that in our test (0 lists
in 12 turns, against 3 or 4 turns with lists without it). `voices/use` writes the reminder to
`~/.claude/voice-reminder.txt`. To use it, add this hook to `~/.claude/settings.json`:

    "hooks": {
      "UserPromptSubmit": [
        {"hooks": [{"type": "command", "command": "cat ~/.claude/voice-reminder.txt"}]}
      ]
    }

## Add a voice

Copy `TEMPLATE.md`. What mattered in our tests, in order:

1. Show pairs: the same working reply written flat and written in the manner. Two pairs did
   about as well as five.
2. The examples must be working replies. Passages of the author's own essays or fiction, used as
   examples, did little.
3. Add a short description of what the manner is made of, and any formal rule the author kept.
4. Write the instruction as prose. A rule made of adjectives ("short, dry, concrete") lost three
   comparisons in four to the above.

No text by the authors is included or needed. The examples are working replies written for this
library.

The experiments, numbers and limits are in [`../style-lab/`](../style-lab/README.md).
