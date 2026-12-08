# Playtests

George is the game's only player, so his sessions are this project's public test realm: the last line, not the
first. They measure feel, power, pacing and frustration. A session turns into **evidence**, never into a verdict on
fun from the tester. Fun is the player's call: no source we found shows a model judging game feel reliably.

## 1. The shape: short play-fix-play cycles

**RITE.** Microsoft's method on *Age of Empires II* fixes an issue as soon as a session shows it and tests the fix
in the next session, so a few players can carry many iterations. This is written from prior knowledge; the paper
(Medlock et al., 2002) was not read. With one player it is the right shape: every session is followed by tuning, and
the next session checks that tuning.

- **One build, one to three questions,** in a 20–40 minute time box. These sizes are our own choice and have not
  been tested.
- **Natural progression first, then shortcuts.** Diablo IV's public test realms give players the natural experience
  for the first days, then a Boost NPC to reach the systems under test. Start a major pass with a natural run, for
  pacing and feel; use shortcuts only to reach a system.
- **A one-page brief before the session,** like GGG's Fall of Oriath beta scope: what is in, what is out, known
  issues, "tuning not final", and the questions.

## 2. What the playtest log records

`PlaytestRecorder` (Gameplay) writes `playtests/<character>_<date>.jsonl` beside the saves, in the editor and in
development builds only (`PlaytestLog`, `PlaytestFile`). Read the code for the exact fields. At the time of writing:

- **deaths with their cause:** the monster, its skill or blow, the hit's size, life before the hit;
- **big hits:** every hit over 20% of life;
- **minutes per area.**

The same three measures (minutes per area, hits over 20% of life, deaths) are what was measured from PoE2
playthrough footage, so a session can sit in the same table as the PoE2 measurements.

**Telemetry finds what feel alone misses.** GGG's data once showed one monster, Volatile Plant, causing nearly half
of PoE2's endgame deaths (as the press reported). The one-player version is a death-cause tally.

## 3. Measure challenge, don't ask it

Single questionnaire items are noisy over time. In a three-week study of the 11-item miniPXI, test-retest
reliability ran from .365 to .704, and **challenge (.422) and immersion (.365) were among the least stable**;
enjoyment (.704) was the most stable. So:

- challenge comes from the log: deaths, big hits, near-deaths, time per area;
- ask the player at most a few quick items (enjoyment, ease of control, clarity of goals, progress feedback), and
  read the trend over sessions, not one score;
- his own words (best moment, worst moment, one change) carry more than any score.

**George isn't a naive player.** He wrote the fantasy and knows the spec, so his sessions can't measure
first-encounter readability or discoverability. Readability needs other evidence: captures judged blind, or PoE2
footage.

## 4. The five-minute debrief

Right after the session (`templates/playtest-debrief.md`):

1. The log's summary: deaths by cause, big hits, minutes and level per area.
2. The player's answers to the brief's questions, in his words.
3. Best moment, worst moment, one change.
4. The quick items, if he wants to give them.

## 5. Turning a session into evidence

Write each finding as **observation, evidence, hypothesis, kind**:

- *observation:* "died twice to the Chain Raider in the Ossuary Mill";
- *evidence:* the log lines, area, minute, hit sizes as a share of life;
- *hypothesis:* "the hook and a pack's melee land inside one second". It stays a hypothesis until a seeded repro or
  a report row backs it;
- *kind:* balance evidence (a number), a bug, or feel evidence (`references/review-method.md` §6).

A reproducible bug from a session becomes a bug report with its blind reproduction. Balance and feel items are
evidence. Never tune from them, and never declare the session's verdict.
