# Zone schema and level flow

> **Proposal.** The five zone names come from `docs/backlog.md:61` and stay provisional until neVs
> confirms them (design authority: `AGENTS.md` rule 6). The schema itself adds no content decision:
> every range, prop, robot and checkpoint here is read from `docs/milestone-1.md` (route and S19),
> `game/modules/world/notstrom_layout.gd` (zone lines, encounters), `game/data/route_layout.gd`
> (props, checkpoints, PA cues), `docs/design/puzzles.md` (puzzle and pressure-task slots),
> `docs/design/sound-bible.md` (sound) and `docs/bestiary/` (robots). Art, scenes and code are out
> of scope for this file.
>
> Spelling: ASCII forms, as in the task and the code (`Serverraeume` = Serverräume,
> `Pruefparcours` = Prüfparcours, `Quarantaene` = Quarantäne).

## The five zones

Zone order along +x is both the backlog order and the order of the first route. Zone lines are the
live `zone()` boundaries (`game/modules/world/notstrom_layout.gd:37-42`); the HUD labels in the
third column are what players read today (`game/data/ui_texts.gd:149-153`).

| # | Zone (proposal name) | HUD label today | x (m) | Content anchor |
|---|---|---|---|---|
| 1 | **Montagehalle** | `01 / ARRIVAL` | -3 … 11 | wake-up, robot arm, first guard |
| 2 | **Serverraeume** | `02 / SERVICE` | 11 … 24 | night-shift service wing, shortcut door, power sector |
| 3 | **Logistik** | `03 / SUPPLY` | 24 … 29.5 | shield, **checkpoint 1**, workbench |
| 4 | **Pruefparcours** | `04 / SECURITY` | 29.5 … 70 | squads, ambushes, **relay checkpoint**, pressure task |
| 5 | **Quarantaene** | `05 / AIRLOCK` | 70 … 83 | overseer arena, exit lock |

Glossary terms used literally: **route** (`lab_route`), **checkpoint**, **pressure task**,
**alarm**, **announcement**. Robots are named as in `docs/bestiary/`: **guard**, **shield bearer**,
**sentinel**, **dog**, **drone**, **overseer**. The route's own encounter ids (`first`, `duelist`,
`hound`, `freight_raider`, `brute`, …) are always given with the type they implement; `duelist` and
`brute` are chassis roles, not extra robots (`docs/milestone-1.md:38`). The **welder** and the wall
camera are hazards, not robot types (`docs/glossary.md:16`, `docs/milestone-1.md:38`).

## 1 Montagehalle — x -3 … 11 (today `01 / ARRIVAL`)

**Purpose.** The wake-up: Rend rises in the production hall, takes his first weapon out of the world
(a torn-off humanoid arm) and lands his first hit (`docs/design/story.md`, beats 2–3; S14). Nothing
here gates; the zone exists to teach move, grab, strike.

**Mood — light.** Clean first-room architecture (enamel piers, wall cladding, satin floor;
`game/modules/world/factory_corridor.gd:3-5`), full fixture energy, one cool service lamp at x 3.0
(`route_layout.gd`). East of the room a compute recess glows behind glass at x 10.5–13.4.

**Mood — sound.** The factory ventilation bed (40–100 Hz, same level in every zone,
`docs/design/sound-bible.md:13,18`). The escape alarm (`modules/world/alarm_sequence.gd`) runs
while the guard of this room still stands, with the PA line "escape" 1.2 s in
(`game/lab_route.gd:729-734`); arming Rend provokes that guard (`game/lab_route.gd:1237-1240`).
The robot arm sounds hydraulic hiss plus heavy steel (sound bible pillar 4).

**Mood — props.** Robot arm on the storage table (x 1.8), entry workbench (x 8.9, locked until the
first guard falls), supply crate (x 4), one throwable case (x 3) to learn the throw on, damaged
cable overhead (x 4.65); the room is built as assembly-sector architecture
(`modules/world/clean_factory.gd:2`). The blank rows on hooks that the name evokes (vision:
"Montagehallen mit Hakenreihen und Rohlingen", `modules/world/assembly_line.gd`) are authored in the
assembly bays further east, see open question 1.

