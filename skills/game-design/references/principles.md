# Principles

The rules game design works to for this game: the PoE2-baseline rule and what the game leaves out, then the working principles for combat, itemization, skills and gems, and what GGG showed of PoE2 1.0. Each principle has a check. A spec that breaks a principle says why.

## 1. The PoE2-baseline rule

- **PoE2's numbers are the baseline**, from Path of Building for PoE2 **v0.23.1** (data for PoE2 0.5, Return of the Ancients). The game changes numbers later, on purpose, from that baseline, and each change is logged with its reason.
- **A PoE2 number is never stated from memory or from PoE1 data.** It names where it was read: Path of Building's file at v0.23.1, the installed client's file, column or row and build, or an official post with its patch. `references/sources.md` gives the order the sources are tried in and how each is read.
- **Where the client and Path of Building disagree:** data the client ships wins at its named build, and is written beside Path of Building's value in the maths page that holds it (status CLIENT in `Docs/CombatMaths.md`; for a golden constant, `PathOfBuildingGoldenTests.ClientReadings`) and logged in the balance log (`Docs/BalanceLog/`). A formula, or a constant Path of Building enters by hand, stays Path of Building's. A unit or a convention (a table unit as 0.1 m or 0.109 m) is an open design question, not something to settle silently.
- **RePoE and poe2db are cross-checks and finders, never the source of a number.** A number that rests on one is a lead: read it again in the client when it is next touched.
- **What may be copied from PoE2's files:** numbers, tags, formats, rules, code and methods, for data, formulas and rules (the combat maths, items, loot, encounters). Its assets never, and nothing from its files goes to an image model.
- **For skills, gems and their trees, PoE2 is inspiration, never a template.** PoE2's magnitudes, trade-offs, costs, timings and effect shapes are taken. A skill's core mechanic, a class's signature system (stances, stealth, transformations) and a set's roles one for one never are. Design the mechanic, then size it with PoE2's numbers. PoE2's formulas for damage, costs and cooldowns still apply (the spell formula, the attack curves, cost and cooldown rounding: `skills-and-gems/poe2-gem-baseline.md`). What a skill effect shows (its shapes, timing, colours and how it reads the skill's mechanic) is design as well.
- **Every `GameRules` field either matches `combat-progression/poe2-baseline.md` or has a recorded reason in `Docs/CombatMaths.md`.** A row is marked as a deliberate deviation only with its reason and date written beside it.
- **PoE2 1.0 (shown at ExileCon 2026, released 11 Dec 2026) is evidence, not baseline.** The references' 1.0 sections say what GGG showed and why. Numbers move only with Path of Building's 1.0 export, and supports only when the support redesign is opened.

### What the game leaves out, keeps and adopts

- **Excluded from the game, never proposed:** spirit, charms, light stun, heavy stun, the stun meter or buildup, armour break, electrocute, pin, deflection, endurance, frenzy and power charges.
- **Kept:** the game's PoE1-style chance to stun, and flask charges.
- **One exception to the stun exclusion:** the player's heavy stun, 3 s, from a hit while sprinting only. It has no meter and is never applied to monsters (`Docs/Specs/combat/SPEC-047-sprint.md`).
- **Adopted from PoE2:** ailments that build up from damage (ignite and shock chance, chill size, freeze buildup against the ailment threshold), exposure, attributes (Str 2 life, Dex 6 accuracy, Int 2 mana) and the resistance penalty (none until Act I is completed, −10% per act, −60% endgame, applied on completing an act). The rows are in `Docs/CombatMaths.md` §1 to §3.
- **Not decided:** aggravate. Daze, maim, hinder and blind are undecided status effects. Never assume any of them.

### Scope today

- The ten Act I gems, two per weapon class, are open to design and redesign. No other new gem is made. The game's other skills, supports and items stay playable and balanced and are not redesigned.
- The game has no set builds: a character is whatever the player puts together from skills, supports, weapons and items.
- Nothing is balanced past character level 20 or item level 20. Data beyond those levels is kept as data.
- Anything that needs the story waits for it (a boss's or named rare's narrative, an area's monsters following its story).
- Glacial Bloom's gameplay and look are not touched.
- Nothing made as early test content (the first monsters, areas, items, loadouts, skills and supports) is a rule, an example, evidence, a band or a baseline. Today's monsters are temporary, but they follow every monster rule until real monsters replace them: a new or changed monster rule says how they take it. They follow the rules and never teach them, so a report read on them is information only. Where a report has only an early-test measure (a route, a par loadout), which production measure replaces it is an open design question.

## 2. Combat and encounters: G1 to G20

These twenty are inferred from GGG's statements and changes (patch notes for 0.2, 0.3.0 and 0.5.5, press interviews with Jonathan Rogers and Mark Roberts, and Path of Building's data). GGG did not state them in these words. G16 and G18 are not in the table: G16 (a manifesto with every balance pass, and the timing of nerfs and buffs) is not a design principle here, though the manifesto itself stays a tool (`tuning-workflow.md` §4), and G18 is folded into I-4. None assumes an excluded system.

G7, G8 and G14 are direction: their numbers (a gap length, a ranged share, a hazard's duration) are set per spec, each recommended from its nearest PoE2 row and stated there as an open question. There is no global number.

| # | Principle | How to check |
|---|---|---|
| G1 | **Combat first, difficulty follows.** A spec states the decision a monster or boss forces (move, dodge, change target, change skill) before its numbers. A monster that forces no decision is filler | The spec's "decision forced" line is filled |
| G2 | **Every threat is readable and avoidable by play.** Each damaging attack has a wind-up, an indicated area equal to its hitbox, and a way to avoid it by moving or rolling. Unavoidable attacks are marked (GGG's red flash) with their exemptions from defences listed | The monster numbers sheet lists wind-up and avoidability per attack |
| G3 | **Budget learning deaths for bosses.** About two deaths per boss on a first attempt, as design intent for playtests, never a report check. Early bosses teach one mechanic. A death returns the boss to full life (only the boss resets) | The boss spec names the mechanic taught and writes the reset rule. The two deaths are read in play, never checked in a report |
| G4 | **Fast means fragile; tough means slow.** Spread life deliberately (GGG: about 10× within a type). Rushers die fast. Brutes are slow, telegraphed and durable | Monster sheet: the speed × life product is flagged above twice the median of PoE2's own varieties (Path of Building's `Spectres.lua`, the client's `monstervarieties`), never of the game's first test monsters |
| G5 | **Rarity must read.** A monster's life and danger never contradict its rarity colour. No normal minion out-lives a magic monster of its tier | The rarity table check in the time-to-kill report |
| G6 | **No damage sponges.** A long fight gets its length from phases and mechanics, not raw life. When time to kill runs long, check life and armour first. A top boss's first kill is a real fight | The time-to-kill report against its bands; the boss spec lists phases |
| G7 | **Leave the player room to act.** Fast attackers have gaps. Speed mods never roll on already-fast monsters. Fast melee back off after attacking. Each area caps its ranged share. Each gap length and ranged share is set per spec from its nearest PoE2 variety's row | Monster sheets flag gaps and speed mods; the area's ranged share against the cap set for it |
| G8 | **Ground hazards stay readable.** Lingering pools last a few seconds. Damage area equals the visual. Arenas are uncluttered. GGG's 4 s is an example, not the game's number: each monster hazard's duration is stated in its spec as an open question, recommended from its nearest PoE2 row. The player's own ground skills follow S20 and the durations in their specs | The spec lists the hazard's size, and its duration as an open question |
| G9 | **Give targets an identity.** Bosses and key monsters get a specific resistance and a weakness, not all-resistance | The boss spec's resistance row isn't uniform |
| G10 | **Debuffs weaken up the rarity ladder.** Curses, exposure, slows: less effect on magic, rare, unique (15/30/50%). No boss is locked down permanently | Ailment tests per rarity; the post-freeze window exists |
| G11 | **One job per defence; the same rule for every hit, except where PoE2's baseline has an exception or a spec gives a reason.** A layer applies to all hits unless the attack is marked unavoidable. PoE2's own exception stands: the player's spells always hit, monsters' spells can be evaded, ground damage never is (`Docs/CombatMaths.md` §2, "Spells"). This is inferred from GGG's changes; no source states a philosophy per layer | The hit pipeline spec has no per-delivery rule ("attacks only") that is neither PoE2's exception nor written with a reason |
| G12 | **Caps keep every layer short of immunity.** Explicit caps (block 50% base, evade 95%, overflow 1.5×), each with a reason in the maths page | Every cap row in `Docs/CombatMaths.md` has a reason |
| G13 | **Death costs time, not the play session.** Campaign deaths cost the instance or the fight. Endgame content has limited attempts, with rewards banked in chunks. The campaign half is PoE2's rule. The endgame half is the principle for the endgame, which sits nearer character level 64/65 and is balanced only when its act is the one being worked on | The death-penalty spec; an endgame spec names its attempts and how its rewards bank |
| G14 | **Calibrate campaign and endgame separately.** A change aimed at one band is re-run through the other's reports before it ships. Until an endgame exists, the test plan's regressions row says "campaign only" | The test plan lists both bands, or "campaign only" while there is no endgame band |
| G15 | **Fix the outlier, not the multiplier.** Find the specific monster, area or boss in the death and time logs before touching a global number | The manifesto's evidence names the outlier |
| G17 | **The most-used build is a suspect.** A dominant skill, item or build is a probable bug before it's a success | Usage data from the playtest log, and later telemetry |
| G19 | **Teach in the game.** Encounters and tooltips teach mechanics. No power needs outside knowledge | The spec's "how the player learns it" line |
| G20 | **Ship small, revert fast, write down why.** Every number change carries a one-line reason and a patch tag. A change that misses is reverted, not defended | A change log entry exists, with kept or reverted |

Diablo IV's patterns and pitfalls are in `combat-progression/precedents.md` §2 and §3 (E1 to E11, F1 to F9).

## 3. Project principles

| # | Principle |
|---|---|
| J-1 | PoE2's numbers are the baseline; changes are made later, on purpose, from it |
| J-2 | Gameplay before graphics. Skills, gems and items are designed inside the scope in §1 |
| J-3 | Numbers live in data (`GameRules`, content assets) and in the maths pages (`Docs/CombatMaths.md`, `Docs/ItemMaths.md`, `Docs/SkillMaths.md`). A number changed in one is changed in the other in the same change |
| J-4 | A passing report is not proof of fun. Fun and feel are judged in play |
| J-5 | Engineered like a AAA game: content migrations, tests and the definition of done in `Docs/Engineering.md` |

## 4. Itemization: I-1 to I-20

Working principles, all inferred from the evidence (GGG's posts and talks, Diablo's history, Last Epoch). Where a later source corrects an earlier reading, the later wins and the correction is in the Notes column.

| # | Principle | Notes | How to check |
|---|---|---|---|
| I-1 | Finding items is the core loop; crafting and trade serve it; "a monster could drop my upgrade" stays true | | Upgrades from drops per area |
| I-2 | Quality over quantity, cut at the source (rarity floors, culled tiers, fewer better containers), without relying on a filter | GGG did this in 0.2.0g | Pickups per minute, value per pickup |
| I-3 | Rarity bonuses live in content, not on the player; player rarity small or with diminishing returns | GGG means to remove player rarity | Rarity sources listed per drop |
| I-4 | Guarantee the floors: boss rares, guaranteed container rarity, fixed campaign currency, so the campaign has a gear floor (G18 folded in) | | Guarantees listed in the loot table |
| I-5 | Rares carry builds; uniques change how you play; stat-stick uniques only as a labelled, banded category | Open choices, asked with each unique spec: how many uniques grant skills (today no item grants a skill), and chase uniques | `templates/unique-spec.md` filled |
| I-6 | Top tiers are rare by weight, tuned by a sweep. The game uses PoE1's weights | At a level-60 cap the top % physical tier is 2.7%, not 0.66% | The tier-frequency sweep |
| I-7 | Affix values follow the monster curve: flat ≈ ×9, rates ≈ ×3 over L1–60; two-handers ≈ 1.4× | | The ladder against PoE2's affix tiers (`Docs/Studio/research/game-design/itemization/B_affix_tiers.csv`; `itemization/affixes.md`) |
| I-8 | Decide where power comes from and write it down | The share is in `itemization/item-budgets.md` §1 | `itemization/item-budgets.md` §1 answered |
| I-9 | A budget per item level; uniques priced against the rare they replace; gem-level and flat-damage mods strongest | | The budget table in the spec |
| I-10 | Few affixes, each meaningful; tiers on the tooltip | The evidence's "3–6 fits" conflicts with the game's rare affix count (`Docs/ItemMaths.md` §4, the Rare affix count row) | The tooltip shows tiers |
| I-11 | Crafting is random with agency, with no destructive late failure; perfect stays rare | How random each currency is is an open choice, asked with each currency spec. GGG puts determinism at "a two or three" of 10 | The crafting simulation |
| I-12 | Grow crafting in layers; each currency fills a gap, adds at the top, and is simulated before it ships | | The simulation in `templates/currency-spec.md` |
| I-13 | Every currency has a use, a source and a sink; drop rates set by how fast crafting burns it | | Currency per hour against spend per hour |
| I-14 | Gold is the untradeable sink | "Items don't sell for gold" is PoE1 3.25's rule. PoE2's 2023 build sold items for gold; PoE2 0.3 makes gold the buyer's fee | Gold sources and sinks per act |
| I-15 | Tune drop rates for the trading player, with friction on purpose. The trade form, binding and solo self-found play are in `itemization/economy-and-trade.md` | GGG's Trade Manifesto; solo self-found needs about 10× the upgrades | The par player stated in the spec |
| I-16 | Duplication and bots are design risks from day one: the server creates items; ids and creation logs; a rollback plan | Diablo II 1.10's item ids; Chris Wilson, 2026 | `itemization/economy-and-trade.md` §5 |
| I-17 | Calibrate the campaign separately: upgrades per area, no one-rarity stretches | Diablo IV 2.5.0's rarity pacing | Campaign and endgame both reported |
| I-18 | Bases climb in steps with requirements and distinct identities; model and icon belong to the base | GGG: "no base type that repeats" its art. The arm cannon's line is in `itemization/bases.md` | `templates/item-base-line.md` |
| I-19 | Add power layers rarely, each with a rescale plan | Diablo IV's item power 925 → 540/750 | A layer's spec names its rescale |
| I-20 | Simulate before shipping, explain when shipping; nerfs at cycle boundaries | Diablo IV 1.1.0's "never again" | The manifesto and the change log |

### Dated principles from developers' talks and videos

Each is what a developer said, with who and when. IV-28 is a commentator's view, not a developer's.

| # | Principle | Who, when |
|---|---|---|
| IV-1 | Every mod must be felt ("at least … 5% … so you can feel the difference") | Wilson, GDC 2019 |
| IV-2 | Harsh diminishing returns keep old tiers valid; no "content train" | Wilson, GDC 2019 |
| IV-3 | Items are sacrosanct; the server is authoritative; no dupes | Wilson, GDC 2019 |
| IV-4 | Uniques: the best item for somebody, not for everybody | Sidhartha, ExileCon 2023 |
| IV-5 | No rare mods on uniques | Rogers, PoE2 0.5 |
| IV-6 | A kill drops something, but a rare can't drop from every kill | Rogers, ExileCon 2023 |
| IV-7 | Crafting is checked against the ground; no reset to white | GGG, Mar 2025 |
| IV-8 | Determinism at "a two or three" of 10, never for the best items | Wilson, 2021 |
| IV-9 | No craft step guarantees minimum power | Wilson, 2021 |
| IV-10 | A tradability change must not raise use | Wilson, 2021 |
| IV-11 | Raise the crafting floor, keep the top; no spammable currency; scope each crafting system | Rogers, Feb 2024 |
| IV-12 | Don't fix a thin campaign with more gear: saturation on rares kills gear changes | GGG, PoE2 0.2 (Apr 2025) |
| IV-13 | No bad-luck protection | Rogers, Feb 2024 |
| IV-14 | Difficulty equals reward; rewards in proportion to a monster's life | GGG, PoE2 0.4–0.5 |
| IV-15 | Power must cost time ("if it cost you a lot then yeah you can be a god") | GGG, PoE2 0.5 |
| IV-16 | Nerf before about 20% of players adopt a build ("pulling the ladder up behind them") | GGG, PoE2 0.3 |
| IV-17 | Keep almost everything tradable; the economy can't be tested internally | GGG, PoE2 0.5 |
| IV-18 | Let players answer prices by choosing reward types, or one good inflates | GGG, PoE2 0.5 |
| IV-19 | Gold measures play and gates trade; items don't sell for gold (PoE1 3.25 only) | Roberts, Jul 2024 |
| IV-20 | Less is more; items support builds; rarity = power | Day, BlizzCon 2013 |
| IV-21 | A legendary's worst roll stays viable | Shimizu, BlizzCon 2013 |
| IV-22 | Currency modifies random, never replaces it | Day, GDC 2017 |
| IV-23 | No nerf without a compelling alternative; meta changes at predictable times | Diablo IV, Jul 2023 |
| IV-24 | Bind at craft so crafting can be deterministic | Diablo IV, Season 4 |
| IV-25 | "Don't ruin the chase"; no selling of convenience or power | Eleventh Hour Games, 2021–22 |
| IV-26 | Rollbacks game-wide; hidden results rolled at reveal; no restorations (his personal view after GGG) | Wilson, Jan 2026 |
| IV-27 | Restriction grows with ease of trade | Brevik, ExileCon 2023 |
| IV-28 | Keep only the output randomness that helps | Ma via Mark Brown, 2020 |

### Drop-system standing rules

Memoryless rolls on tradeables. Pity, duplicate protection and smart loot only where outputs are bound. Every targeted source tested by drops per hour at population scale. GGG's guardrails for targeted farming. No paid randomness for power. The rules in full: `itemization/drop-systems.md` §3.

## 5. Skills and gems: S1 to S23

Working principles, drawn from what GGG and Blizzard have said and from general design practice (Lost Ark, Last Epoch, Magic: The Gathering, Hades, Slay the Spire, Into the Breach). None assumes an excluded system (spirit, charges, any of PoE2's stuns, armour break, electrocute, pin, deflection, charms).

| # | Principle | How to check |
|---|---|---|
| S1 | **Each skill works alone first**, then its setups and payoffs; combos optional but rewarded, checked at endgame, and breakable by monsters. GGG called the opposite its 0.2 "mistake"; at ExileCon 2026: "the combo gameplay is always there for you should you want to do it" | The spec's "alone" section is filled before its combo section |
| S2 | **No support or node every build of a skill takes**: if it would be, it belongs in the base skill or a passive. A support is a real choice | Sweep pick share per node and support; flag any taken by all builds |
| S3 | **Behaviour from the tree, magnitude from gear**: items level a choice, never pick it. Exception: special endgame uniques may do both, which is not Act I's concern. (Diablo III's items picked behaviour, then sets dictated builds) | The spec lists which layer each effect lives in |
| S4 | **Every node and modifier must be felt**: no rounding-error numbers; a downside may buy a bigger one | The node's effect at its first point ≥ the felt threshold in the spec |
| S5 | **A behaviour node shows a visible change**; a variant without one "felt … broken". Cut nodes the screen can't show | Each behaviour node names its visible change (`skills-and-gems/readability.md`) |
| S6 | **Prefer conditional "more" to unconditional; keep a ledger of every "more"** as a report, with **no ceiling**: neither PoE1 nor PoE2 caps "more"; be careful where it is used. (Diablo IV's lesson is opt-in conditions, not a ban) | The multiplier ledger per spec |
| S7 | **Triggers pay**: a cost, an internal cooldown or a slot; triggered skills aren't casts and don't trigger others | Trigger branching factor < 1 in the sweep |
| S8 | **Decay, not caps, for repeats and chains** where a chance can recur (Last Epoch's ×0.8) | Expected repeats bounded in the abuse checklist |
| S9 | **Cooldowns only for a stated reason; never shared implicitly; no cost or cooldown floor.** A skill may in principle become free, but nothing in today's content may reach it: PoE2's rounding applies, and no content reaches a free skill | The spec gives each cooldown a reason; the sweep shows no cost reaching 0 under today's stackable reductions |
| S10 | **Mana is friction for every class** (every class budgets mana, so there is no spirit), felt by casters most, never a wall in the campaign's first levels | Sustain per skill at the gem levels a level 1–20 character can use |
| S11 | **Nerf to 110, not to zero; cut the stacked top-end multiplier, keep the base; outliers down first, then the middle up** | The manifesto states the target and what's kept |
| S12 | **A new skill is judged against the best existing ones**, counting its downsides and animation length. It may be outright stronger than every other, with a written reason. (Diablo III's rule of thumb: 5% over is fine, 50% is not) | The new gem compared against its weapon's best existing skill |
| S13 | **Every skill has a place, measured by pick rate, not equal power**; read non-use as the signal | The least-used skill's viability test |
| S14 | **A skill that does everything becomes the only button** | The spec names what the skill is bad at |
| S15 | **Bound the number of modified skills** (trees, big supports). Every equipped skill carries a tree, so the skill bar is the bound | The spec respects the bound |
| S16 | **Transformations sit deeper and cost more than small numbers** | Tree template: behaviour nodes past the first tier carry a price |
| S17 | **A respec cost forces bonuses to be weak**; small trees of behaviour choices switch cheaply. Respecs are free for now | The respec rule is stated with this trade-off |
| S18 | **Weapon skills keep their weapon's identity**; mobility set per weapon | The table in `skills-and-gems/weapons-and-skills.md` |
| S19 | **Tags are keywords with one meaning, applied consistently** (GGG: "consistency is the primary goal of gem tags"). A tag that something rewards adds unplanned interactions; that second half is an inference | The tag audit in every spec (`skills-and-gems/tags-and-keywords.md`) |
| S20 | **Readability is a design constraint**: hitbox matches the visual, telegraphs fully reliable, area and object counts capped for clarity; at most one or two voice lines a dangerous skill ("Telegraphing is balance. Less is more") | Readability rules in the spec; a dangerous skill's voice lines counted, at most two (`skills-and-gems/readability.md` §7) |
| S21 | **Late, rare power is hard to test: simulate it before shipping** | The sweep covers every support and full tree |
| S22 | **Power spikes are rare, earned, priced and transformative, never a plain doubling everyone takes.** A rare support is transformative: its power comes from the transformation, not from "more" modifiers | Support specs: power from the transformation, a price stated, no unconditional "more" |
| S23 | **Power must be earned, not slotted**: a cheap combination must not trivialise content | The multiplier ledger at the cheapest realistic build |

## 6. PoE2 1.0: what GGG said at ExileCon 2026

GGG's own statements about 1.0 (the keynote, the PoE2 Q&A, the gameplay demo, the Duelist and Shadow talk, the boss design talk, and the Act 5 gameplay showing with Mark Roberts commentating). They are working principles with their checks. XC6 is folded into S1 and XC10 into S20, so neither is in the table. XC4, XC9, XC14, XC15 and XC16 rest on quotes heard by machine transcription and not checked by ear.

1.0 stays evidence, not baseline: no number moves on these rows. 1.0's numbers wait for Path of Building's 1.0 export (`skills-and-gems/poe2-gem-baseline.md` §11).

| Id | Principle | Applies | How to check |
|---|---|---|---|
| XC1 | **No trap supports.** Every support a skill recommends is a good choice; a utility support is worth its slot on its utility, with no damage bolted on | When supports are redesigned; the 8 existing supports stay frozen until then | The redesign adds a "recommended for" line to `templates/support-spec.md`, and each recommended pair is checked against the skill's best alternative |
| XC2 | **A unique does something.** Not "a number multiplying another number"; a mechanic that changes play, and it scales to the endgame. This is the principle, not the method: 1.0's tool, a skill granted by the unique, stays closed, because no item grants a skill in this game. Reopening it is an open design question when uniques are next touched (`itemization/uniques.md` §6a) | Now; it agrees with I-5 and with Onslaught on a levelling unique | The unique spec's purpose line names the mechanic it changes, not only a number (`templates/unique-spec.md`) |
| XC3 | **The passive tree multiplies what items give.** No node every player must take (no flat life, no crit chance); "the gear gives you the chance and the tree amplifies the damage" | When the passive tree is built; today's tree is a damage allowance only, so nothing changes now | The tree's spec: no node every build takes (S2's sweep), and each multiplier names the item stat it amplifies |
| XC4 | **Scarce ailment, bigger effect.** An ailment every build gets for free has to be weak; one that is hard to apply can be strong, and consumers can trigger off it | Direction now; no ailment number moves before Path of Building's 1.0 export (the ailments stay 0.5's, `combat-progression/ailments.md`) | A new ailment, support or tree spec that makes an ailment easier to apply says what its effect gives up, or why not |
| XC5 | **A combo has a setup, a convert or build step, and a consumer**, so it takes at least two skills; unlimited stacking alone leaves "keep on applying it". Every skill still works alone first (S1) | Now | The spec's combo section names its setup, its convert or build step and its consumer, and the skill each lives on (`skills-and-gems/combos-and-triggers.md` §5) |
| XC7 | **Existing mechanics and shared keywords over class-only ones:** no "steel charges"; one term means one thing everywhere | Now | A new tag, keyword or mechanic names the existing one it couldn't be, and keeps one meaning everywhere (`skills-and-gems/tags-and-keywords.md` §6) |
| XC8 | **Generosity that costs no balance:** grace periods (stealth unbreakable for about 0.5 s) "make the game feel more fair" | Now; each grace window is a number players feel, so each is stated as an open question with a recommendation | The skill spec lists every grace window as an open question; none is settled in the text (`templates/skill-spec.md` §13) |
| XC9 | **Balance before difficulty;** never nerf player power and raise difficulty in the same patch: "now every character sucks and nothing's viable" | Now | The manifesto's goal says whether the pass moves player power or difficulty, never both (`templates/balance-manifesto.md`; `tuning-workflow.md` §8) |
| XC11 | **Simple and good beats complex:** "very easy to design a complex feature … a lot more difficult to design something that's both simple and feels good"; five stat tabs on one skill is "too much" | Now; the per-gem trees are where complexity would creep in | The skill spec's tooltip and the tree's node count: each extra stat line or node says what it adds that a simpler version doesn't (`skills-and-gems/readability.md` §6) |
| XC12 | **The core mechanic goes on the first skill** a player gets: "we can't risk players missing it". Extends G19 | Now | The first of each weapon's two Act I gems, and the weapon's basic attack (its tree, once it has one), carry the weapon's core mechanic; the spec names it (`templates/skill-spec.md` §1) |
| XC13 | **Meet the expectation, then surpass it** (swords feel like melee first) | Now | The skill spec's fantasy line names the expectation it meets before its twist (`templates/skill-spec.md` §1) |
| XC14 | **A smaller fight is a named rare,** a rare plus one or two authored mechanics and a specific drop; its life and XP are the rare row's (PoE2 ×8.0 life, ×5.0 XP) unless its spec says why not. **Every boss is epic:** a boss's minimum grade is epic, and none of today's monsters is a boss. The rare's narrative, quest line and secrets wait for the story | The named rare now; every boss epic now (`encounters/bosses.md` EB13); the narrative with the story | The named rare's numbers sheet (`templates/monster-numbers.md`, Rarity): the rare row's multipliers, its one or two mechanics, its drop; no narrative before the story |
| XC15 | **At most two areas share a monster set;** a monster from elsewhere returns as a variant or in a new composition. An area copies PoE2's number of monster types, on the production maps only (the Waterlogged Culverts today) | With an act's monster table; the count on each production map (`encounters/archetypes.md` EA12) | The act's monster table: no set in more than two areas; each returning monster names its variant or its new composition |
| XC16 | **An area's monsters follow its story** (the Slums' women and children, the Cisterns' vermin). Waits for the story | When the story is back | None until then |
