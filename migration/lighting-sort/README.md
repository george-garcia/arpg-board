# The lighting skill, sorted

Every statement in skills/lighting/ on 8 Dec 2026, sorted into PoE2 fact, game rule, craft, evidence or process, with
where each belongs, how a rule could be enforced (a check of the game's files, a measured zone check, or judged) and
whether a game page already says it. Three readers each took a group of files: A (rig, readability, budget,
atmosphere), B (gi, poe2-model, metrics, grade), C (SKILL.md, the other references, the templates).

1,433 rows: 493 game rules, 346 PoE2 facts, 284 craft, 185 evidence, 125 process. Of the rules, 232 can be checked
from the game's files, 187 need a render and 74 can only be judged; 296 already say the same as a game page, 40
disagree with one, 157 are on none.

The readers marked the lines saying whose decision something is as process. They stay in the skill, as craft
(decision record 0011).

Every rule row becomes a rule record, never a pointer to a game page that says it: a rule lives in one place (George,
9 Dec 2026). A record in George's own words goes to lighting at once; every other, its words a session's, is proposed for
George to approve line by line, its why naming the game page line that states it today. `records.py` holds them,
`disposition.py` fails a row that is in no record, and `disposition.md` lists where each row went.