**Robots (`docs/bestiary/`).** `guard` — encounter `first`, x 8.5, role 0 baton, territory from
x -3 (`notstrom_layout.gd:11`); 2 HP, 3 shards as first salvage (`game/lab_route.gd:430`).

**Hazards.** None authored. The readable-danger pillar still applies to the guard's tells
(`docs/project-brief.md` pillar 2).

**Puzzle / pressure-task slots.** None (`docs/design/puzzles.md`: "01 / ARRIVAL — first combat
encounter, no puzzle").

**Entry / exit.** Entry is the game start after the intro comic (S17, unskippable on the first
run); the spawn point is (0, 0.1, 0). Exit east, ungated, at x 11.

**Checkpoint rule.** None. Death respawns at the start spawn point; shards are kept (decision 0006,
`docs/glossary.md:22`).

## 2 Serverraeume — x 11 … 24 (today `02 / SERVICE`)

**Purpose.** The dark night-shift wing behind the first sliding door: the plant still works with no
one in it. It hands over the two navigation tools of the route — the one-way shortcut door and the
death-cache plinth — and asks for the first real fight at range (story beat 4).

**Mood — light.** Night mode: fixtures dim to a reduced level below x 29.5
(`factory_corridor.gd:8-9`), failing tubes flicker, alarm beacons turn on every second pier, cyan
and amber LED rows stripe the cabinet banks at x 19 / 23 / 27, and ambient energy dips between
x 19 and 27.5 (`modules/world/power_sector.gd:40-52`).

**Mood — sound.** Ventilation bed plus the one extra layer the sound bible allows: server rooms add
100/200 Hz transformer hum and a 1–4 kHz fan band within 6 m of the racks
(`docs/design/sound-bible.md:13,18,63`, `audio/ambience/server_fans.wav`). The PA announces the
lockdown at x 16.8 (`route_layout.gd`, PA_CUES).

**Mood — props.** Glazed compute bays with status LEDs (first bay x 16.35,
`factory_corridor.gd:197-203`), shortcut door x 16.5, death-cache plinth with the lab armour x 18,
cabinet banks x 19 / 23 / 27, throwables x 20.6, breakable supply crate x 21.5.

**Robots (`docs/bestiary/`).** `guard` — `maintenance_guard`, x 24.8, scattergun, 5 HP, 2.4 m/s,
territory from x 18 (`power_sector.gd:61`; stands just east of the 24 m line, see open question 2).
`drone` — the power-sector pair at x 20.0 and 26.0, awake past x 17.2, 2 shards each
(`power_sector.gd:72-79`, `docs/bestiary/drone.md:45-46`).

**Hazards.** Wall camera at x 19.3 (`factory_corridor.gd:49-51`): range 9 m, calls robots within
14 m, 8 s cooldown, and a crouching Rend goes unseen (`modules/world/security_camera.gd`). Low
light as a readability hazard. Drone dive and blast (1.7 m radius, 2 damage).

**Puzzle / pressure-task slots.** `puzzle_wire_match` step 1 (fusebox door) and
`puzzle_valve_sequence` step 1 (steam sublevel) — both post-M1 (`docs/design/puzzles.md:20,75,108`).
No pressure task here.

**Entry / exit.** Entry at x 11. The sliding door at x 16.5 opens as Rend comes within 1.5 m at any
depth lane and stays open (`game/lab_route.gd:241-242`) — it is the one-way run back toward the
start, not a gate. Exit east at x 24.

**Checkpoint rule.** None; the shortcut door is this zone's return line. Robots that follow Rend in
stop 2 m short of the next checkpoint (`game/lab_route.gd:161-164`).

## 3 Logistik — x 24 … 29.5 (today `03 / SUPPLY`)

**Purpose.** The safe harbour and issue room of the plant: Rend takes the shield, activates the
first checkpoint and reaches the workbench (story beat 5; `docs/scope-first-route.md` R4). This is
where the loop "spend, get stronger, go deeper" becomes visible.

**Mood — light.** Reads as safe: a teal service lamp marks the checkpoint at x 26
(`route_layout.gd:33-40`, `SERVICE_LAMPS`) and the night dim lifts toward x 29.5. Safe ground is
signalled by light and a music change (scope §R4).

**Mood — sound.** Ventilation bed back at full level, exploration drone at 60–70 BPM / −24 LUFS-I,
the checkpoint chirp `audio/radio_chirp.wav` on save (sound bible event list, `:96`). The PA
"assembly" cue at x 30.5 is the first voice of the next zone.

**Mood — props.** Salvage shield on the main path (x 24), checkpoint console (x 26, z -0.85),
supply stack (x 25.9), lab workbench with the reinforced arm (x 28.5), a calibration bay behind
glass at x 28.15.

**Robots (`docs/bestiary/`).** None of its own. Two power-sector spawns stand east of the x 24
boundary — the `maintenance_guard` (24.8) and the second `drone` (26.0) — see open question 2.

**Hazards.** None authored. Robots will not cross into the console's radius: they stop 2 m short of
a checkpoint (`game/lab_route.gd:161-164`, `docs/bestiary/dog.md:28`).

**Puzzle / pressure-task slots.** `puzzle_coolant_blend` step 1 in the coolant tank room (post-M1,
`docs/design/puzzles.md:31`). No pressure task.

**Entry / exit.** Entry at x 24 from Serverraeume, exit at x 29.5 into Pruefparcours; both ungated.

**Checkpoint rule.** **Checkpoint 1 at x 26** (S19, `route_layout.gd`): interact within 1.6 m →
save, full heal, respawn point (`game/lab_route.gd:305-313`); the kiosk offer (heal + upgrade list)
belongs to this console (scope §2, delivered by P27/P39). Activating it clears the relay flag, so a
death after that returns here and not to x 58 (`game/lab_route.gd:308`).

## 4 Pruefparcours — x 29.5 … 70 (today `04 / SECURITY`)

**Purpose.** The long gauntlet where the plant tests what walks into it and then stops it: squads,
a shield wall, ambush alcoves, cameras and the single lethal pressure task (story beats 6–7; S13,
S16). It is also the stage of the later reveal, the parcour where humans are run
(`docs/design/story.md:94`).

**Mood — light.** Brighter industrial wash with one warm lamp at x 39 and cool lamps at x 50 and 63;
amber alarm beacons on the piers; the only warm colours left are warnings — sentinel head rings,
attack chevrons in amber and copper (`docs/project-brief.md` S9, amber `#F2B05E`). Overhead, two
production lines carry torso shells above the floor strip at x 33–45 and 55–65
(`factory_corridor.gd:53-57`).

**Mood — sound.** Full room tone; the PA walks the zone: "assembly" 30.5, "intact" 44.5,
"capture" 57.5 (`route_layout.gd`). Drone lock-on beeps quicken from 0.28 s to 0.07 s
(`docs/bestiary/drone.md:13`); the pressure door announces itself 2 m ahead and ticks every whole
second (sound bible `:92-95`, ruling 4).

**Mood — props.** Assembly bays with welding robots at x 34.05 and 51.75
(`factory_corridor.gd:186-195`), alcoves at x 45.85 and 63.55, sightline cover x 40.8 and freight
covers x 46 / 60, coolant canister x 37.1, weapon bench x 51.5, throwable stacks
x 37.4 / 44.1 / 49.3 / 60.8 / 66.4, supply crate x 67.

**Robots (`docs/bestiary/`).** `shield bearer` — `duelist` x 32.5 and `freight_duelist` x 56
(`docs/bestiary/shield-bearer.md:33-34`, `notstrom_layout.gd:12,16`); `guard` — `guard` x 40
(smg), `freight_raider` x 48 (pistol), `relay_guard` x 64 (energy rifle) and the half-built
`awakened_blank` x 37.2
(`notstrom_layout.gd:13,15,17`, `route_layout.gd:46`); `dog` — `hound` x 43.5
(`notstrom_layout.gd:14`); `sentinel` — one per open alcove, x 45.85 and 63.55
(`docs/bestiary/sentinel.md:32`); `drone` — x 45.5 and 62.0 (`route_layout.gd:49`). Role 0 and
unshielded role 1 reinforcements run in when an encounter engages (`route_layout.gd:52-56`,
`docs/bestiary/guard.md:45`).

**Hazards.** Wall cameras at x 31.1, 42.8, 54.7 and 66.5 (they follow Rend, light red and call
robots; crouch to stay unseen). Welding robots in both assembly bays: arc light, sparks and a
flickering blue-white torch — dressing today (`modules/world/welding_arm.gd:2-6`), listed as a
hazard in the glossary, see open question 3. Drone dives and blast radius, sentinels waking on a
run past (wake at >3.6 m/s within 2.6 m), and the pressure-task door below.

**Puzzle / pressure-task slots.** **Pressure task `puzzle_pressure_maths` step 1** — the
quick-maths door directly behind the relay checkpoint (S16, S19): announced by sound and light, a
visible countdown of at least 10 s (12 s in `modules/world/pressure_task.gd`), single-digit
operations, failure kills Rend. Post-M1 slots in this zone: `puzzle_door_code` step 1,
`puzzle_breaker_pulse` step 2 (`docs/design/puzzles.md:42,64,111-113`).

**Entry / exit.** Entry at x 29.5, ungated. Exit east through the arena gate at x 69.65
(`BOSS_ENTRY_X` − 0.35) into Quarantaene; walking back west of x 70 resets the overseer to full
health and phase 1 (`modules/combat/lab_overseer.gd:28-30`).

**Checkpoint rule.** **Relay checkpoint at x 58** (S19): it only secures once `freight_raider` and
`freight_duelist` are cleared, then saves, heals fully and becomes the respawn point
(`game/lab_route.gd:290-299`). The pressure-task door sits directly behind it, so a death there
costs about 20 s (S16, S19).

## 5 Quarantaene — x 70 … 83 (today `05 / AIRLOCK`)

**Purpose.** The decontamination lock and the way out: the overseer intercepts Rend in front of the
security door, and the slice is won when the boss is destroyed and the airlock reached (S21;
`docs/milestone-1.md` Goal; story beat 8–9).

**Mood — light.** Sterile lock hall (doors and wall shells of `_lock_hall`,
`factory_corridor.gd:47,138`), cool wash, one lamp at x 78; the only warm colour is the boss label
turning orange on a braced swing ("STANDHAFT", `modules/combat/lab_overseer.gd:93-96`).

**Mood — sound.** Near silence at the gate, then the overseer-entry event when it closes (Music −6),
the two-phase boss score, and the PA at x 69.0: "The exit airlock is sealed. Overseer, intercept the
subject." (`docs/bestiary/overseer.md:42`). The boss's strikes are told by chevron and swing sound;
a windup light and sound are still open (`overseer.md:50`).

**Mood — props.** Arena gate x 69.65, overseer x 73, exit door x 77 (`EXIT_X` − 2), out at x 79,
throwable x 73.6, and past the exit the service-return lift at x 80
(`game/lab_route.gd:123-126`).

**Robots (`docs/bestiary/`).** `overseer` — encounter id `brute`, x 73, 12 HP, heavy chassis, two
phases (phase 2 at ≤ 50 % HP), high cleaver and low sweep, braced swings that cannot be interrupted
(`docs/bestiary/overseer.md`). It stays dead once destroyed (GDD §4: key enemies stay dead).

**Hazards.** The arena: the gate locks at entry + 0.85 m while the overseer is alive and only
releases on the player's death, the boss's destruction or inactivity
(`modules/combat/arena_gate.gd:20-27`). Braced strikes and the 0.90 s punish window are the fight's
own hazard.

**Puzzle / pressure-task slots.** Post-M1 only: `puzzle_logic_arm` step 1 and
`puzzle_pattern_panel` step 2 on the airlock panels (`docs/design/puzzles.md:53,86`). No second
pressure task in M1 (S7).

**Entry / exit.** Entry at x 70 through the arena gate, which closes behind Rend on the boss fight
(classic arena gating, `docs/scope-first-route.md` R5). The exit door rises only when every route
encounter is cleared (`game/lab_route.gd:435-437`); passing x 79 ends the slice with the
"sector secured" card. With the run complete, the service return unlocks: a lift at x 80 onto an
elevated catwalk back to x 1.5 (`modules/world/service_return.gd`, unlocked when `brute` is
cleared, `game/lab_route.gd:126`) — the first proof of the explore → upgrade → shortcut loop.

**Checkpoint rule.** None new. A death in the arena respawns at the relay checkpoint (x 58) with
shards kept; retry stays under 10 s (G6 c).

## Flow

Zone order and checkpoints, x in metres along the run axis (matches the backlog line,
`docs/backlog.md:61`, and `docs/milestone-1.md`):

```
intro comic (S17) → spawn x 0
  │
  ▼  x -3 … 11    [1] MONTAGEHALLE   · HUD "01 / ARRIVAL"
  │                   arm 1.8 · entry workbench 8.9 · guard "first" 8.5
  │                   escape alarm until "first" falls · no checkpoint (death → x 0)
  │
  ▼  x 11 … 24    [2] SERVERRAEUME   · HUD "02 / SERVICE"
  │                   camera 19.3 · cache plinth 18 · guard "maintenance_guard" 24.8
  │                   drones 20.0 / 26.0 · shortcut door 16.5 (one way back to the start)
  │                   no checkpoint
  │
  ▼  x 24 … 29.5  [3] LOGISTIK       · HUD "03 / SUPPLY"
  │                   shield 24 · workbench 28.5
  │                   ★ CHECKPOINT 1 · x 26 · save + heal + kiosk (S19)
  │
  ▼  x 29.5 … 70  [4] PRUEFPARCOURS  · HUD "04 / SECURITY"
  │                   shield bearer 32.5 / 56 · guard 40 / 48 / 64 · awakened_blank 37.2
  │                   dog 43.5 · sentinels 45.85 / 63.55 · drones 45.5 / 62
  │                   cameras 31.1 / 42.8 / 54.7 / 66.5 · welder bays 34.05 / 51.75
  │                   weapon bench 51.5
  │                   ★ RELAY CHECKPOINT · x 58 · needs freight_raider + freight_duelist cleared
  │                   ⚠ pressure-task door, directly behind x 58 · failure kills (S16)
  │
  ▼  x 70 … 83    [5] QUARANTAENE    · HUD "05 / AIRLOCK"
                      arena gate 69.65 (closes behind Rend) · overseer 73
                      exit door 77 · out at 79 · service-return lift 80
                      no new checkpoint: death → relay x 58
  │
  ▼ after the win: lift x 80 → high catwalk (y 5) back to x 1.5 → replay 6–7 min
```

Checkpoint ruler (M1 has exactly two, S19):

```
x (m)     0 ─────────── 26 ─────────────────── 58 ────────── 79
        start       CP 1 (Logistik)         CP 2 (Pruefparcours)  exit
Death anywhere → last activated checkpoint, shards kept, retry < 10 s (G6 c, decision 0006).
```

Return lines: the shortcut door at x 16.5 (Serverraeume → start) and the service-return catwalk
(x 80 → x 1.5, only after the overseer is destroyed).

## Open questions for neVs

1. **Names against content.** The names are the backlog's, but the dressing does not match them
   yet: the assembly bays that justify "Montagehalle" stand at x 34.05 and 51.75 (inside
   Pruefparcours), while zone 2 is a maintenance/service wing that only holds compute bays and
   cabinet banks. Keep the backlog order as the schema and re-dress later, or move the names?
2. **Zone line at x 24.** `zone()` splits the power sector at x 24, which puts the
   `maintenance_guard` (24.8) and the second power drone (26.0) in Logistik while they belong to
   the Serverraeume content. Move the boundary to about x 29, or move the spawns?
3. **Welder.** The glossary lists the welder as a hazard, but `modules/world/welding_arm.gd` is
   dressing only ("Visual only"). Should the welding robots gain a damaging arc, and in which zone?
4. **Freight naming.** The freight rooms (x 44–60, `freight_raider`, `freight_duelist`, freight
   covers) read as logistics, but the backlog order puts Logistik at x 24–29.5. Confirm the order,
   or rename the freight encounters.
5. **Beyond the airlock.** Does Quarantaene stay the last zone, or continue into the later
   Prüfparcours twist area (capture, story "Later")? This decides whether the flow above is a
   linear chain or a loop back into the map.
