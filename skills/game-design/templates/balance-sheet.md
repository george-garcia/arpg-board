# Balance sheet layout (generated, never maintained by hand)

The pacing report's extended output writes this table per run; this file only defines its columns. A hand-edited
balance sheet is a defect: the data lives in GameRules and content, and the sheet is regenerated from them.

**Header:** date, git commit, GameRules hash, seed, par character set and their assumed attributes (`combat-progression/balance-reports.md` §3), reports run, and the route walked (today's route is the early test areas: report-only until a production route is chosen).

| Column | Meaning |
|---|---|
| Area id, area level | |
| Monster table values | life, damage, accuracy, evasion, armour, ailment threshold at this level |
| Par life / EHP per type | for each par loadout |
| Par DPS | per loadout, with hit chance and ailment share |
| TTK normal / magic / rare / boss | hits and seconds, per loadout |
| Average and heaviest hit taken | absolute and % of par life |
| Hits / seconds to die | average and from the heaviest hit |
| XP gained, level arriving, level leaving | pacing |
| Kills | main path and full clear |
| Flags | out of band / spike / designed spike / gate fail |
