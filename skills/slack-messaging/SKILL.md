---
name: slack-messaging
description: Write Slack messages for the user as drafts through the Slack connector (mcp__Slack__* tools) - never sent, always a draft they send themselves. Use whenever a Slack message is to be written, drafted, posted or replied to - a daily status, a plan or progress post, a "ticket done" note, a question to whoever decides, a DM, a thread reply - or when the user says "post this", "tell someone", "ask someone", "send to #channel", "journal", even if they do not say "Slack". Covers the draft-only rule, short messages in simple English, giving the reader the context they missed, what must never be in a message, and the templates.
---

# Slack messaging

## Five rules

1. **Never send. Always a draft.** Write the message with `slack_send_message_draft`; the user reads it in Slack and
   sends it themselves. Do not call `slack_send_message` or `slack_schedule_message`, even when asked to "send" or "post":
   make the draft and say it is waiting. No connector: give the text in chat, ready to paste. A sent message cannot be
   taken back, and it carries their name.
2. **Short.** Say it once. The point or the ask comes first. Cut greetings beyond the opener, restated background,
   process narration ("I looked into...", "after checking..."), hedging and sign-offs. A DM is 1-3 lines; a channel
   post is a title and at most 5 numbered points. If it does not fit, link the ticket or document and keep the rest out.
3. **The reader missed your context.** They were not in this session and may open the message cold, hours later. So:
   - Name the thing in full the first time: the ticket id *and* its title, the system, the customer group, the date.
     No "the fix", "that case", "as discussed", and no label invented in this session.
   - One line of context before the point: what this is about and why it reaches them.
   - Say exactly what is wanted from them and by when, or say "no action needed".
   - Link the ticket, PR or document so they can check for themselves.

   Rules 2 and 3 pull against each other; resolve it by spending words on what the reader lacks, never on what you did.
   Test before drafting: would someone who saw nothing of this session understand it and know what to do?

4. **Simple English.** Many readers are not native speakers and not engineers. Short sentences, one idea each.
   Common words: "use", not "leverage"; "start", not "kick off"; "about", not "regarding". No idioms, no jargon, no
   abbreviations the reader may not know; a technical name goes in only when the reader needs it to act. Active
   voice, present tense: "The check fails", not "A failure was observed".

5. **Do not try to sound smart. Write a bit "stupid".** Write like a normal person who types a quick message to a
   colleague, not like an expert who writes a report. Say the plain thing: "It broke. I do not know why yet." No
   clever wording, no big words, no lecture, no polished three-part sentences. Do not show how much you know or how
   much work it was. When you do not know or do not understand something, say so and ask the simple question.

## Flow

1. **Find the place.** `slack_search_channels` for a channel, `slack_search_users` for a person; never guess an id. A
   reply goes in the thread it answers: read it first (`slack_read_thread`) so the draft fits what was said. A channel
   the user did not name: read its topic, and if the message belongs elsewhere, say so.
2. **Write the draft** with the fitting template, check it against "Never in a message", save it with
   `slack_send_message_draft`.
3. **Report in one or two lines:** where the draft waits and its text. Nothing was sent; say so.

## Never in a message

- Credentials, tokens, signed URLs, any secret.
- Patient or customer details (names, e-mails, health data, order ids of real people). Point to the ticket.
- Screenshots of anything but test data.
- A claim that was not checked. Say "not checked" or name the source.

## Form

- English. Open with "Hey <name>!" when addressing a person.
- Every count carries its date ("412 cases, 3 Dec").
- Slack formatting, not Markdown: `*bold*`, `_italic_`, `<url|text>`, lists as plain `1.` / `•` lines. No headings, no tables.

## Templates

Drop any line that has nothing to say.

**Daily status** - to your journal channel
```
Main thing right now: <one line, the thing named in full>
1. Done: <what, with link>
2. Running: <what, until when>
3. Blocked: <what, on whom>
Next: <the one next step>
```

**Plan or progress** - to the team channel
```
*<Topic, named in full> - <plan|progress>, <date>*
<one line: what this is and why it matters now>
1. <point>
2. <point>
3. <point>
Need from you: <who, what, by when> (or "nothing")
<ticket or document link>
```

**Ticket done**
```
*<TICKET> <title> - done*
<what changed for the user, one line>
Proven: <what was checked, where>
UNPROVEN: <what, and how to check it by hand>
<ticket link>
```

**Question to whoever decides** - never guessed
```
Hey <name>! <one line: what this is about and what is true today, with source>
Which one?
1. <option> - <consequence>
2. <option> - <consequence>
My pick: <n>, because <reason>. Need it by <when>.
<ticket link>
```

**Access blocker** - raised the same hour
```
Hey <name>! I am blocked on <what, named in full> since <time>: <exact error or missing access>.
Need: <the one thing, where to grant it>.
```
