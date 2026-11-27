# Kit features to bring back from the tactics game (plan, 2026-11-27)

The tactics game (`D:/Unity/FiveTurns`, made from this scaffold) changed 22 kit files; none was changed here in the
meantime, so every one can be pushed with `python tools/sync_kit.py D:/Unity/FiveTurns --push <file>` and then made
generic by hand. **Done already (2026-11-27):** the build and sound fixes (`MusicBundles`, `web_music.py`,
`PhoneBuilds`' always-included shaders and page title, `WebSize`'s hashed file names, `Sfx`'s free voice and its web
music restart, `tools/web_check.py`) and the lessons (`lessons.md`, "From the tactics game").

**Not verified here:** those fixes were proven in the game, not compiled in this project. Step 0 below does that.

## Order

| # | What | Files (changed lines) | Make it generic | Check |
|---|------|-----------------------|-----------------|-------|
| 0 | Compile the scaffold with the pushed fixes and run its tests and `tools/smoke.py` | — | — | tests green, smoke makes a game that compiles |
| 1 | **A scratch save for bots and captures**: `Progress.UseScratch()` (a new player's view without touching the owner's save) | `Progress.cs` (17), `ProgressTests.cs` (24) | nothing game-specific | the pushed test |
| 2 | **New players open on the start screen**, as an option (`Shell.NewPlayerStartsInPlay`, default as today) | `Shell.cs`, `ShellTests.cs` (23) | default stays true here; the test sets the flag itself | the pushed test |
| 3 | **Start screen hooks**: `TitleLine` (the chapter and its stars), `PlayLabel` ("PLAY LEVEL 12"), `TitleCredit` (off when there is a credits card), `TitleExtra` (a third small button), dark plates under the lines, the full-screen title scene | `Shell.cs` | the sample game sets none of them; captures at 9:16 and wide | `Captures`, `TextAudit` |
| 4 | **Credits as a card** with links, and a CREDITS button | `Shell.cs`, `Credits.cs` (5) | the sample's credit lines | capture |
| 5 | **How to Play in pages** (four rows a page, arrows, swipe) | `Shell.cs` | `HowToRows` from the sample: two pages | capture, keys and pad focus (`InputCheck`) |
| 6 | **Settings inside a level**: MAIN MENU in the list; Back from the level select returns where it was opened from | `Shell.cs`, `AppFlow` unchanged | — | `ShellTests`, by hand: pause, LEVELS, Back |
| 7 | **Level select as a map**: tile spots, a picture and a mark per tile, a page line and scene, staggered pages | `Shell.cs`, `LevelCatalog.cs` (19: `LevelPages.Staggered`) | hooks stay null in the sample (the grid as today) | `ShellTests` (Staggered), capture |
| 8 | **Result card**: star icons from the skin, words grouped per star | `Shell.cs`, `UISkin.cs` (9: star, starEmpty, divider, ribbon, a display font) | the skin's new fields are optional | capture with and without a skin |
| 9 | **Small kit changes**: `ShellUI` (display font on buttons, 13), `DevMenu` (the tab top left, 11), `FunTestKit` (`FitSize`, 6), `GameFeel` (7), `GameInput` (5) | as listed | read each diff: two may be the game's own | tests |
| 10 | **Sound picks**: the tail option and the music picks are generic; the pick table itself is the game's | `SoundPicks.cs` (50) | push, then put the sample's picks back | `Audio > Import Sound Picks` on the sample |
| 11 | **Scene builder** (6) | `SceneBuilder.cs` | read the diff | `Build Main Scene` |

`Shell.cs` carries 380 changed lines across steps 2 to 8. Push it once, then walk its diff here hook by hook in that
order, building the sample's screens after each; the hooks default to off, so the sample game should look as it does.

## Leave in the game

`GameInfo.cs` (its title and site), `index.html`'s 21:9 frame (the game lays out wide; the scaffold's page stays 9:16),
`Sfx.Id`'s tactics sounds (Select, Bow, Cannon, Down ...), everything under `Scripts/` outside `Kit/`.

## Worth building new here, from the lessons

- `LevelCheck`: a per-level waiver (`slack`) and a forgiveness column (random wins out of 300) in the report.
- A sound audition page: every pick with a play button, so the owner chooses by ear.
- An action button in the sample game's HUD pattern: a tap moves, a named button arms the action.
