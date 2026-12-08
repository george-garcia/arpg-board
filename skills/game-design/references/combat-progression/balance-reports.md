# Reports, par loadouts and target bands

The reports a tuning pass must run, what they check, and the bands they're judged against. **Every band here is
provisional**: the measured ones come from six YouTube playthroughs of PoE2, only one on 0.5 or later (§4). The
time-to-kill and survivability tables report numbers but don't pass or fail until the bands are confirmed, which is
an open design question.

## 1. The reports

| Report | Where | What it prints | What it fails on |
|---|---|---|---|
| **Act I Pacing Report** | ARPG > Content > Act I Pacing Report; `LevelPacing` (Core + Content tests) | per area: level arriving and leaving, kills, life on arriving, monster scaling, average and heaviest hit, average hits to die | The pacing gate: Content.Tests fails if the main path leaves the character > 2 levels behind or > 2 ahead of an area. Its route (`AreaRules.MainPath`) is early test areas, so no rule reads its levels or kills as evidence; which route the pacing is measured on is an open design question |
| **Balance Reports** | ARPG > Content > Balance Reports → `Docs/Balance/BalanceReports.md`, a snapshot kept in the repository; `BalanceReport` in Core, `BalanceReportTools` in the editor; EditorTools.Tests fails while the snapshot is out of date | the pacing table, then the fight simulator's tables below; the menu logs the diff against the snapshot (`ReportDiff`: changed cells, and moves within sampling noise listed apart) | the snapshot must be current; no band passes or fails |
| **Survivability table** (the pacing report's columns, and the Balance Reports' "Time to die" tables) | Balance Reports | per area × rarity (normal, magic, rare, boss): the character with no gear at her level on arriving, and each par loadout; life + ES, deaths % within 300 s, TTD mean ± 95% interval, p5/p50/p95, hits to die p5 and mean, one-shot % with its Wilson interval, heaviest hit p95 as % of life | none yet (provisional bands §4) |
| **Time-to-kill table** | Balance Reports | per area × rarity × par loadout: the monsters' average life, kills %, TTK mean ± 95% interval, p5/p50/p95, miss % (evaded and blocked), DoT share | none yet |
| **Spike detection** (hits to die: `SPIKE`, `LevelPacing.SpikeMargin`; TTD p5 and mean TTK: `BalanceReport.SpikeMargin`) | pacing and Balance Reports | area-to-area change in hits-to-die, TTD p5 and mean TTK per rarity and loadout; flags any jump beyond the margin; boss rows are designed spikes and never flagged | flag only |
| **Kills per level** | pacing report | same-level normal kills per level | none |
| **More-ledger ceiling** | the skill sweep, which carries a `MoreLedger` for each row (`skills-and-gems/power-budget.md` §5) | largest product of mores per level band | flag new sources |
| **Loot Sweep** | ARPG > Content > Loot Sweep (10,000 per item level); 1,000 in Content.Tests | rule-breaking items with seeds | must be clean after any item change |
| **Formula unit tests** | `AilmentTests`, `DamageAndDefenceTests`, `StatAndCombatTests` | — | green |

**Determinism:** every report quotes its seed; the same seed gives the same table (`Docs/Engineering.md` §4). The
Balance Reports snapshot is byte-identical from run to run: each row has its own seed (the report seed mixed with the
row's name), so adding a row never reshuffles the others, and rows simulate in parallel without changing a byte.

**The fight simulator** (`FightSimulator`, Core):
- **What it rolls:** every hit through the game's own code (`DamageCalculator.Outgoing`, `HitResolver.Resolve`,
  `AilmentRules.ApplyHit`, the kept chance to stun): damage roll, crit, hit chance and evasion, block, ailment chance
  and buildup, stun. It steps from event to event (blows, damage-over-time ticks, ailments and exposure running out,
  energy shield recharge starting), so it ticks exactly as the game does frame by frame.
