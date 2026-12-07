# NFSU2 PSP beta — release notes

## 0.4.2.1 — I Need Speed (Open Beta, December 2026)

EA Trax: *I Need Speed*, Capone.

**0.4.2.1 is a hotfix and replaces 0.4.2:** on the PSP-1000, and on any PSP running without the
extra memory, Free Roam no longer freezes after the airport (#315), career races load again (#315)
and the road and buildings no longer vanish in the middle of a sprint (#313). From 0.4.2, only the
game executable changes.

A new game executable, faster native generator, and updated track/barrier data: update your
earlier output folder with this generator (same ISO) or generate into a new folder, and install
the complete `PSP/GAME/NFSU2VIEW` folder (or regenerated `NFSU2-PSP.iso`). Saves move to version 17
the first time 0.4.2 writes them, and 0.4.1 cannot read them after that: back up `PSP/SAVEDATA` first.

- **Faster, lighter generator (#275):** reads game files directly from your PS2 or Xbox ISO
  without extracting ~2.7 GB of temporary archives, schedules conversion stages dynamically across
  idle CPU cores, cuts racing-line worker memory by over 10x, and accelerates conversion with a
  native Rust library (full 81-step ISO build with all 28 movies now finishes in ~8–9 minutes on
  Apple Silicon).
- **Drag racing overhaul (#234, #286, #304):** fixed the Runway 15 invisible wall (#286),
  Stability Control breaking Drag lane changes (#304), infinite `Handling error 13` pause loops on
  Bayview Bridge and Tunnel Construction, curve rail tracking, light side-scrapes falsely
  triggering **Totaled!**, and Drag AI rival physics/avoidance (bringing Tunnel Construction to
  stable 30 fps on PSP-3000 extended memory).
- **PSP ISO streaming & high memory (#298):** `.iso` launches now match folder streaming speed
  (512 KB reads and read-ahead), show a one-time Main Menu notice explaining how to enable extended
  memory when started in compact mode, and tag `ISO`/`MS0`/`EF0` in the debug overlay.
- **Visuals, UI & audio (#205, #267, #282, #288, #289, #290, #305):** fixed real-hardware
  triangular window-reflection glitches, restored tail-light trails (**Options > Video > Light
  Trails**, *Nitro Only* by default, #267), framed shop notices above UI and EA Trax (#305),
  darkened/blurred Rachel background on native Load/Save dialogs, race-intro slope grounding and
  smooth camera, manual-transmission redline audio (#290), and the *I Need Speed* chorus XMB
  theme audio (#205).
- **Stability & Career (#252, #254, #257, #260, #268, #280, #283, #287, #293–#295):** fixed
  PSP-1000 post-race Free Roam freezes (#252), sleep-resume race freeze (#254), Beacon Hill East
  invisible wall in compact mode (#283), Megalow Parts Stage 2 cap
  and Return To Stock (#280), Career Garage Visual Rating/profile/World Map/exit prompts, and
  Outrun rival pursuits. A Free Roam freeze near the waterfront shop is less likely (#268).

The complete list is in [CHANGELOG.md](CHANGELOG.md).

## 0.4.1 — I Am Weightless (Open Beta, November 2026)

EA Trax: *I Am Weightless*, Septembre.

A new game executable and new game data: update your 0.4.0 output folder with this generator
(same ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW` folder.
Saves stay at version 16.

- **PSP ISO:** the generator can also write the game as `NFSU2-PSP.iso` for `ms0:/ISO`, checked
  after writing, with no extra tools (README, "Install as an ISO").
- **Performance:** Bayview is lighter on the PSP's graphics chip and about 90 MB smaller on the
  Memory Stick (PS2 disc), and Free Roam holds 30 fps far more steadily on both memory profiles.
- **Handling:** your car uses the original game's physics data, with separate tuning for Drift,
  Drag and Street X (#222, #223).
- **Career and menus:** Reset Car in the Free Roam pause menu (#233), hidden races you can find
  on the street, so the last URL tournament and the Final Race can be reached (#204), the World
  Map's crosses, stars and GPS (#232, #238, #226), shop rewards and SMS (#220), Options and menu
  sounds (#214, #216, #217, #229), and Rachel's welcome at the airport (#208).
- **Racing:** the finish banner (#243), Street X's start (#244), drift opponents and results
  (#193, #227), and night fog and wet-road reflections (#218, #219).
- **Generator:** steadier racing lines on computers with little free memory, and more detail in
  its report when something goes wrong (#224, #225, #231).

The complete list is in [CHANGELOG.md](CHANGELOG.md).

## 0.4.0 — The Celebration Song (Open Beta, November 2026)

EA Trax: *The Celebration Song*, Unwritten Law.

**The first open beta.** Anyone can download the generator, make the game from their own disc and
report what they find; no invitation is needed. Up to 0.3.1 this was a closed beta.

A new game executable and new game data: update your earlier output folder with this generator
(same ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW` folder.
Saves move to version 16 the first time 0.4.0 writes them.

- **New:** a Debug page in Options, with the Debug Overlay switch (the FPS and build lines can now be
  turned off) and Open Bayview (#203); Brightness in Options > Video; two extra chase cameras; the
  Dyno and its Test Runs on the Speedway (#144); the GPS chimes (#106); the game's own XMB icon video,
  background and theme, by BananaSplitGamer (#205).
- **Career:** Jump to Garage and Resume Career as in the original, the race markers and the way back
  to Bayview (#195, #198, #199, #184), the prologue, the stage order, the sponsor and the Final Race
  (#180, #202, #204), and the shops' welcome (#188).
- **Racing and menus:** the post-race menus (#154, #191), drift wins, points and slip angle (#191),
  the World Map and outrun arrows (#201, #186), the Body Shop and Customize Car (#29, #173), the
  menu and street sounds (#158, #174, #176, #178, #181), and division by zero no longer stopping
  the PSP (#148).
- **Looks:** the HUD's bank strip (#182), the distant palm trees (#167), the scrolling textures (#192)
  and the Twister hood (#183).

The complete list is in [CHANGELOG.md](CHANGELOG.md).

## 0.2.6 — Rush Hour at the Rail Yard (4 November 2026)

EA Trax: *Rush Hour*, Christopher Lawrence ([official channel](https://www.youtube.com/djcltv)).

A new game executable and new game data: update your 0.2.0 to 0.2.5 output folder with this generator
(same ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW` folder.

- **Fixed, racing:** the rail yard's drags (#110), the car after a drag's finish (#94), racers that kept
  driving after the finish and the way back to Explore (#92), the sprint grid and its spectators (#91),
  the finish of a sprint after a shortcut (#85), the drift HUD and its Hurry countdown (#90), wall
  scrapes (#83), brakes, reverse and handbrake (#87), Rachel's 350Z and the performance parts (#45, #88).
- **Fixed, career and city:** special events as the original's challenges (#124, #125, #126), the
  stage 0 map (#111), the carbon parts' unlocks (#112), the World Map's stars and photo shoots (#97),
  entering races and shops at speed (#121), the street's sounds and menu sounds (#120, #109), the GPS
  on stacked roads (#106), the pedals after saving (#100), the garage exit (#95), the garage's parts
  browsing speed (#114), the Body Shop's part order (#77), the speedometer's units (#104) and metric units everywhere with KM/H (#79).
- **Fixed, looks:** the driver's silhouette (#93), tail light lenses, the trunk and the garage pose
  (#108), paint kept while trying parts (#82), the startup movies' picture (#89), glass doors' sound
  (#98), and menu labels in other languages (#99).

The complete list is in [CHANGELOG.md](CHANGELOG.md).

## 0.2.5 — Crashing Foreign Cars, Fluently (31 October 2026)

EA Trax: *Crashing Foreign Cars*, Helmet ([Spotify](https://open.spotify.com/artist/0qB0cTENhSUc0feov5qbg0)).

A new game executable and new game data: update your 0.2.0 to 0.2.4 output folder with this generator
(same ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW` folder.

- **Fixed:** the generator's final check with the PS2 disc on Windows (#86), the free-roam outrun
  rivals driving through traffic and walls (#72, #74), the start and
  finish lines of every race (#64), Rachel repeating each shop's tutorial (#68), the paintable parts in
  the Graphics Shop (#66), the invisible wall beside freeways over streets (#75), button hints, SMS and
  race offers in your PSP's language (#76, #78, #80).

The complete list is in [CHANGELOG.md](CHANGELOG.md).

## 0.2.4 — Give It All to Bayview (31 October 2026)

EA Trax: *Give it All*, Rise Against ([official channel](https://www.youtube.com/user/RiseAgainst)).

A new game executable and new game data: update your 0.2.0 to 0.2.3 output folder with this generator
(same ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW` folder.

- **Added:** a panel that shows what the game is waiting for when it stops responding (#44).
- **Fixed:** the generator's final check with the Xbox disc, the garage selling cars and parts (#67),
  your own cars in Quick Race (#61), the sponsor screen (#63), the pink dawn over the whole city,
  the prologue's calls and the hidden-race tips (#57), the World Map's colours (#53) and the "i"
  markers' cash (#62).

The complete list is in [CHANGELOG.md](CHANGELOG.md).

## 0.2.3 — Rocket Ride (31 October 2026)

A new game executable and new game data: update your 0.2.0, 0.2.1 or 0.2.2 output folder with this
generator (same ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW` folder.

- **Added:** the Visual Rating meter in the shops (#58).
- **Changed:** the underglow's light on the road is each car's own pattern from the original game (#47).
- **Fixed:** the white glint on matte trim (#21), invisible stubs along walls and highway barriers (#32),
  the skid sound over the first Garage movie (#41), what lifts with the trunk lid (#42), drag lane
  changes (#43), Rachel's 350Z parts and the turn in fast corners (#45, in part; #55), the free-roam
  rivals on slopes (#46), the neon's light under the asphalt (#47), the music after suspending the PSP
  (#48), nitrous flames from the car's own exhaust tips (#49), the side mirrors (#50, #56), rim sizes per
  car (#56), Rachel's calls after the prologue (#57), brake upgrades on the car (#59) and the City Core
  Graphics Shop floor (#60).

The complete list is in [CHANGELOG.md](CHANGELOG.md).

## 0.2.2 — Riders on the Storm (30 October 2026)

A new game executable and new game data: update your 0.2.0 or 0.2.1 output folder with this generator
(same ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW` folder.

- **Fixed:** drafting and other running bonuses shown while they happen (#24), the camera held on the
  career's opening and grid scenes (#25), leaving the first Car Lot in Rachel's 350Z (#26), traffic
  dropping off the overpass ramp (#27), the high-pitched buzz against a wall (#28), the menus' held
  directions, icons, turntable and lights (#29, in part), decals off the paint (#30), wheel positions
  (#31), rain inside tunnels (#33), shop markers on the street (#34), package discounts (#35), each
  shop's own room (#36), the chase camera inside tall walls (#37), floating street markers (#38), the
  SUVs' tail lights (#39) and the Custom Gauges tachometer (#40).
- **Added:** the analog stick turns your car in the menus (#29).

The complete list is in [CHANGELOG.md](CHANGELOG.md).

## 0.2.0 — PSP-1000 support and the first tester fixes (30 October 2026)

A new game executable and new game data: update your 0.1.x output folder with this generator (same
ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW` folder.

- **PSP-1000 support, in testing.** One download for every model: at boot the game measures the memory
  it gets and picks the extended profile (32 MB or more) or the compact one (PSP-1000, or extended memory
  off). Tested on a PSP-3000 limited to the PSP-1000's memory and in PPSSPP; not yet on a physical PSP-1000.
- **Fixed:** Stability Control On (#12), car lights on the asphalt in PPSSPP (#13), manual transmission in
  free roam and career (#14), the Hotel Plaza ramp (#15), sponsor events after loading a save (#16), the
  minimap after Street X (#17), traffic in career Street X (#18), career race trigger zones (#19), exhaust
  tips (#20), the 350Z's reverse lights (#21), stock spoilers (#22), title-screen menu sounds (#23), and a
  race-line calculation that could run forever on some processors with the Xbox disc.
- **Changed:** a loading screen that stops progressing for 40 seconds shows a technical panel to
  photograph for your report; the game version is on the title screen and above the debug lines.

The complete list is in [CHANGELOG.md](CHANGELOG.md).

## Closed Beta 1 — RC21 (0.1.x)

## Generator update — 29 October 2026

The game is unchanged: the same RC21 executable and the same verified output. Only the
generator on your computer changed.

- **Faster complete generation.** Several conversion steps now run at once, in the order their
  files require, and the audio, race-line, race and screen-map conversions are faster. A
  complete PS2 conversion took 1 h 41 min instead of 3 h 08 min on a Steam Deck running Windows,
  and 17 min instead of 55 min on an Apple M5 Pro Mac (Xbox: 20 min instead of 60 min).
  The output is identical to RC21 on the same computer and passes the same reference verification.
- **Update instead of regenerating.** Choose the same ISO and your previous output folder:
  only the steps whose converter, options or inputs changed are converted again. A release
  that only replaces the game executable updates in seconds. Updating an RC21 folder to this
  generator takes about as long as a complete generation, because this release changed the
  slowest converters; the result was verified identical to a complete generation on Mac and Windows.
- **Native Linux package.** `NFSU2-Generator-linux-x64.zip` runs on Linux x86-64 with glibc 2.35
  or later: SteamOS on a Steam Deck or Steam Machine, Ubuntu 22.04+, Debian 12+, Fedora 36+, Arch
  and similar. Like the other packages it includes Python and every converter. On SteamOS, use
  Desktop Mode and open `Generate-game.sh`; see [the instructions](README.md). Use it instead of
  the Windows package under Proton. On a Steam Deck with SteamOS 3.9 a complete PS2 generation
  from the browser page took 1 h 32 min and matched the RC21 reference (97 identical and 62
  equivalent files), and an update of the same folder with no changes took 20 seconds.
- **Not yet tested:** the Intel Mac package, an Xbox conversion on Windows or Linux, Linux
  distributions other than SteamOS, the Plasma Wayland session (Desktop Mode from the Steam
  button uses X11, which was tested), the Steam Machine itself, and updating an RC21 folder from
  the browser page (verified with the command the page runs).


**27 October 2026 · build `cdf93ef2c7` · extended-memory beta**

Thank you for joining the first test group. Jussimir tested RC21 and accepted it as good
enough to begin this closed beta. Please read [the instructions](README.md) before generating
and installing the game, and check [known issues](KNOWN_ISSUES.md) before reporting a problem.

## Included in this kit

- The exact tested RC21 prebuilt PSP executable; it has not been recompiled for this release.
- The matching source-data converters, manifests and local browser generator for US Xbox
  and US PS2 SLUS_210.65 input.
- Source-derived suspension and handbrake data, updated Quick Race/URL traffic behavior,
  corrected reverb-module parsing and menu focus work accumulated since the earlier kit.
- Previous sponsor-screen and audio-bank ownership corrections, native NOS/PURGE data and
  original-derived human Drift support, with their existing limitations retained.
- English setup, generation, installation and reporting instructions, plus the illustrated bug guide.

No ISO, original game-data package or save is distributed. Generate the data locally from your own disc.

## Important for this beta

Use the full kit and a new output folder. **Both `EBOOT.PBP` and `pack.n2pk` change** from
earlier candidates. An executable-only update is insufficient. Back up saves and keep source
versions separate. Leave **Stability Control Off**. Keep debug overlays visible for reports.

RC21 uses extended memory. PSP-1000 compatibility, all-device support, full-career completion
and global stable 30 fps remain pending. This release is a pre-release for the selected group,
not a final quality approval.

## Verification and evidence

The retained RC21 evidence includes five host tests / 3,043 assertions and six bounded headless
scenarios: drive controls with old/new physics, Xbox/PS2 source data, an Outer Ring excerpt,
normal-control Drift4312 and URL4701 restart/menu paths. There are 28 structurally available
movies per source. These are not six complete races or a full save/performance qualification.
Jussimir's later manual beta acceptance is recorded separately from those automated checks.

Package SHA-256 values are provided in `SHA256SUMS.txt` on the release. The executable hash is
`42d252dfb8a5f5f8d195027ad816ac0fa661fe3194e1de20f72a3ed29f436a95`.
Xbox data ID: `bfaa`; PS2 data ID: `804e`.

Please report one problem per issue using **Closed Beta 1 — RC21** as the version.