- **Trials:** 10,000 fights per row by default (`FightSimulator.DefaultTrials`): ±1–2% on a mean, p5 to about ±0.4
  points. Each row prints n and the seed. 200 fights are not enough: 200 places p5 only within about ±3 percentile
  points.
- **Randomness:** one stream per purpose per fighter (damage, crit, the defender's evade and block, ailments, stuns;
  `RandomStreams`), so changing one mechanic doesn't reshuffle the others' rolls.
- **What a row reports:** the mean with its 95% interval, p5, p50 and p95, nearest-rank, on both sides (time to kill
  and time to die), plus the one-shot chance. **Survivability is judged on p5 time to die and the one-shot chance,
  never on the mean**: the expected-value answer can't produce p5, and whole hits bias the mean by up to ~10%.
- **Its policy, quoted in every table:** one fighter against one monster, standing and trading blows; nobody moves,
  dodges, drinks a flask, regenerates or leeches; mana never runs short; the player uses her main skill back to back at
  2 m with her main hand, one hit a use; monsters use their blow and area blast with their AI's wind-up, cooldown and
  recovery; a stun or freeze cuts a wind-up short; bosses' own specials (waves, summons) are not simulated. A report
  never claims more than this policy measures.
- **Self-tests** (`FightSimulatorTests`): exact on a fight with no randomness; the expected value on a linear one; the
  exact distribution of hits to die (dynamic programming over the damage rolls) on a random one; same seed, same fights.

**When the pacing gate fails:** never change a PoE2 number to pass it. Adjust only the game's own content numbers
PoE2 doesn't give:
- Pack rarity chances are the game's own, so they may move.
- Pack size is PoE2's (the game's packs match PoE2's), so it is a PoE2 number and does not move.
- Monsters per area in a real zone are a level design number (density): a change there is argued with the pacing
  diff. In the pacing walk they are PoE2's (each area's `RouteMonstersMin`–`Max`: PoE2's density at the area's level
  on level design's calibration), so they do not move for the gate either.
- The walk is the main route only: Act I's loot totals measured on it sit about 30% under PoE2's whole-act bands
  (items 176 against 250). That is a gap in what the walk measures, not in the drop rates: PoE2's drop rates are
  kept. Which walk the loot bands are measured on goes with the open question of the pacing route.

Log each change with `templates/change-log-entry.md`. If no content change keeps the gate, stop: that is an open
design question, stated with a recommendation, never settled by moving a PoE2 number. The time-to-kill and
survivability tables are **information only** while the bands are provisional and no par character is named (§3).

## 2. Which report after which change

| Change | Run |
|---|---|
| A formula or a combat constant | unit tests; pacing (survivability rows); TTK |
| Monster life, damage, multipliers, rarity | pacing; survivability; TTK; spike detection |
| XP tables, XP%, rarity XP, density | pacing (full); kills per level. XP changes are the most expensive to retest (Diablo II's lesson) |
| Player pools, attributes | survivability; pacing |
| Ailment constants | unit tests; TTK (DoT share) |
| Items, affixes, loot | Loot Sweep; DropOdds |

## 3. Par characters

**No par character is named yet:** which characters are par is an open design question. The reports run three test
loadouts today (`ParLoadouts` in `Assets/Game/Editor/Content/BalanceReportTools.cs`). They are early test content,
so their rows are printed but no band, rule or comparison is drawn from them. The recommendation: the bare build per
weapon class of `Docs/Specs/skills/SPEC-029-skill-sweep.md` (the class's highest normal base at or below the level,
no other item, 11 / 11 / 7).

Whatever is chosen: a par character uses only content that drops at or below its level (Content.Tests checks it) and
takes PoE2's attribute spread nearest its build; reports state the attribute totals they assume; never invent gear
that doesn't drop.

## 4. Target bands (provisional)

Every band is **provisional**: no band passes or fails a build yet. The measured bands come from six YouTube
playthroughs, measured in `Docs/Studio/research/game-design/G_playthrough_measurements.md` (open it to re-measure a
band or to see how a run was read). Only one (KD) is on 0.5 or later, and it's a Gamescom preview build, written
"0.5+p" below. The others are 0.4.0 (NS), 0.3 (GZ), 0.2 (RZ) and 0.1.x (ZZ, VN). The 0.1.x runs predate 0.2.0b's cut
to non-unique monster life, so their seconds are slow against 0.5. Each band says what it bounds:
- **Speed bound:** a practised YouTuber, the fastest a player is likely to be (KD, GZ).
- **Struggling bound:** a near-blind or slow run, the slowest a player who still finishes is likely to be (NS, VN; RZ in
  between).

**Comparing with the fight simulator:** the footage is pack play with area damage, flasks and dodging. The simulator's
policy (one monster, standing and trading, no flasks) kills slower against single targets and takes more hits. Expect
its TTK p50 in the upper half of a band, and judge survivability on p5 and one-shot %, as §1 says.

| Metric | Band | Basis |
|---|---|---|
| XP pacing | leave each main-path area ≤ 2 levels behind, ≤ 2 ahead | The game's rule, as in PoE2. PoE2 runs end Act I at 13–14 against Ogham Manor's 15 (KD 0.5+p, NS 0.4.0, RZ 0.2, all seen on screen), 1–2 behind at the act end |
| Level against area level, act end (information) | Act I: 1–2 under the last area. Act II: −2 to +2 | Measured. Act I: KD 14, NS 13, RZ 13 against 15 (both bounds agree). Act II: GZ 0 to +2 (0.3, speed bound, 0.3 levels); KD −1 to −2 after the Halani Gates and the Trial (0.5+p); VN −2 by the Dreadnought (0.1.x, struggling bound, 0.1 levels). The pacing report prints this; it fails nothing |
| Story run per main area | 3–5.5 min; full clear 6–9 | The game's rule, from level design's recordings of PoE2 0.5. The campaign runs agree: whole-area time including fights, bosses and deaths has a median of 3.2 min for the speed bound (KD 0.5+p, n=15 areas, edited video) and 4.85–5.55 min for the struggling bound (RZ 0.2, n=14; NS 0.4.0, n=14). Boss and death-streak areas take 9–19 min on a struggling run |
| Act I total (information) | ~65 min (speed bound) to ~110 min (struggling bound) | Measured. KD ~64 min, levels 1→14 (0.5+p, edited: real time is longer); NS 96.5 min (0.4.0, SSF, near-blind, Mud Burrow skipped); RZ ~108 min to Count Geonor (0.2, Mud Burrow skipped). Not computed by the reports; for playtests |
| Act II area time (information) | 4–5.5 min per area (speed bound); up to ~11 (struggling bound) | Measured. KD 3.8–5.5 min, median 4.4 (0.5+p, n=5: Vastiri → Halani Gates only); GZ median 4.5 (0.3, n=17); VN median 10.65 (0.1.x, n=16, slow casual). No 0.5 data past the Trial |
| Naked hits to die vs a 1.0 monster's table hit | ~5 at area 1 rising to ~8 at area 15 | PoE2 arithmetic from its pools and tables (`combat-progression/progression-and-xp.md` §3). The footage measures only hits of ≥20% of life, so it can't test the mean |
| Hits to die p5, par loadout | normal and magic ≥ 3; rare ≥ 2; boss ≥ 2 | An inference from the heaviest-hit bands below (a 35% hit leaves 3 hits to die; a 60% hit leaves 2), not a measurement. Survivability table, judged on p5 |
| Heaviest single hit, normal and magic (p95, % of par life) | ≤ 35% | Measured. The typical big hit in PoE2 Acts I–II is ~30% of life: medians of the ≥20% drops are 28% (KD 0.5+p, census of 170), 31% (NS 0.4.0, census of 166), 31% (GZ 0.3, n=16), 32% (VN 0.1.x, n=47). Both bounds agree. |
| Heaviest single hit, rare (p95, % of par life) | ≤ 50% | Measured. Largest rare-fight hits seen: 45% (RZ 0.2, Stenchprowl), 38% (GZ 0.3, Bileguardian), 43% (VN 0.1.x, Bluesnarl and Ebonslicer). Small sample (n≈5 fights); both bounds |
| Heaviest single hit, boss (p95, % of par life) | 45–60%; above 70% only as a telegraphed, designed spike | Measured. Largest single-window boss hits: KD (0.5+p) 55–69% (Candlemass 69%, Rathbreaker 60%, Jamanra 59%, Rattlecage 55%); RZ (0.2) Count Geonor 43–53%, Lachlann 76%; GZ (0.3) Risen King 59%, Abomination 41–58%; VN (0.1.x) Rudja 60%, Zalmarath 50%, Abomination 57%. A 100% boss hit appears once (NS 0.4.0, Rust King) on a character 1 level under the area. Both bounds |
| One-shot % (one hit ≥ 100% of par life) | campaign, every rarity and every boss: 0% at par. A one-shot needs a spec that says the attack is one (telegraphed, avoidable); otherwise only a severely under-levelled or under-geared character may be one-shot | The game's rule: one-shot mechanics are for endgame bosses unless a design explicitly includes one. Footage: one single-step 100% drop in 336 big hits censused (KD 170 + NS 166), a boss against an under-levelled character |
| ≥20% hits per hour (information) | ~100 an hour for melee, ~40 for a ranged caster; ≥50% hits 8–14 an hour | Measured. KD 103/h, 7.9/h at ≥50% (0.5+p, melee); NS 103/h, 14.3/h at ≥50% (0.4.0, melee/caster hybrid); RZ 37/h (0.2, Flame Wall caster). Not computed by the reports (they simulate one monster); for playtests |
| TTK normal (p50, par loadout, single target) | 1–3 s | Measured. Speed bound 1.0 s (KD 0.5+p, n=45; biased up by excluding kills under 0.5 s). Middle: 1.5 s (NS 0.4.0, n=85; RZ 0.2, n=27). Struggling bound 3.0 s (VN 0.1.x, n=18, pre-life-cut; NS ~3.5 s early in Act I before gear). Footage is AoE pack play: the simulator's single target should land in the upper half |
| TTK magic (p50) | 1.5–3 × the area's normal TTK (≈ 1.5–6 s) | Measured. Magic:normal time ratio ≈1.3 (KD 0.5+p, n=6 magic; understated: magic monsters die with their packs), 2.0 (NS 0.4.0, n=6; biased short), 3.0–4.7 (VN 0.1.x, n=7). Median ≈2. RZ, GZ and ZZ can't give it |
| TTK rare (p50) | 5–8 × the area's normal TTK (Act I ≈ 5–12 s; Act II up to ~25 s) | Measured. Rare:normal ≈6 (KD 0.5+p, n=7, 6.0 s), 5.2–7 (NS 0.4.0, n=2–4, 7.8–11 s), ≈7 (RZ 0.2, n=3, spread 1.6–23), ≈8 (VN 0.1.x, n=22, 24 s; slow, pre-life-cut, rares with defensive mods). Median ≈6.5. Ratios also estimate PoE2's rarity life multipliers and probably understate them |
| TTK boss: Act I bosses (fight length) | 30–120 s; median ~55–60 s | Measured. Winning attempts: KD median 49 s (0.5+p, n=14; speed bound), RZ 68.5 s (0.2, n=12), NS 81 s (0.4.0, n=12; struggling bound); pooled median 57 s (n=38, three patches). The footage includes phases and immune time; the simulator doesn't simulate boss specials, so its boss TTK should be the shorter |
| TTK boss: act-end bosses | Act I end (Count Geonor): 120–150 s. Act II end (Jamanra, the Abomination): no 0.5 band | Measured. Geonor 125.5 s (KD 0.5+p), 120.5 s (RZ 0.2), 143.5 s (NS 0.4.0): both bounds agree. The Abomination ran 222 s (GZ 0.3), ~392 s (ZZ 0.1.0), ≈517 s (VN 0.1.x): pre-0.5 only, so no band |
| TTK boss: Act II mid-bosses | 30–70 s (speed bound); up to ~150 s (struggling bound) | Measured. KD 31.5–67 s (0.5+p, n=5, Vastiri → Trial); GZ 29–67 s (0.3, practised minions). VN 51–271 s (0.1.x, slow) and ZZ 30–168 s (0.1.0) sit above, partly on 0.1's higher middle-act levels. The twin Ekbab + Iktab fight runs 118–181 s (pre-0.5 only) |
| Deaths per boss, first attempt | ~2 (design intent, aspirational; it fails nothing) | GGG's Jonathan Rogers has said so, through the press. The campaign footage shows 0–0.6 deaths per boss (KD 0.21, RZ 0.25, NS 0.58, GZ 0, ZZ 0.10, VN 0.40), but almost all of those runs are experienced players, so they don't measure a first encounter. Not computed by the reports; for playtests |
| Deaths per hour, first campaign run (information) | 3–8 an hour; 0 for a practised run; over 10 is a struggling signal | Measured. KD 5.5/h (0.5+p, edited); RZ 7.0/h (0.2); NS 11.8/h (0.4.0, 2–3 levels under the area for much of the act); VN 2.5–3.0/h (0.1.x, Act II); GZ 0 (0.3, practised). About a third of deaths are to bosses (18 of 50 in KD, NS, RZ, VN). Trash deaths are 0.5–3 s pack bursts or single ≥50% hits, which the one-monster simulator doesn't reproduce. For playtests |

**Bands the measurements don't touch:** XP pacing and naked hits to die. The spike rule (§5) doesn't rest on them
either. Survivability's time to die (TTD p5 and mean) has **no band yet**: the footage shows pack bursts, not a
standing fight against one monster.

### What would firm these up

1. **A 0.5 (or later) Act II run**, unedited, self-cast or melee, so that Act II's area times, kill ratios and the
   Abomination's fight length come from the current patch and its 21–23 middle-act levels. (KD is the only 0.5+ data
   and stops at the Trial.)
2. **Playtest logs of the game itself:** minutes per area, level in and out, deaths and causes, boss attempts, and the
   player's read of every ≥50% hit. Those replace YouTube bounds with the game's own players.
3. **A second 0.5 Act I run**, a ranged or spell build without edits, to put n > 1 on the 0.5 speed bound and give a
   clean magic kill time.
4. **PoE2's rarity life multipliers** to replace the time-ratio estimate for magic and rare life. They are read now
   (`combat-progression/monster-scaling.md` §4); the magic and rare TTK bands above still rest on the time ratios.
5. **The shape of 0.2.0b's cut** to non-unique life, so the 0.1.x seconds (VN, ZZ) can be scaled to 0.5 or dropped.
   It is read now (`combat-progression/monster-scaling.md` §2); the 0.1.x seconds above are not rescaled.
6. **A pack-burst row in the fight simulator** (several monsters' hits inside 2 s) before deaths per hour and trash
   one-shots can be judged by a report rather than by playtests.

## 5. Spike rule

A spike is a change > 30% in average hits to die or TTK between consecutive main-path areas that isn't marked as a
designed spike (a boss, a miniboss, or an entry a spec names as one). This is an inference from Schreiber's sawtooth
(`combat-progression/balance-maths.md` §1); the 30% margin is a first guess, and so an open design question.

## 6. Content checks

- The game's scaling curve against `Docs/Studio/research/game-design/C_monster_stats_by_level.csv` at levels 1, 5,
  10, 15, 20.
- XP% = life multiplier for every monster unless an override with a reason is set.
- Every GameRules field either matches `combat-progression/poe2-baseline.md` or has a recorded reason in `Docs/CombatMaths.md`.
