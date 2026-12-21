# Changelog

All notable changes to the NFSU2 PSP beta are listed here, newest first. It was a closed beta
up to 0.3.1; 0.4.0 is the first open beta.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the
version numbers follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html):

- **0.y.z** are beta versions; **1.0.0** will be the first stable release.
- The **middle number** goes up with a larger change to the game (0.2.0: the first beta
  with PSP-1000 support).
- The **last number** goes up with fixes, and with generator updates that leave the game unchanged.
  A fourth number marks an urgent fix that replaces a version (0.4.2.1 replaces 0.4.2).

Each version is a release on this repository, tagged `vX.Y.Z`, and its section below is the
text of that release. The game shows its version on the title screen and above the debug
lines; please include it when you report a problem. Test builds carry a suffix, such as
`0.2.0-rc.1`.

## [Unreleased]

## [0.5.0] - 2026-12-19 — In My Head

EA Trax: *In My Head*, Queens of the Stone Age.

Bayview just got meaner, brighter, and louder: **46 open beta issues** addressed in one major
release — **competitive console-matched AI** across all 7 race modes (including Career difficulty,
Catch-Up, and upgraded Free Roam Outrun rivals), **2-Player Ad Hoc Sprint** multiplayer, **full
7-category Dyno tuning**, **Change Parts** in the Garage, **2,226 dynamic Bayview street lights**,
**console reflections and Pearlescent paint**, **studio adaptive audio mixing with all 41 engine
sweetener banks**, **movie subtitles**, **instant showroom rim hot-swap**, and a major round of
memory and stability fixes across both **PSP-1000** and extended-memory PSPs (PSP-2000/3000/Go/Street).

A new game executable and updated converted data: update your earlier output folder with the
**0.5.0** generator (same ISO) or generate into a new folder, and install the complete
`PSP/GAME/OpenUG2-PSP` folder (or the new `OpenUG2-PSPv050.iso`). Starting with **0.5.0**,
the generator standardizes its output names to `PSP/GAME/OpenUG2-PSP` and versioned
`OpenUG2-PSPv050.iso` (updating an older `0.4.x` output folder automatically migrates from
`PSP/GAME/NFSU2VIEW` while keeping all `PSP/SAVEDATA` saves unchanged — remove any old
`PSP/GAME/NFSU2VIEW` folder or `NFSU2-PSP.iso` from your Memory Stick to avoid duplicates).
Version 17 saves from **0.4.2 / 0.4.3** carry over cleanly (saves upgrade to version 19 only
when needed to remember extra owned wheels in **Change Parts**; earlier builds cannot open a
v19 save, so back up `PSP/SAVEDATA` first).

### Added

- Free Roam can now save a small diagnostic report if the road or your car fails to load. Look for `bug-auto-N.n2bug` when reporting the problem ([#326]).

- **Ad Hoc Sprint** ([#343]) is in development for two nearby PSPs. Choose **2 Player Ad Hoc** from the main menu, select Sprint and pick the same track on both systems. One player creates the room and the other joins. Each driver gets a full screen. Both drivers use a stock Peugeot 206. You can still join if the host’s confirmation takes a few seconds to arrive. After the race, Event Results shows both finish times and highlights your row. Your Career progress and solo records stay separate.

- **Instant rim browsing, VRAM LRU cache, projected LOD & compressed city pipeline ([#149], [#272])**: Browsing rims in the showroom now hot-swaps only the four wheel meshes instead of rebuilding the entire car, with memoized rim brand/style catalogs and vertex-once quantization cutting menu build stalls dramatically. Added projected screen-size LOD selection, conditional GE hardware clip-planes, an EDRAM LRU cache for hot CLUTs/textures (active in 2-buffer mode via DMA), volatile-memory drop hooks, optional `sceIoReadAsync` overlapped world reads, 2D Morton-ordered cell layout, runtime near-plane clipping for unsplit (`--split 0`) city geometry, and `"N2CZ"` LZ4/RLE collision compression (cutting collision grid size by ~93% while staying backward-compatible with existing `.n2cy` archives).
- **Studio adaptive audio mixing, cabin acoustics & Alert Volume ([#169])**: Wired console `MAPOUTPUT` camera mixing (`view_slew` curves for Chase, Hood, and Bumper views), interior cabin filtering with dedicated roof-rain crossfading (`rain_in`), camera-distance low-pass attenuation (`0x46F460`), real-time engine ducking on drive-bys, tunnels, landings, heavy impacts, and Rachel's speech, plus a dedicated **Alert Volume** slider in **Options > Audio** controlling Free Roam/HUD chime levels.
- **Full engine sweetener banks (`SWTN`), impact stingers, storm weather audio & 6-voice traffic up to 70 m ([#142])**: Extracted all 41 per-car `swtn-*.n2sf` banks (high-RPM shift disengage/engage sweeteners, `EngOffSweet` overrun layers, and per-car exhaust pops) and all 20 `SoundFX_Select` stingers (`GB_NOS` overfilled nitrous punch, 6 `CollisionStream` heavy crash variants, 4 mono `BLOWNENGINE` Drag blowouts, and 9 `THUNDERSTRM` storm thunderclaps), added the idle `FX_WIND_Weather` ambient wind bed, unlocked all 5 simultaneous rival AEMS sources on extended-memory PSPs, and expanded street traffic audio to 6 simultaneous voices up to 70 m with directional 3D attenuation.
- **Dynamic Bayview street, torch & car-to-car lighting**: Extracted 2,226 real street and tunnel dynamic lights from Bayview (`0x80135000` → `lights*.n2lt`) alongside real-time start-line flag-girl torches and nearby car headlights/taillights, illuminating the player's body paint, chrome/rims, opponents, and traffic as cars drive through the city.
- **Console body reflections, angle-shifting Pearlescent paint, stretched wet-road flares & customized Outrun rivals ([#271], [#182], [#71])**: Envmap reflections now tint using each paint material's `PM_ENV` range, Pearlescent paints preserve angle-dependent color shift across street and dawn lighting, wet roads cast vertically stretched light-flare reflections with gradual rain drying hysteresis, extended-memory PSPs hold high gameplay car LOD longer, and Free Roam Outrun rivals now roam Bayview in customized paint, body kits, spoilers, rims, tint, and neon.
- **Prop shatter/respawn, colored tire smoke & industrial chimneys**: Shattered glass props burst into `FX_GLASS` shards and knocked props respawn cleanly out of view after 2 s; specialty road surfaces emit blue/yellow/red tire smoke; and Bayview's industrial smokestacks billow continuous AcidFX smoke.
- **Hardware Media Engine `sceMpeg` movie support (`N2MV` v4 / PSMF ringbuffer) ([#175])**: Added official user-mode `sceMpeg` PSMF ringbuffer playback in `movie.c` and `--psmf` output in `tools/convert_movies.py` for native 29.97 fps Media Engine video decoding without kernel hacks, while remaining fully compatible with v1–v3 `.n2mv` movies.
- **Change Parts** in the Garage lists the parts you own for the current car. You can reinstall them for free, including rims, spinners, and Carbon Fiber body parts. Saves use v19 only when needed to remember the extra wheels. Earlier builds cannot open a v19 save ([#196], [#279], [#338]).
- **Carbon Fiber Hoods, Split Hoods, Spoilers & Roof Scoops ([#349])**: Full Carbon Fiber variants are now available for purchase in **Body Shop > Hoods**, **Car Specialties > Split Hoods**, **Body Shop > Spoilers**, and **Body Shop > Roof Scoops** (alongside the existing Carbon Side Mirrors and Carbon Trunk / Body Kit), matching the console catalog's styles, Stage 3–5 and unique showcase unlocks, pricing (Hoods $1,600 / $2,000 / $2,300; Spoilers $1,000 / $1,250 / $1,500; Roof Scoops $750 / $900 / $1,300), Visual Rating points, My Cars support, and independent **Change Parts** ownership alongside painted parts. All carbon fiber surfaces now render with a procedural **2×2 twill weave**, 3-level trilinear mipmaps (6.25 KiB total, preventing rotation/distance moiré), and curved clearcoat specular highlights at zero FPS cost.
- **Full 7-category Dyno fine-tuning with per-mode setups & live `NOSGraph` ([#284])**: Expanded the Dyno beyond 5 basic sliders to all 7 console categories (**Suspension**, **Drivetrain**, **Aerodynamics**, **Tires & Brakes**, **ECU**, **Turbo**, and **Nitrous**), saved independently per race mode (Circuit, Sprint, Drag, Drift, Street X/URL) with 9-point zero-sum ECU/Turbo bars and a live Nitrous Duration vs. Power curve.
- **Title-screen Cheat Codes & 32 context-aware Loading Tips ([#270])**: Classic Underground 2 button codes now unlock session bonuses and cash right from the title screen, and loading screens rotate through all 32 original context-filtered tips.
- **Garage Galleries, Signed Sponsors, Vinyl Layer Reordering & functional Save policy ([#29], [#173], [#176], [#147], [#279])**: Added **View Signed Sponsors** and **Magazine & DVD Covers Gallery** in the Garage, `Square` vinyl layer reordering, widebody/carbon/hood part-conflict notices, automatic 10-second shop door closure, full HUD visibility cycling (`L + Select`), `Score`/`Leaderboard`/5-mode `Split Time`/`Off` minimap options, console countdown scaling in Quick Race, and working **Save** policy (**Autosave / Prompt / Off**).
- **Movie Subtitles & menu localization updates ([#99])**: Extracted timed subtitles from the disc's `SUBTITLES` files into `subtitles.n2sb` (21 movies, 160 cues) rendered automatically over cutscenes in your selected language, alongside localized **Speedometer Units** and neon prerequisite labels.
- **Full 5-rival URL tournaments**: Bayview Underground Racing League events now field all 5 rivals (6 cars on track, with 6 simultaneous engine audio sources), matching the console grid and standings.
- **Original console physics for rivals, traffic, and custom Dyno/Junkman builds**: Race rivals and knocked-off-rail traffic now run on the original `MeloMvr` physics mover instead of legacy arcade handling, and custom Dyno sliders, unique Junkman upgrades, visual body-kit aerodynamics, and URL short-track tuning all stay inside the original physics core.
- **Reactive race AI & smarter Bayview traffic ([#240])**: Rivals now apply difficulty throttle caps outside Drag, actively block faster followers, react sideways when bumped (`IJustGotHit`), reverse out of snags (`GetUnstuck`), only hard-reset when at least 50 m out of sight, and pull smoothly into the right lane after crossing the finish line. Street traffic expands to a 16-car, 250–500 m bubble with active lane-switching around obstacles and recovery after light bumps.

### Fixed

- Orange SUV races in Career now field only SUV opponents (Escalade, Hummer H2, and Navigator) instead of mixing in regular street cars ([#328]).
- At the Car Lot, you can now own multiple copies of the same car in separate garage slots, stock previews no longer pull your customized paint or parts, and switching cars in the Garage picks the exact slot you selected ([#327]).
- Pulling a clean 360° spin now reliably awards the **360** style moment and its nitrous refill ([#334]).
- Quick Race Drift with Rachel's 350Z now runs on the console Drift physics model instead of falling back to legacy arcade handling, so tapping the handbrake breaks the rear loose cleanly ([#332]).
- Race Engage messages now leave clean spacing between the **Purse** reward line and the message body ([#333]).
- On PSP-1000 and compact-memory ISO boots, the startup notice on the Main Menu now fades in with its full dialog box and text instead of leaving a floating **OK** button, and can also be dismissed with **START** ([#337]).
- Rolling onto your side or roof now keeps the car sliding on top of the road until the automatic reset kicks in instead of sinking through the ground and bouncing back out ([#339]).
- Audio peaks and sustained loud sounds are now limited. Interrupted streams fade back in, and the game mutes severe overloads or prolonged stalls ([#345]).

- Longer trips back to Free Roam, the Garage or the main menu now show the loading screen. When you resume Free Roam from the Garage, the loading animation keeps moving until the city appears. Quick transitions still go straight through ([#279]).
- If Free Roam pauses because the road failed to load, you can resume driving once the road data is available again. If your car fails to load on the way to the garage, you can retry or press Triangle to return to the main menu ([#326]).
- Driving through Coal Harbor in Free Roam is smoother, with the same road reflections and draw distance ([#326]).
- Wet roads no longer flash black beside your car as you round a bend or drive across an overpass.
- On PSP-1000, street rivals can reappear after you leave a shop or the garage instead of staying invisible while still showing on the radar ([#313], thanks to [iCleyvin](https://github.com/iCleyvin) for [PR #341](https://github.com/jussimir-labs/OpenUG2-PSP/pull/341)).
- On PSP-1000, the Body Shop can show more detailed previews of bumpers, body kits and rims when memory is fragmented. It retries loading the parts list after a failure and can still show the street model with your parts fitted if the detailed preview won't fit ([#319], adapted from [iCleyvin’s PR #340](https://github.com/jussimir-labs/OpenUG2-PSP/pull/340)).
- On PSPs with extra memory, the Body Shop can now free space from the cached car and an inactive replay if a part preview fails after several races ([#319]).
- On PSP-1000, recording traffic for the replay now keeps nearby road sections loaded when it needs more memory ([#319]).
- The game now prioritizes missing sections of road ahead during Sprints and keeps room for the track while saving results and loading the next race ([#319]).
- Reduced the pause when the crowd appears after a race. The post-race scene can now start as soon as it’s ready ([#319]).
- Smoother 30 FPS pacing on PSP-1000 and compact-memory sessions across Sprint, Circuit, Street X, and Drift through faster near-camera road clipping, HUD text caching, and audio mixing without reducing draw distance or rivals ([#319]).
- Extended-memory PSPs now fall back to the compact replay ring on a fragmented heap (such as Drag or Caleb Reece's final Career race), retry rival car loads after reclaiming memory, and always close the loading screen cleanly on a failed race start instead of stalling on `"LOADING IS TAKING TOO LONG"` ([#320], [#321], [#323], [#331]).
- Prevented HUD/pause memory recovery from unloading incoming rival models during race grid setup (which left opponents invisible on first entry), and ensured Free Roam Outrun rivals reload cleanly after cutscenes or memory reclamation ([#313], [#336]).
- Cutscenes now reclaim idle memory and retry with audio when MP3 audio buffers fail to allocate on a tight heap (such as late-Stage 5 Caleb cutscenes) instead of playing muted ([#331]).
- **Change Parts** in the Career Garage is available for reinstalling owned parts and wheels ([#338]).
- On PSP-1000, race scenery now uses temporary memory when available, leaving more room to unpack roads and barriers and reducing mid-race loading pauses ([#252]).
- On PSP-1000, Career Sprints in Bayview now load the road and barriers at the starting grid before nearby scenery, just like Quick Race ([#252]).
- When you switch races, the game now drops pending requests for the previous course’s barriers while keeping requests for city streets that are still in use ([#252]).
- On PSP-1000, the game now tries to keep the road in view at the finish line while loading the results screens. It frees up scenery only if those screens run out of memory ([#313]).
- **Competitive console-matched AI across Circuit, Sprint, URL, Street X, Drag, Drift, and Free Roam Outrun ([#240])**: Career races now honor **Options > Gameplay > Career Difficulty** (Easy / Medium / Hard) instead of staying locked to Medium, enable console Catch-Up by default in Career (fixing the top-speed clamp, Street X negative-gap lookup, and straightaway pace-ratio slowdown that held rivals back), stop rivals from over-braking on gentle bends or dropping 10% pace off-screen, and upgrade Free Roam Outrun rivals to match your car's fitted performance parts and difficulty instead of running stock.
- When a rear hit pushes your car into a barrier, the game now checks the fitted bodywork again before the next frame ([#317]).
- Drivers leave intersections clear when a queue blocks the exit, even around a bend. Cross traffic can pass while they wait ([#240]).
- Traffic now respects the right of way at wide intersections. Drivers on the street below a bridge no longer stop for cars passing overhead ([#240]).
- When two drivers start to merge side by side, they now leave room for each other and resume their lane change once the way is clear ([#240]).
- Traffic approaching the starting grid now follows the actual countdown, including races with faster or slower intros ([#240]).
- Traffic follows ramps without sudden jumps as the road loads. Stopping on an overpass no longer makes cars on the road below brake or disappear ([#240], [#317]).
- Traffic judges the speed of cars around bends more accurately. Drivers can now move around you on multi-lane roads, checking for traffic on both sides and following the new lane as the road widens ([#240]).
- Scraping around a bend sends sparks and wood chips away from the part of the wall you're touching. The effect changes as you slide across different surfaces ([#263]).
- Skid marks follow crests and dips, keep their width on banked roads and stop at gaps in the road surface data. After a jump, each tire has to slide again before it starts smoking.
- Hitting two breakable objects in quick succession can now play both impact sounds, even when the first object shatters ([#142]).
- More cones and signs can fall in a chain reaction. Knocked-over objects no longer reappear too soon when you drive back past them during another collision.
- The Spinners menu shows the highlighted style’s price and restores your installed wheels when you leave the preview ([#196]).
- Restarting a URL race preserves points from earlier rounds without counting the same round twice. Finish times now match the race clock across minute changes ([#243]).
- Restarting a Drag race clears the previous steering input ([#304]). Rivals steer back into a clear lane after a collision and react to the car that hit them ([#240]).
- Rivals that scrape a barrier just before hitting another car now carry the spin from the first impact into the second ([#317]).
- Drag and Outrun rivals no longer regain rear grip while both rear wheels are airborne. Time spent away from you now counts toward an Outrun rival’s recovery after a crash ([#240]).
- Outrun rivals no longer carry an old spin into their next encounter. Wheels that lose contact with the road keep turning without generating grip in midair ([#240], [#317]).
- The Free Roam minimap can draw nearby streets while the map texture is unavailable after a race ([#253]).
- Movie subtitles stay within the picture in 4:3 and use English when a translated line is blank ([#99]).
- Adjusting Alert Volume now changes the chime already playing. Turning it down to zero silences it immediately ([#169]).
- **Control Car in photo shoots** ([#249]) now stays active until you go back to the viewfinder. Driving more than 25 m used to cut control and prevent you from moving the car again. If the road ahead is still loading, the game waits for it just as it does in Free Roam.
- **3D overpass/viaduct collision and contact resolution ([#317])**: Hardened stacked-layer wall checks to prevent highway parapet phasing on elevated overpasses, switched car-to-car overlaps to true 3D height spans with console restitution/friction coefficients, and enabled `WildCollisionGravity` on heavy impacts.
- **Consistent Power Slide points and nitrous refill ([#132])**: Power Slide detection now reads the original physics core's four-wheel contact state and slip angle while cleanly suppressing wall-scrape triggers.
- Jumping cleanly over another car now earns the 1,000-point **Cleared Accident** bonus. The N2O label flashes green when a race bonus refills your nitrous ([#132]).
- **Crash camera** ([#249]) now refreshes your paint as the view switches and returns to the chase view without carrying over acceleration from before the impact.
- **Car paint and reflections** ([#271]) now follow the street view as you leave a shop, pick up changes in sky color, and refresh when the automatic replay camera cuts.
- Career and Quick Race events load again on PSP-2000, PSP-3000, PSP Go and PSP Street. In 0.4.3 the game kept 2 MB less for itself on these models, and races stopped at "LOADING IS TAKING TOO LONG". The save dialog now borrows memory only while it is open, and the road data for a race is read a section at a time ([#323], [#331]).
- If rival engine sounds do not fit in memory, the race still starts with fewer engine sounds instead of failing to load ([#323]).
- High-memory ISO boots with intermediate heap sizes (32–37 MB, such as PSP Go / PRO-C) now use compact race resources instead of hanging at race loading ([#254]).

## [0.4.3] - 2026-12-10 — Black Betty

EA Trax: *Black Betty*, SpiderBait.

Crisper menus across Bayview, **Free Run** in Quick Race, cleaner D-Pad and analog steering,
repaired headlights, shadows, brakes and car paint, and a major round of stability fixes across
both **PSP-1000** and extended-memory PSPs from your open beta reports.

A new game executable and updated converted data: update your earlier output folder with the
**0.4.3** generator (same ISO) or generate into a new folder, and install the complete
`PSP/GAME/NFSU2VIEW` folder (or the new `NFSU2-PSP.iso`). Compared to **0.4.2.1**, this release
adds the shared UI font bank (`ui-fonts.n2fm`) and per-screen menu mipmaps (`.n2um`) and updates
converted car/garage packages (`parts-*.n2op`, `garage.n2gr`), Bayview city/ramp barriers
(`city.n2cy`), Shipyard rain shelter (`rain.n2rr`), and Quick Race mode emblems (`qrmode.n2ui`).
Your version 17 saves from **0.4.2 / 0.4.2.1** carry over unchanged; back up `PSP/SAVEDATA` first
as usual.

### Added

- **Free Run mode in Quick Race** ([#206]): Added **Free Run** to the Quick Race mode selector. Choose **Free Run**, configure **Traffic Level** (**Off**, **Minimum**, **Medium**, or **High**), pick any stock or **My Cars** ride and transmission, and explore all of Bayview with street traffic and roaming **Outrun** rivals without altering your Career progress, bank, or saves. Pausing lets you **Return to Free Run**, change options, or **Quit to Main Menu**.

### Fixed

- **Cleaner rival racing and traffic avoidance on Tunnel Construction and sloped drags**: Fixed three Drag AI issues where rivals could attempt lane changes through solid medians or tunnel dividers, scrape curved tunnel walls where lanes step sharply, or spot oncoming traffic too late on steep downhill grades. All rivals now complete **Tunnel Construction** cleanly with zero stuck resets or wrongful wrecks across both PSP-1000 and extended-memory profiles, with no regressions on the other Bayview drag courses.
- **Crisper menu text and UI icons across all screens on extended-memory PSPs** ([#245]): Rebuilt every UI font into a single shared 8-bit white-matte font bank (`ui-fonts.n2fm`) with isolated per-glyph Lanczos3 trilinear mipmaps and added RGB-dilated trilinear mipmaps for menu icons and logos in per-screen `.n2um` files (automatically enabled on PSP-2000/3000/Go/Street and bypassed on PSP-1000 to preserve 100% of compact city streaming headroom), eliminating jagged, broken strokes and dark halo fringes when 640×480 menus scale down to 480×272.
- **Smoother Car Specialties browsing and safer ISO High Memory headroom** ([#298]):
  - Previewing draw-time-only Car Specialties items (**Custom Gauges**, **Neon**, **Headlight Bulbs**, **Nitrous Purge**, **Hydraulics**, and **Doors**) now updates the car immediately without reloading the full 3D car model or churning showroom memory.
  - Capped the Partition 2 savedata headroom cushion on tighter High Memory `.iso` launches so the game stays safely above the 32 MiB extended-memory threshold while keeping the full 2 MiB cushion on standard Memory Stick Game Folder launches.
- **Improved race steering control on both the D-Pad and analog stick** ([#312]):
  - Added a smooth progressive steering ramp for the **D-Pad** during regular races and Free Roam so quick lane corrections and mid-speed turns no longer slam straight to full lock in a single frame and kick the rear into unwanted drifts, while keeping instant zero-on-release centering, instant counter-steer reversals, and unchanged Drag lane changes.
  - Set **Options > Controls > Stick Dead Zone** to **PS2 (16%)** by default (matching the original PS2 DualShock 2's 20/128 linearly rescaled dead zone and hysteresis), preventing worn or slightly off-center PSP analog nubs from pulling the car to the right on straights and smoothing fine steering inputs near center.
- **Highway Drags on PSP-1000 and Reverse Drag lane tracking** ([#247]):
  - Enclosed-world Drags (such as the Coal Harbor freeway events) now use the PSP-1000's 384 KiB fixed road ring buffer instead of pinning ~5 MiB of road data in main memory, eliminating multi-second loading holds and disappearing freeway geometry on PSP-1000 in both Quick Race and Career (with compact course fallback and collision-first grid setup on closed Street X, Drift, and URL circuits).
  - Reversing a Drag event in Quick Race now mirrors the four-lane geometry and recomputes ahead lane-change hints in the reversed direction so cars stay in the open lanes past harbor bridge dividers and rail-yard hazards instead of pulling into barriers along the old forward lane layout.
- **Career garage car select now matches the original prompts and dialogs** ([#314]). Removed the extra *"In your garage: X to drive it"* overlay and *"Your Car"* / *"In Your Garage"* bottom prompts in Career Car Select so the bottom legend keeps **Select Car**, choosing your current car displays *"You're already driving your <Car>!"* (**OK**), and choosing another garage car asks *"Do you want to drive your <New> instead of your <Current>?"* (**Yes / No**, defaulting to **No**) before returning to **The Garage**.
- **Main Menu and frontend keep Rachel's 350Z until resuming Career** ([#297]). Loading or switching a saved profile, visiting Profile Manager, or returning to the Main Menu no longer shows your Career car prematurely on the Main Menu turntable — Rachel's Nissan 350Z remains displayed across non-career menus until you enter **Resume Career** / **The Garage**.
- **Fixed floating world icon scaling and aspect ratio** ([#303]): Corrected texture vertical coordinate scaling on 3D floating markers (race events, performance/customization shops, garages, Outrun/Showcase challenges, info tips, and Bank pickups) so floating emblems render with crisp 2:1 proportions instead of appearing vertically squashed.
- **Restored Quick Race mode selection icons** ([#206]): Replaced track-list thumbnails (`TRACK_ICON_*`, which included play and completion marks and pushed artwork off-center) with the original mode emblems, centered properly inside the mode selector slots.
- **Rachel's 350Z and performance brakes now fit all four wheels cleanly with green/body-colored calipers** ([#212]): Upgraded brakes (**Street**, **Pro**, and **Extreme**) now replace both front and rear stock brake assemblies instead of only the front axle, orient discs and calipers outward at every angle without clipping or dark cutout halos, and default unpainted calipers to your car's body paint until customized in the Paint Shop (giving Rachel Teller's **Nissan 350Z** green calipers matching the original game).
- **Custom Trunk Layout interior panels now pick up your car's body paint** ([#316]): Fixed the **Custom Layout** audio housing in **Car Specialties > Trunk Audio** rendering dark inside the trunk (such as on the **Honda Civic**), so its painted interior panels match the car's paint and lighting like **Tuned Layout** and the original PS2 version.
- **Start grid: spectators no longer appear inside or in front of the cars at countdown** ([#91]). Every race mode and start animation (including four-wide Sprints, bridge/freeway Drags, Circuits, and the hydraulic-bounce intro) now hands the cars cleanly to the countdown where the intro placed them, highway tracks aligned onto the course move both the grid and the crowd together, and Quick Race Drags with fewer than four cars lock onto the inner lanes matching their starting slots.
- Fixed Visual Rating not displaying or updating when previewing and installing Car Specialties upgrades (Nitrous Purge, Doors, Hydraulics, Custom Gauges, Trunk Audio Layouts and components, Engine/Trunk/Underglow Neon, Lights, and Split Hoods), and reverting to Stock now recalculates the star rating accurately ([#302]).
- **Show Off in photo shoots now opens the actual doors and strengthens the viewfinder border** ([#309]):
  - Fixed Show Off during Showcase photo shoots so the car's door body panels, interior door trim, and door decals swing or lift together with the windows and mirrors across Stock, Scissor, and Suicide door styles instead of leaving the doors shut in the body.
  - Darkened the semi-transparent Showcase viewfinder matte around the magazine frame so the framing border stands out clearly, matching the original game.
- Pulled the showroom camera back and tilted its aim upward smoothly when an SUV (Cadillac Escalade, Hummer H2, Lincoln Navigator) rolls onto the turntable across the Main Menu, Career Garage, Car Lot, Quick Race Car Select, and customization shops, matching the original game's wider framing and eased return to regular cars (originally left too close, cropping tall SUVs behind the menus) ([#278]).
- **Fixed brief backward camera flashes while roaming or skimming walls** ([#259]): Prevented stray hardware pad signals on XMB `.iso` launches from momentarily triggering **Look Back**, and kept the chase camera aimed ahead of the car when walls or shop exits pull the camera close.
- **Preserved your selected camera view after exiting menus, shops, and the Garage** ([#273]): Cycling camera views during Free Roam or races now updates your saved **Options > Player > Camera** preference (**Bumper**, **Hood**, **Close**, **Far**, and PC chase presets) instead of resetting back to **Far** after leaving menus, shops, or the Garage (while returning to your saved view when a **Drift** event ends).
- **Matched Hood, Bumper, and rearview-mirror roll to your car on banked curves** ([#296]): Fixed the inverted roll direction so the first-person cameras and mirror lean with the car chassis and road banking instead of tilting opposite the car.
- Fixed invisible barriers blocking the **Coal Harbor Shipyard** hangar opening and jump, and added the Shipyard hangar roof to Bayview's rain shelter zones so rain no longer falls indoors inside the hangar ([#209], [#307]).
- Fixed invisible barriers across sunken railroad tracks and loading docks in **Coal Harbor West Railyard** as well as open jumps and ramps across Coal Harbor (`H23`, `H28`, `H33`, `J22`), while preserving guardrails along tall viaducts and real map boundaries. Open jumps and track drops clear immediately with the updated executable; regenerate city and weather data with the updated generator to remove the remaining edge walls and indoor Shipyard rain ([#211], [#307]).
- **Continuous car shadows across street curbs** ([#262]): Fixed car drop shadows breaking or flickering along sidewalk edges when driving over curbs across Bayview. Shadows now render beneath the car chassis and smoothly follow curb lips without cutting underneath the sidewalk or bleeding onto nearby walls.
- **No more white headlight blocks under your car on elevated highways** ([#264]): Fixed headlight projection on multi-level highway overpasses, crests, and compact-memory PSPs (PSP-1000) so occluded or lower-deck highway road geometry can no longer project bright rectangular light patches onto the asphalt beneath your car, while keeping headlight pools conforming cleanly across hills and uneven roads.
- **Restored true paint colors on opponent and traffic cars** ([#210]): Toned down the excessive doubled environment reflection and broad white specular glare on nearby opponents and Bayview traffic cars so close cars keep their rich paint colors and match both your own car and distant LOD models.
- **Fixed the Windows 10 generator file picker and manual path submission** ([#310]): Clicking **Browse** for your ISO or output folder now brings the system file or folder dialog cleanly to the foreground instead of opening it hidden behind the browser window, pasting paths wrapped in quotes (such as Windows Explorer's **Copy as path**) is accepted automatically, manual path entry stays usable while a dialog is open, and invalid paths or unavailable drives now report clear inline messages directly in the form.
- **Stage transition and story cutscenes play on time across every Career stage** ([#228]). Completing Stage 1 to unlock Beacon Hill, or finishing later URL finales to open Jackson Heights and Coal Harbor, could skip the unlock cutscene when Free Roam memory was fragmented, and Stage 2's first URL could trigger and consume Stage 3's unlock video too early. Cutscenes now free transient street memory before decoding when needed and match the exact career event before firing, while keeping Start/Cross/Circle skip intact.
- Creating a new profile or opening Load Profile / Load Game no longer hangs on a blank screen and shuts down the PSP ([#269]).
- Fixed PSP-1000 loading stalls (`LOADING IS TAKING TOO LONG`) when starting early Career events such as Sprint 4101 after Quick Race or Outrun encounters, and prevented Pause, World Map, Career Status, and Options transitions from failing silently back to Free Roam when memory is tight ([#274]).
- Recovered extra memory headroom in Center City on compact 16 MB PSP-1000 hardware by releasing idle showroom, debrief, menu, and finished Outrun rival assets and trimming distant city blocks under pressure, preventing peaks over 15.8 MB without losing roads or nearby buildings ([#313]).

## [0.4.2.1] - 2026-12-07 — I Need Speed

**0.4.2.1 is a hotfix and replaces 0.4.2.** It fixes freezes, races that would not load and
missing streets on the **PSP-1000** and on any PSP running without the extra memory. Everything
else is the same as 0.4.2. Already on 0.4.2? Only the game executable changed: update your output
folder with the 0.4.2.1 generator and copy the new `EBOOT.PBP` (or the new `NFSU2-PSP.iso`) to the
Memory Stick. Your saves carry over.

### Hotfix

- **PSP-1000: Free Roam no longer freezes after leaving the airport** ([#315]). In 0.4.2 the city stopped loading as soon as the game had an autosave waiting, and the car ran out of road for good. The city now keeps streaming while a save waits for your next stop.
- **PSP-1000: career races load again** ([#315]). On the longer tracks, such as Outer Ring in the prologue, the road for the player's handling filled the memory and the race stopped at "Loading is taking too long". It now takes a small fixed amount in career races, Quick Races and Free Roam, which also ends the "Handling error" pause while cruising.
- **PSP-1000: the road and buildings no longer vanish in the middle of a sprint** ([#313]). The memory freed above goes to the city around you, in career and Quick Race.

EA Trax: *I Need Speed*, Capone.

A much faster game generator, steadier Drag races, and fixes across the garage, the shops and
Free Roam from your open beta reports.

A new game executable and new converted game data: update your earlier output folder with the
0.4.2.1 generator (same ISO) or generate into a new folder, and install the complete
`PSP/GAME/NFSU2VIEW` folder (or the new `NFSU2-PSP.iso`). Saves move to version 17 the first time
0.4.2 writes them, and 0.4.1 cannot read them after that: back up `PSP/SAVEDATA` first.

### Changed

- **Faster, lighter game generator**: Dramatically reduced build time, temporary disk usage, and peak memory when generating the game from your ISO ([#275]):
  - Reads game data directly from the ISO without extracting ~2.7 GB of temporary archives first.
  - Dynamically uses idle CPU cores across conversion stages and accelerates decompression, vinyls, city geometry, triangle stripping, audio codecs, and racing-line optimization with a native Rust library.
  - Cuts racing-line memory usage per worker by more than 10x so multi-core generation completes in minutes instead of tens of minutes.

### Fixed

- Added a darkened, softly blurred version of Rachel's Press START screen behind the native PSP Load/Save/Delete dialogs instead of a flat grey background.
- Fixed race-intro cars on sloped bridges and ramps sinking their front or rear wheels into the asphalt by sampling all four wheel contacts to match the road pitch and roll, and smoothed race-intro camera ground height continuously (eliminating vertical snaps every 2 m over slopes and barriers).
- Fixed light side-scrapes and close passes beside traffic or rivals in Drag races falsely triggering **Totaled!**: car-to-car impacts now measure actual normal closing speed (matching wall impacts and the console originals) instead of total parallel speed, so only real head-on, rear-end, or heavy angled collisions wreck a dragster.
- Fixed Drag race AI rivals bumping into each other, swerving aggressively off the line, or appearing to float: visible Drag rivals now remain under full 4-wheel suspension physics, follow the original console priority/timeout lane-change state machine with speed-proportional steering and launch-apron handling (e.g., **Tunnel Construction** and **Bayview Bridge**), reserve target lanes so two rivals do not merge into the same lane, and use the corrected post-contact evasion direction.
- Fixed the XMB theme audio (`SND0.AT3`) loop metadata for the *I Need Speed* chorus so it plays reliably on PSP 6.61 XMB alongside the animated icon.
- Fixed an infinite Pause menu loop (`Handling error 13`) in Drag races such as **Bayview Bridge** and **Tunnel Construction** when grazing barriers or trackside ledges lacking source road-surface polygons.
- Improved Drag race lane-keeping on curving highways (such as **Tunnel Construction**) by following the continuous world-space lane path instead of piecewise course segments, preventing abrupt steering jerks into curve walls.
- Improved real-hardware framerate stability in demanding Drag races such as **Tunnel Construction** (now running at stable **30 FPS** on PSP-3000 without visual compromises) by optimizing wet-road GE command lists, streaming ring sweeps, car reflection/coat caching, and Drag AI updates.
- Added the boot media tag (`ISO`, `MS0`, `EF0`, or `HOST`) next to the version number on the debug overlay so screenshots and bug reports immediately identify `.iso` vs. folder launches.
- Fixed bright white/grey triangular reflection glitches appearing on car windows (such as the Nissan 350Z's rear glass) and panel edges on real PSP hardware caused by shared CPU data-cache lines between car vertex buffers and update flags.
- Fixed Drag lane-change steering failing to respond or losing control when **Stability Control** is enabled in Player Options (affecting both D-pad and analog stick across the original physics core and fallback handling). Drag races now preserve normal lane-change steering regardless of the Stability Control setting while keeping Stability Control active outside Drag ([#304]).
- Shop notices such as *"Not enough cash"*, *"Installed"*, *"Locked"*, and Car Lot status messages now appear in a clear framed banner drawn above shop panels, performance stat bars, Car Lot confirmation dialogs, and the EA Trax music popup across every Career and customization shop ([#305]).
- Fixed an invisible wall in Airport Runway Drag races (such as Runway 15),
  where construction-zone road heights from another event leaked into sunken
  dirt sections and triggered mid-run collisions ([#286]).
- Fixed an invisible wall across the street in Beacon Hill East when running in
  compact memory mode. Nearby planters, trees, and other street objects could
  disappear while the distant skyline backdrop was unloaded, leaving their
  collision walls invisible ([#283]).
- Fixed `.iso` (`disc0:`) streaming and high-memory boot on 64 MB PSPs (PSP-2000, PSP-3000, PSP Go, and PSP Street / E1000). ISO launches now use 512 KB chunked world reads, joined loading reads, and boot read-ahead like the `PSP/GAME/NFSU2VIEW` folder instead of falling back to 32 KB reads and host diagnostic defaults. When the ISO starts in the 16 MB compact mode on a 64 MB PSP, the Main Menu now shows a one-time notice explaining how to get the full 39 MB: enable the extra memory option for `NFSU20001` in your custom firmware (**Extra Memory** on ARK, **Force High Memory Layout** on PRO-C), with ISO Cache off, or use the `PSP/GAME/NFSU2VIEW` folder ([#298]).

- Free Roam Outrun rivals now show tail-light trails only when you are close enough to
  challenge them (and on your challenged opponent during the getaway) instead of leaving
  trails active on every roaming rival at all times.
- During a Free Roam Outrun getaway, any other active rival on the street now pursues the
  current leader instead of ignoring the race and driving away.
- Restored the orange SUV icon for SUV events on the Free Roam minimap and World Map
  filter, and restored the original pulse animation to Special Event stars on the
  minimap.
- Adjusted impact camera shake to scale amplitude (0.8x) and duration (1.2x) during the second jump/crash slow-motion camera zone, matching the original console behavior.
- Improved Drag handling and shift physics to match the original game's drivetrain behavior:
  - Drag races now engage the same yaw-stabilizing damping and rear-grip curve used in Drift when your car slides during high-speed lane changes.
  - Good and Perfect Shifts (including launches) now engage the clutch faster, boost tire grip, freeze first-gear engine heat during a clean launch, and deliver their half-second power surge directly through the drivetrain and throttle response—including scaling with nitrous—while Over Rev shifts slow clutch engagement.

- Fixed Career Garage -> Car Select missing the Visual Rating gauge and showing
  non-active garage slots as stock until selected. Highlighted slots now show
  their Visual Rating, installed visual parts, and modified performance bars
  while browsing ([#288]).
- Restored the missing bottom-left profile name and bank animation in the Career
  Garage ([#289]).
- Restored missing confirmation prompts when leaving the Career Garage, Car Lot,
  and customization/performance shops ([#287]).
- Fixed D-Pad navigation acting on menus and dialogs where only one axis should
  respond ([#293]).
- Restored the missing background behind the in-race leaderboard position
  indicator ([#294]).
- Added the minimap filter indicator in Career Free Roam when one or more World
  Map icon categories are filtered ([#295]).
- Restored vehicle tail-light trails at speed and added **Options > Video > Light Trails** (**Nitro Only** by default so normal driving stays crisp; switch to **On** for full speed blur without nitrous, or **Off**) ([#267]).
- Added World Map to the Career Garage menu (available from Stage 2 onward) and removed extra non-original text overlays from the garage ([#260]).
- Fixed Megalow Parts showing Stage 3 upgrades instead of capping at Stage 2, and added Return To Stock with free re-installation of owned performance parts ([#280]).
- Fixed a car model visual glitch when releasing the Look Back camera ([#282]).
- Kept menu controls responsive after Dyno Tuning and shop scenes ([#257]).
- Made a Free Roam freeze near the waterfront shop less likely: city loading now waits while a Career save is being written to the Memory Stick ([#268]).
- Fixed a freeze/shutdown when starting a race after resuming from PSP sleep mode ([#254]).
- Fixed rev limiter audio cutting out and the tachometer needle freezing at redline in Manual Transmission: PS2 engine banks without a separate redline loop now keep the engine audible with a rev-limiter stutter while the tachometer needle bounces off redline ([#290]).
- Fixed Free Roam freezes on PSP-1000 after finishing races or Outrun events. Under
  tight 32 MiB memory, missing world geometry ahead could trigger back-to-back 8-second
  streaming holds while race opponent models stayed resident in memory; Free Roam now
  releases cached race opponent models when leaving an event on PSP-1000, reclaims space
  when geometry runs out of memory, and avoids consecutive geometry-only stalls when the
  road collision ahead is already safe ([#252]).
- Fixed Drag lane changes in the Bayview Bridge curve and descent. The car
  follows the bend, accepts downhill lane changes, and stays on the upper road
  when you release steering ([#234]).
- Career Statistics has its own list icon in the pause menu ([#226]).
- Drafting works for your car again. Since v0.4.1 brought the original game's handling to
  your car, tucking in behind a rival still showed DRAFTING and paid its points, but the
  slipstream no longer cut your air drag, so it never pulled you closer. Your car now takes
  the slipstream as in the original game, as the rivals always did.
- Fixed AI opponent collision hitboxes lagging one frame behind their visual models during races. In the frame loop, race AI opponents previously moved after vehicle-to-vehicle collision checks, so their collision boxes sat behind by a full frame's travel while Free Roam traffic and outrun rivals were already up to date ([#292]).
- Fixed a handling error that could open the pause menu when hitting a locked-area barrier in Free Roam ([#258]).
- In Career Free Roam with Manual transmission, pressing Down in 1st gear now shifts into Neutral instead of opening Career Statistics or the World Map (allowing Neutral-to-1st rev launches on the default control layouts); pressing Down again while already in Neutral or Reverse still opens Career Statistics or the World Map ([#248]).
- The Paint Shop now enforces Career paint unlocks instead of showing every paint finish unlocked from Stage 0: Base Paint starts with Gloss available while Metallic, Pearlescent, and undiscovered part paints remain locked until their shops are found ([#248]).
- Fixed wall and car impact sparks appearing white instead of yellow-orange. Sparks now use the original game's animated spark sheet, wall-scrape glow, and color curves ([#263]).
- Pulling the handbrake now visibly locks the rear wheels in replays and when using dyno-tuned
  handling as well, matching live racing under the original game's physics; spinner rims also
  coast down independently per wheel when a wheel locks up ([#250]).
- Fixed **Customize Car > Performance** in the main menu showing only Engine, Transmission, Nitrous, and Turbo. All nine performance categories (including ECU, Suspension, Tires, Brakes, and Weight Reduction) now appear in the original order, with locked categories showing their padlock and unlock requirement until earned in Career ([#251]).
- Fixed shop prices across the Performance Shop, Graphics Shop and Car Specialties to match the original game's data: Performance packages now price only the selected stage's uninstalled parts instead of summing earlier stages (e.g. Turbo Stage 3 is now $8,000 instead of $12,000), returning to Stock/None or removing decals and recoloring an installed vinyl are free, and Side Mirrors (paintable and carbon), Spinners, Custom Gauges, Hydraulics and Doors use their original per-level prices ([#281]).
- Fixed a crash when finishing a race after long sessions or loaded savestates where recycled thread IDs could run the wrong thread entry point (such as `LapRecord` jumping into `WorldPreread` after its buffer was freed) ([#261]).

## [0.4.1] - 2026-11-22 — I Am Weightless

EA Trax: *I Am Weightless*, Septembre.

A lighter Bayview and a steadier Free Roam, the original game's handling data for your car, and
the fixes from the open beta's first week of reports.

A new game executable and new converted game data: update your 0.4.0 output folder with the 0.4.1
generator (same ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW`
folder. An update from 0.4.0 converts 51 of the 81 steps again (the city, the event tracks and
their barriers, the original physics and road data, and the career data). Saves stay at version 16.

### Added

- The generator can now make a PSP ISO. With **Also create a PSP ISO** on (the default), it writes
  `NFSU2-PSP.iso` next to the `PSP` folder once the folder passes verification: the same verified
  game files laid out as a PSP disc, read back and checked after writing, with no extra tools to
  install. Copy it to `ISO` on your Memory Stick and launch **NFSU2 ISO** from the XMB (custom
  firmware with an ISO driver, such as ARK). Options, records, saves and bug reports stay on the
  Memory Stick.
- Choose whether D-Pad Down opens the World Map or Career Statistics in Career Free
  Roam. The other screen stays available from the pause menu ([#226]).
- The generator records computer specifications, available RAM and disk space, plus the
  start time, process ID, stages and elapsed time of each racing line. Long stages include
  Python stack traces to help investigate conversions that stop progressing ([#224]).
- Previous conversion logs and unfinished working data are preserved when restarting a
  generation or update, so an earlier failed attempt remains available for diagnosis ([#224]).
- When verification flags converted racing lines or the game data pack, the report
  includes the sample count for each generated line or the affected files inside the
  pack ([#231]).

### Changed

- Gameplay options now show that the units setting also changes dyno power and
  torque. The choices list MPH / bhp / ft-lbs and KM/H / kW / Nm ([#217]).
- Updated player-car handling with physics data and rules from the original game,
  including separate tuning for Drift, Drag and Street X. The handbrake disengages
  the clutch in Drift and preserves drive torque in Drag.
- This is the game's biggest performance jump since the first closed beta build. In v0.4.0 and
  earlier builds, many stretches of Bayview could dip below 20 fps in Free Roam, with brief drops
  to around 5 fps in the worst spots. Free Roam now holds 30 fps much more consistently across the
  city on both memory profiles ([#237]).

  On a PSP-3000 running with the PSP-1000's memory budget, all 18 benchmark stretches met the
  30 fps target on at least 95.8% of frames. City blocks spend less time in low detail as the
  streets load, and races get a smaller boost from the same improvements.

  The game updates car paint, highlights, and HUD elements only as needed, reuses wet-road and car
  reflections where possible, and makes better use of the PSP's cache.
- Bayview is lighter on the PSP's graphics chip and smaller on the Memory Stick. The
  generator now builds the city's triangle strips with turns, so the same triangles,
  textures and collision take about a fifth fewer vertices to draw, and the city file
  drops from 530 MB to 442 MB (PS2 disc). On a PSP-3000 with extended memory, the four
  heaviest Free Roam stretches we time went from 94.6-97.3% to 97.2-98.6% of their
  frames at 30 fps. Update your game folder with the generator to get the new city.

### Fixed

- Hidden races show their marker on the street when you drive near one, as in the original,
  while staying off the minimap and the world map. Stage 5's last URL tournament asks for 35
  World Event Wins and only 34 world races ever reach the map, so the 35th has to be a hidden
  race; without their markers they could not be found, and the final race against Caleb never
  came. Saves already stuck at 34/35 are covered: cruise Bayview, find a hidden race, win it, and
  the last URL tournament and then the final follow ([#204]).
- At night, street fog blends into the regional rain color as rain sets in ([#218]).
- The title screen plays its music and Continue sound at their default levels.
  One saved profile loads directly and shows Load Complete. With multiple profiles,
  the PSP save list opens on the last one you used. Your saved audio settings take
  effect in the main menu ([#229]).
- Circle leaves Pause, Career Statistics and World Map open. Help stays silent
  when you press Circle or Cross. Bounded selectors in Options, Quick Race,
  EA TRAX and the career menus only play navigation sounds when the selection
  moves ([#214]).
- Wet-road reflections fade in and out as the light and rain change, and return
  gradually after camera cuts ([#219]).
- The finish banner shows your placing above your race time or drift score ([#243]).
- Street X starts without the extra nitrous warning ([#244]).
- Rachel's welcome plays during the airport scene at the start of Career ([#208]).
- The minimap fills its circular frame without clipping along the right and lower
  edges ([#207]).
- The World Map can restore GPS guidance to the active destination after you turn it off
  during a timed photo shoot ([#238]).
- Drift opponents use the speed planned for corners and traffic, carry more speed sideways
  as they slide, and steer toward a nearer point when their target is behind a wall ([#193]).
- Drift results show the opponents' car models alongside their names and scores ([#227]).
- The World Map shows the same sponsorship crosses and special-event stars as the
  minimap ([#232]).
- Career Free Roam has a **Reset Car** option in the pause menu to recover a car
  trapped outside the road, including after resuming a save ([#233]).
- Quick Race loads the starting grid's collision before nearby scenery in the
  compact memory profile, reducing loading failures before the countdown. City
  Quick Races also load distant road physics on demand to leave room for scenery.
- The generator leaves room for the desktop in its default CPU worker budget and
  applies that budget to parallel steps such as vinyls, rims, movies and audio ([#225]).
- The racing-line step releases large temporary matrices sooner and reduces
  its worker count when available memory is low ([#225]).
- Racing-line workers use one numerical-library thread each, even if the system
  environment requests a larger pool ([#224]).
- When a racing line needs a less restrictive curvature limit, the generator retries
  the solver without rebuilding that pass's matrices ([#224]).
- Collect unique rewards at the shop entrance. The unlock SMS arrives as soon as the
  qualifying Outrun ends and remains in the mailbox after saving and reopening Career ([#220]).
- Use the original game's top-gear shift point in Drag, avoiding misleading perfect
  or over-rev cues after the last available gear. Downshifting from first also
  returns to neutral in Drag ([#222]).
- Allow nitrous purge during the race countdown, with the car still held on the grid
  until the start ([#223]).
- Re-encode the XMB icon preview at 144×80 with a smaller video and navigation data
  for the official PSP menu. The updated logo alignment and the preview music are preserved
  (XMB art by Zane Flynt / BananaSplitGamer). Physical XMB playback confirmation is pending ([#205]).
- When launched from a PSP ISO, write existing diagnostics and manual bug reports to
  `PSP/SYSTEM/NFSU2VIEW/logs` on the Memory Stick, including watchdog stall reports,
  instead of attempting to write to the read-only disc.
- When launched from a PSP ISO, save Options, race records and EA TRAX preferences on the
  Memory Stick, and remember the last selected profile after restarting.
- PSP ISO startup no longer treats the read-only disc as a development host, avoiding a
  failed EA movie startup.
- In Options, sliders line up with their tracks, the side marker follows the selected row,
  and the selection and panel edges no longer look clipped ([#216]).
- In Career Status, the progress bars and markers now follow overall, stage and visual
  rating progress. The World Map legend lines up its labels, symbols and GPS checkmarks
  in consistent columns ([#204]).

## [0.4.0] - 2026-11-16 — Celebration Song

EA Trax: *The Celebration Song*, Unwritten Law.

**The first open beta.** Anyone can download the generator, make the game from their own disc and
report what they find; no invitation is needed. Up to 0.3.1 this was a closed beta.

Based on [OpenUG2](https://github.com/whoismept/OpenUG2) by whoismept and the OpenUG2 contributors (MIT).

A new game executable and new converted game data: update your 0.3.1 output folder with the 0.4.0
generator (same ISO) or generate into a new folder, and install the complete `PSP/GAME/NFSU2VIEW`
folder. An update from 0.3.1 converts 70 of the 81 steps again. Saves move to version 16 the first
time 0.4.0 writes them.

### Added

- The game has its own look in the XMB: an icon video, a background and a theme by
  BananaSplitGamer, the same whether you generated the game from the PS2 or the Xbox disc.
  Highlight NFSU2 PSP under Game → Memory Stick to see the video and hear the theme. Generate the
  game again (or update your folder) to get it ([#205]).
- The GPS chimes when it finds your way, as in the original game: once when it locks on to your
  destination, and again each time it works out a new way after you leave the route. Needs the
  converted game data from this version's generator ([#106]).
- Options > Video has a Brightness slider, right under Widescreen. The page's calibration test
  tells you to lower your television's brightness until the Need for Speed Underground 2 logo
  disappears; the PSP's screen has no such knob, so the game now has one. Slide it left until the
  logo sinks into its black box, or right to lift the shadows on a dark night in Bayview. The
  middle, the default, leaves the picture exactly as before, and the choice is saved with your
  other options. In an emulator, where the page has one more row (Frame Rate), the list scrolls.
- Options has a Debug page of its own, with its own icon, after the original's pages, both in the
  main menu and in the pause menu. It holds the two switches below.
- Options > Debug has a Debug Overlay switch. It is On by default: the
  frame rate and the debug lines stay at the top of the screen as before, so your photos for bug
  reports still show them. Switch it Off for a clean screen with just the race HUD, ready for a
  shot of your ride under Bayview's neon. The choice is saved with your other options, the game
  keeps writing its bug report files either way, and the version stays on the title screen.
- Two extra chase cameras, Close (PC) and Far (PC), after the PS2's four. They sit where the PS2's
  Close and Far do, but look through the wider lens of the PC version, so your car takes a little
  less of the PSP's small screen: its rear bumper stays in the picture through hard corners, and
  more of Bayview fits around it. The PS2's Close and Far are unchanged and Far is still the
  default. Press Up while driving to reach them (Close, Close (PC), Far (PC), then back to Far),
  or pick one in Options > Player > Camera to start every race in it ([#161]).
- Options > Debug has an Open Bayview switch ([#203]). Off by default, the
  city opens area by area as your career goes on, as in the original. Switch it On and the red
  barriers come down: cruise from City Core to Jackson Heights and Coal Harbor whenever you like.
  Only the barriers go. Your career stays where it is: no races, shops or messages from areas
  you have not reached yet, and nothing extra goes into your save. Change it from the pause menu
  and the barriers come down or go back up right there; caught behind them, use Jump to Garage.
- Performance Tuning / Dyno works the way it does on the console. From the garage, the Performance
  Shop or the Car Shop the game first asks "Do you wish to Performance Tune / Dyno your car?", then
  lets you pick the race mode you are tuning for (Circuit, Drag, Drift, Street X or URL Race). The
  car does a dyno run: flat out up to third gear, the power and torque curves draw in as the revs
  climb toward the redline, and the visit's first run stays faintly behind them to compare against.
  The results put this run next to the one before it and the first. The Dyno's own menu then offers
  Tune Settings, Test Run, another Dyno Run, Mode Select and Quit Tuning. ([#144])
- The Dyno is a place again: say yes and the game loads the Speedway, your car rolls into the dyno
  garage and stops on the rollers, and the Dyno's screens come up over it there, with the engine
  revving through the gears and the wheels turning on the rollers during a Dyno Run. The analog
  stick swings the camera round the car, and L and R move it in and out. Pick Test Run
  and the car backs off the platform, swings round in a J-turn and heads out to the course; Return
  to Dyno from the test's pause drives it back in. ([#144])
- Test Run takes your tuned car out alone on the Speedway's test courses: Circuit and URL tunes on
  Speedway Industrial, Drift and Street X tunes on the SW Drift/StreetX Tune course, ten laps each,
  and Drag tunes for one pass down the SW Drag Tune strip. When the laps are done it simply starts
  again. Its pause has Resume Test Run, Restart, Tune Settings, Return to Dyno, Options and Quit
  Tuning, so you can tweak and go straight back out. ([#144])

### Fixed

- The Body Shop browses like the original game: the categories (Front Bumpers, Rear Bumpers, Side
  Skirts...) sit on the carousel at the top and each category's parts in a vertical list beside
  the car, instead of the parts on the carousel. Rims and Carbon Fiber keep their own screens. This
  covers point 6 of [#29]; the part-by-part camera and its other points stay open.
- Customize Car looks like the original game's Customize Car Select: no labels or button hints
  over the car and its stats, no empty bar under the car list, no lone X in the bottom bar, and the
  list's name up between the L and R tabs. It opens on All Cars (the stock cars, then your My
  Cars), with Stock Cars and My Cars a press of R away, as on the PS2. In the Car Lot, "Do you want
  this stock ...?" and the trade-in question come up in the game's usual Yes / No window. This
  covers part of [#173] (the menu items); its other points stay open.
- Your bank shows the cash the way the original game does: no dollar sign, with commas
  ("12,345"), in the bottom bar of the menus and in the street's bank indicator. Cash picked up in
  the street reads "Bank Reward: 1,000" ([#200]).
- Skipping the movie that plays after you leave the title screen alone now brings you back to
  the title screen, with Riders on the Storm from the top, as on the PS2; the button you skipped
  with no longer takes you straight to the main menu ([#187]).
- The World Map's list (Your Car, Circuit, Sprint, Car Lot...) and the event list of the garage's
  map stop at their first and last entries instead of jumping to the other end, as in the
  original game. Picking a place for the GPS and changing the map's area still go round, as they
  do there ([#135]).
- L and R on Quick Race's car list click as they switch between All Cars, Stock Cars and My
  Cars, as on the PS2 ([#176]).
- With Menu Music Volume turned all the way down, the menus play the original's background
  instead of silence: the crowd, engines and snippets you hear on the PS2, in the main menu, Quick
  Race, the options, My Cars, the career's garage and each shop with its own ([#176]). Generate the game
  again (or update your folder) to get the new music file.
- The turbo gauge drops and the blow-off valve opens at every gear change, even with the
  throttle held down, as on the PS2 ([#178]).
- A car with a level 2 or 3 turbo backfires when it drops into reverse, neutral or first, so
  tapping reverse pops the exhaust each time, as on the PS2 ([#178]).
- A division by zero somewhere in the game no longer freezes and switches off the PSP. That was
  how the Spinners hang fixed in 0.3.1 ended: the PSP itself carries on after one, as the GameCube
  version does, but the game stopped the console on purpose. Now it carries on too, and the
  debug overlay shows a red `DIV` count for the ones it can catch, so a photo of the screen still
  tells us where to look ([#148]).
- Leaving a closed-course race for Free Roam (Street X, Drift, the first URL race) no longer
  freezes the game on "THE GAME STOPPED RESPONDING". The game only remembered where to put you
  back in Bayview if your car stood right on the event's marker with room all around it, so the
  way back could be lost and the trip back to the city was then refused with the game stuck.
  Like the original, the game now keeps the spot you entered the event from, and if that spot is
  blocked when you come back, it puts you in the nearest clear one ([#195], [#152]).
- A game folder with a missing file no longer leaves the game on a black screen at startup. If
  the title screen's file is not there (a generation or a copy that was cut short), the game now
  says which file is missing and asks you to generate the game again and copy the whole output
  folder ([#172]).
- The post-race menus no longer pause the game. Start does nothing there, as in the original,
  and the race's ending keeps rolling behind Race Stats and Post Race ([#154], [#191]).
- Winning a drift plays the winner's ending scene again: the drift's winner is whoever banked the
  most points, not the first car over the line. The downhill drifts end without a scene, as in
  the original ([#191]).
- A drift lost to a crash shows its points in red for a second, as in the original, instead of a
  "Drift Lost" message ([#191]).
- Without a turbo, the drift HUD's slip angle sits by the tachometer on its own short backing, as
  in the original, instead of beside an empty boost gauge frame ([#191]).
- A chain of near misses shows as "+100x2", "+100x3" and so on, as in the original, instead of
  "+200", "+300". The nitrous it pays is unchanged ([#132]).
- Drift races hold 30 fps more often. The drift handling looks up the track under each wheel
  much faster, with exactly the same result, so your car drives as before.
- The green arrow for your car on the World Map now turns with the car and points where you are
  headed, as in the original game; it used to point the same way whatever your heading
  ([#201]).
- The bank in the Free Roam HUD sits on its dark grey strip again, as on the PS2, and so does the
  showcase's clock. Picking up bank cash now shows "Bank Reward: 1,000" under your balance, popping
  in and then sliding up into it, as in the original, instead of a plain message in the middle of
  the screen ([#182]). Needs the converted game data from this version's generator.
- The distant palm trees no longer show black edges round their fronds as you drive toward
  them: their far sprite is cut out of its black background cleanly, without the dark rim
  ([#167]). Needs the converted game data from this version's generator.
- Scrolling and pulsing textures move at the original's speed: the airport runway's pulsing
  lights in the URL and drag races, the water, the waterfalls and the neon signs ran four times
  too fast ([#192]).
- The Twister hood's air ducts are carbon like the rest of the hood, as on the PS2: on Rachel's
  350Z they showed the green paint and purple flames of her vinyl through them. A carbon fibre
  hood you fit in the Car Specialties Shop gets carbon ducts too ([#183]). Rachel's car needs the
  converted game data from this version's generator.
- In an outrun, the arrow that points at the rival once they get far ahead is orange again, as
  in the original game, instead of the GPS's blue ([#186]). Needs the converted game data from
  this version's generator.
- Games generated from the PS2 disc play the menu sounds, the street's chimes (new mail, the
  event icon, bank cash) and the hydraulics' bounce at their original pitch; they played about
  one and a half semitones too high. Games generated from the Xbox disc already had the right
  pitch ([#158]).
- Triangle on the main menu, where there is nothing to go back to, no longer plays the "back"
  sound, as in the original ([#174]).
- The SMS mailbox clicks when L or R changes the mailbox and when Up or Down moves through the
  messages, as on the PS2, and the D-pad's Left and Right no longer change mailboxes ([#181]).
- Jump to Garage in the pause menu takes you to your garage with its own menu, inside the garage,
  as in the original. Before, the garage menu came up over the main menu's background. The main
  menu's Career shows the same garage once the prologue is over. Resume Career then drives you
  out where you paused, instead of out of the garage door ([#199]).
- The career remembers where you left your car, as on the PS2. Quit to Main Menu from Explore Mode,
  come back with Resume Career, and you start where you stopped, not at the garage door or back
  at the airport. Drive into your garage and quit from its menu, and you drive back out of its
  door. During the prologue, Resume Career puts Rachel's 350Z back on the street, with no stop in
  a garage you have not visited yet. A save from an earlier version resumes as before the first
  time, then keeps your place from then on ([#184]).
- Return to Explore Mode, after a race or halfway through one, puts you back at the race's
  marker in Bayview, where you accepted it. Before, a city race left you at its line, or wherever
  you were when you quit ([#198]).
- Once you pick your first car at the car lot, the prologue's three races close and only the garage
  is left to visit, as in the original. Hidden races, like the prologue's circuit in El Norte, no
  longer show on the minimap or the World Map, even after you find them; you still race one by
  driving into it ([#180]).
- A new stage opens in the original's order. Rachel's text about the new area pops up on its own
  once you are back in Explore Mode, and her call about it comes 15 seconds later. The Pick a
  Sponsor! screen now waits for your first win in a world race of the new stage, as on the PS2,
  instead of showing up right after the last race of the stage before. Her call about the
  sponsor's terms follows once you are back on the street ([#202]).
- Stage 5's final race now comes up once you have won the stage's world races. The 35th could
  stay off the map for good: a hidden race on the same course, still waiting to be found, kept it
  away, so the World Event Wins stopped at 34/35 with nothing left to race. The original has no
  such rule; both races now share the course, each at its own marker ([#204]).
- The street's shop dialog speaks as in the original: before your first visit each shop greets you
  with its own welcome ("Welcome to the Bayview Body Shop, Beacon Hill East store...") and the
  parts it opens, and only then asks "Would you like to enter the Shop?". The welcome stays until
  you go in. The "Found: Body Shop" message that popped up when you came near a hidden shop, which
  the original doesn't have, is gone ([#188]). Needs the converted game data from this version's
  generator.

## [0.3.1] - 2026-11-14 — That'z My Name

EA Trax: *That'z My Name*, Sly Boogy.

Every career now has a name on it: the main menu gets the original's Profile Manager, each profile
keeps its own career and its own My Cars on the Memory Stick, and the XMB lists them by name.
Outrun rivals fight back once you pass them, the mountain drifts and the shops stop running out of
memory on the PSP-1000, Bayview's ramps keep the GPS on the right road, the movies get a Movie
Aspect choice and start smoothly, and the menus' panels get their rounded corners back.

A new game executable and new converted game data. Update your 0.3.0 output folder with the 0.3.1
generator (same ISO), or generate into a new folder, and install the complete result. Updating
from 0.3.0 converts 47 of the 81 steps again. The v0.3.0 generator checks for this version when
you open it and asks before downloading anything.

### Added

- Several profiles, as in the original game. The main menu now has the Profile Manager
  (between Customize Car and Options), with Create, Load, Save and Delete. Each profile is a
  save of its own on the Memory Stick, with its own career and its own My Cars, picked from the
  PSP's own scrolling list of saves. Up to eight fit, and the XMB shows each one under its
  profile's name ([#136]).
- Options > Video has a new Movie Aspect row for the movies (the EA logo, the intro, the story's
  scenes with Rachel and the tutorials): **Stretched** fills the PSP's wide screen with the whole
  picture, **4:3** shows it at its original shape between black bars, as before, and **Cropped**
  fills the screen at the right shape and trims the top and bottom, never through a line of text:
  the EA logo keeps its brand line, and the story's comic-book scenes, with captions and speech
  balloons at every edge, play stretched instead. Stretched is the default; the choice is saved
  with your other options.

### Changed

- Career opens its own menu, as in the original: Resume Career, Start New Career and Load
  Game. Start New Career now creates a new profile in a slot of its own and leaves your other
  careers on the Memory Stick instead of replacing the one you had. The garage no longer has a
  New Career item. As on the PS2, a career needs a profile: answering No to "create a new
  profile?" takes you back to the menu. Your current save opens as before, with nothing to do on
  your part, and keeps the cars in My Cars; it stays the first profile on the list. A career you
  played without a profile is still there: pick it with Load Game, give it a name, and it goes
  on where you left it ([#136]).
- Options > Video drops Screen X and Screen Y. On the PS2 they nudge the picture to fit inside
  an old TV's edges; the PSP screen always shows the whole frame, so they did nothing. Frame Rate
  is available in PPSSPP with the expanded memory profile. PSP and PS Vita via Adrenaline
  target 30 fps. Your saved settings stay as they were ([#145]).

### Fixed

- The Audio and Video pages of Options look like the original again: the picked row sits in its
  rounded dark bar with the round arrows on either side, the sliders end in the round tab with
  rounded green fills, the names and values are dark on the light panel with the picked one
  pulsing green, and the volume numbers that spilled past the panel are gone, as on the PS2
  ([#145]).
- GPS guidance uses the original road heights on Bayview's ramps and overpasses, including the
  U-turn by the airport, where the route used to dip toward the street below ([#106]).
- Career races no longer freeze at the finish line while a new lap record waits for the
  Memory Stick ([#146]).
- Outrun rivals now race you once you pass them: they find a way to the street you are on,
  follow you through the turns at full racing pace and try to take the lead back, instead of
  carrying on down the road they were on. In the lead they keep the original's outrun pace.
  ([#155])
- On the PSP-1000, the downhill drifts in the mountains no longer fall back to "Low memory:
  previous drift handling". The original game's drift handling now keeps only the stretch of
  Bayview's road around the run, as the original streams it, instead of the whole city's, and
  takes a fraction of the memory on every PSP. ([#171])
- The prompts of races, shops and the garage open on Decline (or Cancel), as in the original:
  press Left to pick Accept, Right to go back to Decline, then X. Before, Accept came already
  selected, so the X that followed took you straight in, and Up or Down also swapped the
  buttons ([#179]).
- The steep concrete ramp up to the deck in City Core can be climbed at full speed again, at
  any angle. When the wheels left the ramp for a moment on the way up, the game took its
  steepest part for a row of steps and stopped the car dead against them, an invisible wall
  that only let you through slowly ([#189], first reported in [#73]).
- Spinners in the Car Specialties Shop no longer freeze the game or switch off the PSP. Early in
  the career, before any Spinners are on sale, the category now shows its padlock and stays shut,
  as in the original, instead of opening an empty list. ([#148])
- On the PSP-1000, picking up cash or a tip on the street no longer makes Bayview reload around
  your car. Like the original, the game keeps that progress in memory while you drive and writes
  it to the Memory Stick at your next stop: a pause, the map, a race or a shop ([#166]).
- On the PSP-1000, trying parts in the shops no longer stops with "Not enough memory to show the
  parts on the car" and the stock car. The car on display now makes room for the part you are
  looking at before it is put together, as the original does ([#156]).
- Movies start smoothly from the Memory Stick. The EA logo could skip frames in its first
  moments right after launching from the XMB, because its sound started before its first
  pictures had loaded. Each movie now holds a black screen for a moment while its first pictures
  load, then starts its sound with the first picture, and reads ahead as it plays.
- The rounded panels of the menus, the garage, the shops and the Memory Stick questions have all
  four corners rounded again, as on the PS2. Two of the corners showed the wrong piece, leaving a
  small dark notch at the top right and bottom left of the light box, and a faint line ran down the
  left end of the No button.
- The menu after a race plays its sounds again: moving between Restart, Quit and the other
  choices, taking one and backing out sound as they do on the PS2, and so does the OK/Cancel
  question that follows ([#150]).
- The cash, SMS, shop and event chimes no longer echo in tunnels and under the railway. The
  street's own sounds keep the tunnel's echo; the chimes play dry, as the menus' sounds do
  ([#164]).
- The street's song no longer plays on while you change the settings in the pause menu: it
  holds its place on every page and carries on when you go back to the road ([#163]).
- The title screen's Electronic Arts band and copyright line sit where they do on the US PS2,
  a little higher on the screen than before ([#162]).
- A car's factory paint no longer counts toward its Visual Rating. Trying a new body colour
  raises the rating on the meter, and the new colour keeps it once bought, by the original's
  paint table ([#170]).
- Browsing the Rims shop no longer drops the frame rate: the brand and style lists are built
  once per page instead of over and over while they are on screen ([#149]).
- In the Car Specialties Shop, the red underglow shows the Visual Rating meter while you try
  it, the next category keeps its own icon, and Scissor doors open with the original's motion
  on the cars that have it ([#157]).
- The bumper camera no longer leans into the turns: it follows the car's body roll, without
  the extra tilt the car's own picture gets while steering ([#160]).
- The "GPS deactivated" message shows a single, centred OK button, as on the PS2, and its
  panel has its rounded corners like the other questions ([#177]).
- The GPS route to a shop that sits under an overpass, such as the body shop in City Core, now
  ends on the street with the shop's entrance instead of on the road above it ([#106]).
- The pause menu's panel has its four rounded corners, as on the PS2 ([#116]).
- The generator lists each finished event while it computes the racing lines, so a long
  generation shows its progress ([#159]).

## [0.3.0] - 2026-11-07 — Back on a Mission

EA Trax: *Back on a Mission*, Cirrus.

Bayview's shops open their whole catalogue: the Car Specialties Shop gets Lights, Nitrous Purge
and Split Hoods, Trunk Audio fills its slots, and every shop lists only what your career has
unlocked, as the original does. Hydraulics work on the street again, SPRAY SHOW is back, the
World Map lets you pick a place and set the GPS on it, street racers roll up riced out, Rachel's
350Z finally sounds like her tuned car, the menus keep the console's widescreen proportions, and
a math slip or a quick exit from a shop can no longer switch off your PSP.

**The generator now updates itself, starting with this version.** Download v0.3.0 by hand once,
as before. From then on, the generator checks for a newer beta each time you open it and asks
before downloading anything; no account or sign-in is needed. Earlier generators (v0.2.6 and older) do not have this, so they will
not offer v0.3.0 on their own.

A new game executable and new converted game data. Update your 0.2.x output folder with the 0.3.0
generator (same ISO), or generate into a new folder, and install the complete result. Updating
from 0.2.6 converts all 81 steps again (the data formats changed), so it takes as long as a
complete generation; generating into a new folder gives the same result.

### Added

- Hydraulics work while you drive, as in the original. Under 10 mph, hold the handbrake button
  and push the stick up or down to raise or drop the front or the rear (LVL 2 and 3 also lift a
  side); on LVL 3, tap it twice and hold to bounce the car off its springs. Working the rams pays
  **Hydros** points and every bounce pays **Bounce** (25 points, up to 20 a race), and both
  refill your nitrous. Over 30 mph, and in drift and Street X races, the rams come back down
  ([#132]).
- The generator now keeps itself up to date. Each time you open it, it looks for a newer beta and
  asks `vX.Y.Z available: update?` before downloading anything, with no account or sign-in
  needed. Every download is checked against the checksum published with the release,
  your current version stays in place until the new one opens, and if the new one does not start
  you are back on the previous one. After an update, the generator offers to update the game you
  generated before, converting only what changed; if that update cannot be verified, it tells you
  to generate the game from scratch in a new folder. Download this version by hand once: from then
  on, updates come through the generator.
- The Car Specialties Shop has the original's full line-up: Lights, Nitrous Purge and Split
  Hoods join Custom Gauges, Neon, Window Tint, Hydraulics, Trunk Audio, Spinners and Doors, in
  the original's order ([#54]).
  - **Lights**: the 14 headlight bulbs, from Xenon to Bright Yellow. The car's headlights light
    up in the bulbs you browse, and the ones you install colour the beam on the road and the
    glow of your lamps on the street.
  - **Nitrous Purge**: the free Type 1 kit, then the Type 2 and Type 3 kits with their nozzle
    layouts and colours, from Sky Blue to Magenta & Blue. Hit the nitrous while you're stopped
    or off the throttle and the kit blows from the hood and in front of the wheels instead of
    the exhaust flames; the car shows it off in the shop.
  - **Split Hoods**: Trap, Copperhead, Velocity, Cobra and Gato now live here instead of the
    Body Shop's Hoods, and open in two halves in the shop.
  - They open as in the original: Xenon and the Type 1 purge from the start, the rest with
    later stages and shops; Trap with its showcase. Trunk Audio still opens with the
    second stage's Car Specialties Shop, as in the original.
- Trunk Audio is complete. With a trunk layout installed, the Car Specialties Shop's Trunk Audio
  opens on Audio Components and Trunk Layout, as in the original. Each layout has its own Trunk
  Slots (two in the Standard Layout, four in the Tuned, five or six in the Custom, up to twelve in
  the Hummer H2, Escalade and Navigator), and each slot takes the components of its size: Kicker,
  MTX, JL Audio, Clarion and NFSU subs, JL Audio, Kenwood, Alpine and Kicker amps, LCD screens,
  crossovers and NOS or Nitrous Express bottles, 56 in all. They sit on the layout's own mounts,
  count toward your Visual Rating and open with the layouts' shops; installing another layout
  empties its slots, as the original does. Trunk Neon now asks for the Custom Layout ("You must
  upgrade your trunk to CUSTOM LAYOUT in order to install trunk neon."), and Engine Neon for the
  level 3 Engine, ECU and Turbo, as in the original; the trunk's tubes light up only in the Custom
  Layout, the only one built for them. The Subaru WRX STi and the Mitsubishi Lancer Evolution VIII
  get their three trunk layouts, which their long model names had hidden from the shop ([#69]).
- Options > Controls has a **Stick Dead Zone** setting for steering with the
  analog stick, for worn or loose PSP sticks that rest off-centre. Default keeps
  the current feel; **PS2 (16%)** uses the dead zone of the PS2 version with a
  DualShock 2, and the other steps go from 0% to 40%. Outside the dead zone the
  stick is stretched back over its full travel, as in the original, so steering
  still starts gently and reaches full lock. The d-pad is unchanged ([#123]).
- A fourth **Control Type** puts the handbrake on R and nitrous on L, as on the
  PS2's default layout; Control Type 1 stays the default ([#123]).
- Options > Video > Widescreen now does something: On (the default) keeps the
  console's widescreen layout, with the menus in the middle of the screen and the
  HUD out at its edges; Off stretches the menus across the whole screen, as in
  v0.2.5 and earlier. The choice applies at once and is saved ([#119]).

### Changed

- The "game stopped responding" screen now waits 15 seconds instead of 2, so a long load no
  longer brings it up: it stays for a game that has really stopped. Pauses of 2 seconds or more
  are still counted, on the debug overlay (`P1:4s`: one pause, the longest 4 s) and in the bug
  mark (L+R+SELECT).
- Menus, pause screens and prompts now use the console's Widescreen layout, as on
  the PS2 with Widescreen switched on: every screen keeps its original proportions
  in the middle of the PSP's wide display, so car logos, icons, the stat bars and
  the panel frames are no longer stretched sideways, and the garage's stats no longer
  run over the turntable. The EA Trax song card sits inside the menu frame, and the
  event and shop prompts no longer show an extra highlight between Accept and
  Decline ([#119]).
- The debug overlay's top line now shows how the city is streaming in, next to the version:
  `Q` the pieces of the city waiting to load, `C` the nearby blocks still shown in their
  plainer far-away version, `H` the blocks in view with nothing loaded yet, then how long one
  read from your Memory Stick took over the last second and how fast it read. If Bayview
  looks low-detail after a loading screen, a photo with this line visible tells us whether
  the card is slow or the game is behind ([#65]).

### Fixed

- Bayview Bridge drags can always be finished. The right-hand lanes now follow the side road at
  the fork, under the bridge and back, as in the original, for you and for your rivals. Before, the
  car in those lanes ran into the divider and got stuck on the road below, which could stop the
  career. When your lane ends, the car also moves to the nearest lane that is still there, as in
  the original, so a lane ending right at a train or a barrier is still yours to leave in time.

- The GPS arrow stays on your road: on ramps and overpasses it no longer dives toward the street
  below, it keeps its way when you drive back along a road, and a route to a race now leads you to
  the start line, ending on the race's own street.
- The rain caught in your headlights is far more see-through.
- Rachel holds her calls until you are back on the Bayview streets, as in the original: her
  lines no longer start at the finish line or over the results. The career save now runs in
  the background as you cross the line, instead of freezing the race right there ([#146]).
- Headlights in the garage and shops are bright again, as in the console versions, with no striped
  texture over the lens. In a game generated from the PS2 disc, the reflections on every car in those
  screens are also the right way up now.
- Street racers roll up riced out again, as in the original: every random rival is dressed
  for the upgrades its performance reached, with body kits, hoods, spoilers, roof scoops,
  exhausts, mirrors, custom lights, window tint, aftermarket rims and their paint, neon,
  Gloss to Pearlescent paint jobs and up to three vinyl layers. The better tuned a rival's
  car, the wilder its look, so Bayview's grids get louder as your career goes on. Caleb
  and his crew keep their own cars. On the PSP-1000 the rivals keep their stock bodies but
  wear their paint jobs and neon ([#71]).
- The Car Specialties Shop's neon and trunk audio now charge the price they show ([#54]).
- Engine Accents now show. With the level 2 or 3 Engine, ECU and Turbo, the garage shows the
  upgraded engine under the hood, as the original swaps it in, and its hoses wear the Engine
  Accents colour you bought in the Graphics Shop; before, the colour was saved but the stock
  engine bay stayed on screen ([#66]).
- Browsing Hydraulics in the Car Specialties Shop now shows them off as the original does:
  LVL 1 and LVL 2 pump the nose and the tail up and down, and LVL 3 bounces the car hard
  enough to lift its wheels off the turntable. The car settles back when you leave the
  category and is at rest when you drive off. The category also shows its own icon, and the shop's marble floor
  no longer turns black ([#70]).
- The EA TRAX song card fits the song again, as on the PS2: songs with short names, like
  Chingy's "I Do" or Terror Squad's "Lean Back", get the short card, mid-length ones like
  Xzibit's "LAX" the middle one, and only the longest names, like Riders on the Storm, the
  full card. Before, every song used the long card ([#118]).
- The Cingular SMS system works like the PS2's. The HUD's envelope no longer shows an
  unread count (the "x9" that did not go down as you read); a new message's envelope flashes
  in its colour, yellow for Rachel's, blue for the shops' news, pale green for special
  events, green for tips, and asks for SELECT. With a single unread message, SELECT opens it
  straight away. The mailbox has its five boxes on L1/R1, Inbox, Game Tips, Special Events,
  Rachel and Unlocks, with the bar at the top following them; each message is listed as
  "Subject: ..." beside its coloured envelope, open once read, and Square deletes one after
  a Yes/No question. Read messages leave the Inbox for their own box once you are back on
  the street ([#122]).
- Pausing while driving around Bayview now hides the minimap, speedometer, Bank and
  the other HUD pieces, as the race pause already did, leaving only the pause menu on
  screen ([#116]).
- Yes/No and OK/Cancel questions, such as Transmission, Quit to Main Menu, Restart
  and buying a part, use the original dialog box: dimmed background, grey message
  panel and rounded buttons, centred on screen ([#117]).
- Knocked-over crash barrels and other roadside props now collide with each other, with the
  props still standing and with the walls. Hit the barrel group in front of a divider and the
  barrels pile up and roll away instead of sliding into the divider, sinking into one another
  or hanging in mid-air; a barrel thrown high falls back to the street ([#96]).
- The turbo gauge reads as in the original game when you back up. With your foot down in
  reverse the boost now builds with the revs instead of sinking into vacuum, and it drops back
  to idle when you lift off ([#101]).
- Your car's wheels roll during Drift replays again, as in every other replay,
  instead of standing still for the whole replay ([#129]).
- Improved lane keeping after drag-race finishes. The post-race driver now checks for
  parked rivals and traffic ahead, and uses a clear lane when the road allows it ([#94]).
- The new career's airport intro ends as in the original game. On "Well, welcome to Bayview",
  the last shot zooms in on Rachel's 350Z, comes to a stop and holds the picture for half a
  second before you take the wheel; before, the zoom kept going until the camera ran into the
  car ([#130]).
- POWER SLIDE and DRAFTING now show their points only once they count, as in the original game.
  Before, a short slide flashed a growing "+20" that then disappeared without filling your
  nitrous: a slide pays only after it builds up 50 points (over 40 mph, sideways, all four wheels
  down), and the original hides it until then. Every bonus you see on screen now goes into your
  nitrous, 1% of a tank for every 15 points. In free roam the game shows no bonus words, as on
  the PS2, but the slides that make the grade still top up your nitrous ([#132]).
- Street X in the Parkade puts up all of its own barriers again. Parkade Tracks 1 to 4 (and two
  of the Industrial Park tracks) share many barrier spots, and each race lost the barriers it
  shared with another, up to half of them: gaps between the pillars and missing stretches of the
  yellow and black wall. Rivals coming up the Parkade ramps no longer drop through the floor and
  vanish under the track ([#127]).
- Wet streets only mirror the city on the surfaces the original game makes reflective,
  and only from above. Overpass decks over your head, tunnel ceilings, walls and kerbs
  that share the road's asphalt stay dry, so driving under an overpass at night no
  longer shows the world reflected over your head ([#113]).
- Street lights on the distant hills and the lit windows of the far skyline glow as
  light again, instead of showing up as black boxes on the mountains ([#115]).
- The distant skyline across the bay fades into the night rain's haze, as the rest of
  the city does, instead of standing out as dark cut-outs against the grey sky ([#105]).
- On the PSP-1000 memory profile, the skyline across the bay now loads in free roam
  and the career when there is room for it, so from the shore the island has its
  ground again. As in the original, it is the first thing let go when the city
  needs the memory, and what stands on it goes with it: no more palm trees
  floating over the water ([#105]).
- The Rearview Mirror option in the Gameplay settings now works. As on the PS2, the mirror sits
  at the top of the screen in the Bumper and Hood cameras and shows the road and the cars behind
  you; it stays hidden in the chase cameras and while you look back. To keep the race smooth on
  the PSP, the mirror refreshes up to 15 times a second (less often on the busiest streets) and
  shows the buildings up to about 64 m behind you (the cars much farther), where the PS2 shows
  more of the skyline. The Hood camera also got lighter: the parts of your car it cannot see are
  no longer drawn ([#131]).
- On the PSP-1000 the streets no longer freeze for 8 seconds at a time, again and again, when
  the city runs out of memory: the game now makes room for the road ahead instead of waiting
  for it. When the game does stop responding, a panel now names what it is waiting for; please
  send a photo of it with your report ([#44]).
- The Underground 2 logo at the top of the Main Menu and The Garage now lines up with the
  left edge of the menu bar under it, as on the PS2, instead of sitting about 20 pixels in
  from it. The small white dot on that bar is the menu's position marker: it sits at the
  left end on Career and moves along the bar as you pick the next option, as in the
  original; with four options on the PSP it takes longer steps than on the PS2 ([#133]).
- Outrun rivals in free roam now drive as real cars whenever they are near you, as in the
  original game, instead of gliding along their route until something hits them. Within about
  60 m they steer, brake for corners, weave round the traffic and back off when stuck with the
  same driver the race opponents use, and take bumps from you, the traffic and the walls like
  any other car. They no longer treat you as an obstacle to dodge while they pace you, so they
  hold your speed beside you and the challenge comes up again. Further away they keep cruising
  along their route ([#72], [#74]).
- Menus stop at their first and last option, as in the original game: pressing Right on Options
  in the Main Menu no longer jumps back to Career, and the same goes for every menu and car list.
  Turning the car with the analog stick now turns its turntable with it, stops the moment you let
  go instead of sliding on, and pushing the stick up or down raises or lowers the camera, as the
  consoles' right stick does. The Circle help lists the stick's Rotate Car again. In the Car
  Lot, the garage's Car Select and the Quick Race car select, the white dot on the bar above the
  cars now moves to the car you are on instead of staying put near the right end ([#29]).
- Steam rises again from the manhole on the left of the street behind the menus, drifting up
  beside your car as in the original. In the menus' icon bars the left arrow is hidden on the
  first option and the right arrow on the last, as in the original, so no arrow points at an
  empty slot ([#128]).
- The minimap's map now fills its whole round frame, as on the PS2, GameCube and PC. Before,
  a thick black ring sat between the map and the grey outline, and the map showed a little
  less of the streets around you ([#84]).
- The exhaust tips now follow the rear bumper you fit in the body shop, as in the original
  game: each bumper and wide body kit puts the tips in its own outlets, with as many tips as it
  has outlets. Before, they stayed in the stock bumper's spot under every kit, hidden inside the
  new bumper or out of line with its outlets. The stock Focus, 240SX, Golf, RSX and Skyline also
  lose a second tip, borrowed from another kit's bumper, that sat next to their own ([#51]).
- Freeways and raised roads over a street: fewer invisible bumps at the edge of the deck. Where
  the road surface stops just short of the barrier, the game's collision map only knew the
  street below there, so a car up on the deck could catch the street's own wall, 12 m down, in
  front of the barrier it saw, and stop dead while scraping along it. There the car now meets
  the barrier at its own height, as in the original game. The generator converts the city's
  walls again ([#75]).
- A wide body kit now takes the place of the bumpers and side skirts, as in the original game:
  the front and rear bumpers and skirts you bought no longer poke through the kit's own shell.
  They stay in your garage and come back if you take the kit off ([#137]).
- On the PSP-1000, the Event Results screen no longer shows a stray "45 sec" timer and a
  "WWWWWWWWWWWW DISCONNECTED" line over Race Stats from your second race on. Those leftovers
  of the online mode now stay hidden after every race, not just the first one ([#134]).
- Traffic merging onto a bridge stays on the road. Where a street joins a bridge on a ramp,
  the traffic cars dipped for half a second into the grass bank under the deck, a few metres
  below the road, and popped back up onto the bridge. The same happened on two other ramps of
  the city, where the traffic briefly dropped to the street under the ramp. Traffic now climbs
  these ramps on the road surface, as racers do ([#138]).
- Opening the doors in the Car Specialties Shop shows them as the original does: each door
  swings open with its inner panel and its door decals, the side mirror rides along with the
  door instead of floating where it was, and the door frame shows in the opening. Closed, the
  doors look as before ([#139]).
- Accepting a photo shoot or a unique part's challenge now turns the GPS on to its destination
  every time, as in the original, and a star picked on the World Map gets its route too.
  The GPS used to look for the photographer's road at your car's height, so when the shoot
  waited high on a hillside road or down under a freeway, far above or below the star, it found
  none and stayed off, by itself and from the map. 11 of the 28 timed events did that, the
  first of them in the second stage. The generator now stores the height of every star and
  destination; please regenerate your game data with this version's generator. With older data
  the GPS still finds the road, at whatever height it is ([#140]).
- The hazard lamp on the ROAD CLOSED barrier behind the menus is orange and blinks again, as in
  the original, instead of glowing a steady yellow ([#141]).
- The World Map navigates as in the original. L and R switch between the Full Map and the areas
  of Bayview you have opened so far (City Core, Beacon Hill, Jackson Heights, Coal Harbor East
  and Coal Harbor West), with the area's name over the map. On a row, Left and Right step
  through its places on the map, top to bottom, under the pulsing blue marker, so you can pick
  any shop, race or star of that kind instead of always the nearest; X asks "Are you sure you
  want to engage the GPS system?" and Yes closes the map with the route on. With the GPS already
  on, X turns it off first. During a photo shoot's or a unique part's countdown the map shows
  only its destination's star, and the challenge's own route stays as it is. The white squares
  on the map's list are gone too: empty rows are plain and each kind shows its own icon ([#143]).
- Leaving a shop quickly no longer freezes and switches off the PSP. On your second exit in a
  row from Car Specialties (or any city shop), the camera kept the first exit's position at the
  door and landed exactly on your car. That turned into a math error that stops a real PSP
  outright, without even the "game stopped responding" screen ([#103], [#108]).
- A math slip anywhere in the game can no longer switch off the PSP. The PSP's processor
  stops the whole console on a division by zero, where the GameCube and the PS2 simply carry
  on; the game now carries on too, and counts each case on the debug overlay and in the bug
  mark, so we can still fix them ([#103], [#108]).
- The "game stopped responding" screen no longer flashes up while the game starts from the
  memory stick: the start's loading is not a freeze ([#103]).
- Leaving a shop now shows the loading screen while the street loads, as the original does,
  instead of holding the shop's last frame. On the PSP-1000 that frozen frame lasted long
  enough to bring up the "game stopped responding" screen at every shop exit ([#103]).
- Rachel's 350Z now sounds like her tuned car, as in the original: it plays the level 2
  engine, with its own exhaust note and its own shift sounds, instead of a stock 350Z's.
  On every car, the engine note now follows the parts you fit the way the original picks it:
  the Performance Exhaust, the Cat Back Exhaust System and Blueprint the Block choose the
  engine sound, and the transmission parts its shift sounds, even before the whole package
  is installed ([#88], [#142]).
- The shops now list only the parts you can buy, as in the original game: locked bumpers, skirts,
  spoilers, hoods, lights, mirrors, exhaust tips, wide body kits, rims and vinyls stay out of the
  list until your career opens them. A rim brand or vinyl group with nothing on offer yet shows
  as locked ([#137]).
- SPRAY SHOW is back: hit the nitrous with your foot off the gas, or under 5 mph, and the purge
  earns 100 style points once a race, a free 6.7% of a tank, as on the PS2 ([#132]).
- Upshifts no longer leave the engine note hanging: after the short wobble that follows a
  shift into second, third or fourth, the pitch used to stay put and then jump back up to the
  revs, about a second after the shift. It now rises with the revs straight away, as on the
  PS2 ([#142]).

## [0.2.6] - 2026-11-04 — Rush Hour at the Rail Yard

EA Trax: *Rush Hour*, Christopher Lawrence ([official channel](https://www.youtube.com/djcltv)).

The rail yard's drags are yours to steer again, finished racers finally hit the brakes, Rachel's
magazine shoots wait for you to stop and say yes, and her 350Z rolls out with the aero kit it
always had.

A new game executable and new converted game data: update your 0.2.0 to 0.2.5 output folder
with the 0.2.6 generator (same ISO) or generate into a new folder, and install the complete
result. Updating from 0.2.5 converts 71 of the 81 steps again, so it takes nearly as long as a
complete generation.

### Fixed

- The body shop's parts now come in the original game's order, from the ones you can buy
  early in your career up to the ones that unlock last. Before, bumpers, side skirts, hoods,
  spoilers, lights, roof scoops and exhaust tips were listed by their model number, so a
  level 3 kit such as Wolfpack sat right after Snyper and Ace, ahead of Rohan and Orion. The
  parts already on your cars stay as they are ([#77]).
- Speedometer Units now switches every distance in the game, as in the original, not only the
  speedometer. With KM/H chosen, the gap to your rival in an outrun reads in meters, and you
  win it 300 m ahead; race lengths on the Quick Race track list, the career's event dialog and
  the World Map read in km; and the dyno and the performance parts show torque in Nm and power
  in kW. Each unit uses your language's own word ("Metros", "Mètres"...). With MPH nothing
  changes: feet, miles, ft-lbs and bhp. On a new memory stick, the game starts in KM/H when it
  plays in French, German, Italian, Spanish or Dutch, as the original does ([#79]).
- Menu sounds stay clear of the street's reverb, preventing delayed echoes
  while navigating the pause menu ([#109]).

- Accelerator and brake controls no longer remain blocked after saving a profile
  and entering Career while a button is held ([#100]).

- Rear light lenses keep their original transparent artwork and are no longer
  treated as headlights in garage previews ([#108]).

- The Civic's trunk lid uses its original hinge and rotation keys, correcting
  its position when previewing trunk accessories ([#108]).

- Garage preview doors, hood and trunk close when returning to driving, including
  after leaving the parts menu quickly. The Hydraulics category displays its own
  icon in the customization carousel ([#108]).
- The speedometer's unit label now follows changes to Speedometer Units while
  driving, so selecting KM/H no longer leaves MPH beside the converted speed
  ([#104]).
- GPS guidance keeps following your road when streets overlap at different heights,
  instead of switching to the road above or below ([#106]).

- The Save, Start New Career and Jump to Garage menu labels, and the career
  summary below the car, use the selected language's original disc text ([#99]).

- Special-event stars and active photo-shoot destinations appear on the World Map.
  The minimap keeps the selected star visible while GPS guidance is active ([#97]).

- Adjusted the quiet-sound filter for player contacts with breakable objects, including
  the green house's glass doors. Glass volume now follows the original PS2 collision mix;
  confirmation of the reported Corolla/Career case is pending ([#98]).
- Drag: after the finish, your car rechecks its path against stopped rivals and
  nearby traffic, using the original lane-change restrictions before choosing
  another lane instead of turning toward the side of the road ([#94]).
- Race participants brake to a stop after finishing instead of continuing around the course.
  Finished rivals stay stopped while you complete your race. After a city race, choosing
  Explore returns your car to the race line instead of leaving it wherever it rolled to
  during the results ([#92]).
- The driver silhouette uses the cabin's shading instead of standing out as a dark cutout
  through the windows, and is hidden when viewing the car in menus ([#93]).
- Sprint starts with two rows of cars keep the positions shown in the intro,
  instead of moving the rear cars into the spectators during the countdown ([#91]).
- Drift races use the original HUD. The standings show your own total beside the
  rivals' totals and alternate with the drivers' names. A 30-second Hurry countdown
  starts when the first rival finishes and ends the race when it expires ([#90]).
- Pressing the accelerator during the garage exit animation no longer launches the car
  into the street at extreme speed; it accelerates normally after the skip ([#95]).
- Special events, such as Rachel's Magazine Cover Opportunity, no longer start on their own as
  you drive by. Stop at the event's marker, now the yellow special-event icon as in the original
  game, and press Up to read her message and accept or decline it ([#124]).
- Reaching the photographer stops the special event's clock, as in the original game, and the
  event now stays on if you drive past him: turn back, stop at his marker and press Up for the
  photo shoot. The clock now sits where your Bank cash is shown, clear of the GPS arrow ([#125]).
- While a special event is on, its destination is the only place on the street, the minimap
  and the World Map, as in the original game: races, outruns, shops, tips and cash pickups wait until
  the photo is taken or the event runs out of time ([#126]).
- Sprints now register the finish line after you leave the course and join it further
  along, for example through a side street in the Beacon Hill sprint. Before, the race lost
  track of you until you drove back to the spot where you left it: the progress counter
  stopped, the wrong-way sign kept flashing on the right road, and crossing the line did
  nothing. Now the race finds you again when you rejoin the course, using the original
  game's rule: a short detour counts, but a cut that skips much more road than you drive is
  still not followed ([#85]).

- On a new career, once Rachel calls, the minimap shows the prologue's Circuit and Sprint
  while you drive her 350Z, as in the original game, instead of the Car Lot alone. The secret
  circuit in El Norte now stays off the minimap and the World Map until you find it, and until
  you pick your own car the World Map lists only Circuit, Sprint and Car Lot ([#111]).

- The Body Shop's Carbon Fiber menu now sells only the carbon trunk and the carbon body kit,
  as in the original game, and they open in stage 5 (after 8 and 14 race wins) instead of
  being on sale from the start. The carbon doors and the carbon hood of that menu, which the
  original never sold there, are gone; if you already fitted one, it stays listed until you
  take it off ([#112]).

- You can now engage races, shops and your garage while driving through their markers,
  at any speed, as on the PS2: press Up while the event icon shows. Before, the car had to
  be nearly stopped, so the icon vanished as soon as it rolled ([#121]).

- Bayview's street chimes are back, from the original sound bank: the event icon's chime
  when you drive into a race, shop or garage marker, the new-message chime when an "i" tip
  sends you an SMS, the bank cash pickup sound, and the chime of the messages that open on
  their own. As in the original, only the career's first tip opens its SMS by itself; the
  other "i" tips go to your mailbox, with the envelope on the HUD. The menus now use the
  original's sound for each button too: up, down, left, right, accept, back and Start each
  have their own click, where before most of them shared the wrong one ([#120]).

- Drag races in the rail yard (Coastal Express, Switching Yard and Central Station) play like
  the original. Your car stays in its lane until you change it, so dodging the trains is up to you
  again, with no more lane changes you did not ask for. A tap of left or right moves exactly one
  lane. Holding the button only goes as far as the open lanes allow, and the car never cuts across
  a wall or heads for a lane a train has closed. The yard's fences, crates, barrels and signs fly
  aside when you hit them instead of letting you drive through. Traffic only shows up where the
  original puts it, in the second half of the yard, never over the first half of the strip ([#110]).

- Browsing parts and paints in Customize Car no longer drags the frame rate down to 9 fps.
  Each step through a list rebuilt the whole car from the Memory Stick. Now the car on show
  keeps what it already has loaded and reads only the new part, and while you hold the D-pad
  to scroll, the car updates as soon as you stop on a part ([#114]).


- After a closed-course career race, Return to Explore Mode restores your position
  and direction on the city street. Race transitions now stop safely if unloading
  or loading cannot complete, instead of continuing into an invalid world ([#92]).

- Rachel's 350Z now carries the aero kit of its preset, as in the original game: more downforce,
  so it turns harder in fast corners, closer to the PS2 at 110 to 140 km/h (70 to 90 mph) ([#45]).
- Pressing the accelerator while reversing now applies the brakes before driving
  forward. Holding the handbrake and accelerator together no longer cuts drive
  power ([#87]).
- Performance parts now give the power they give in the original game. Engine, ECU and turbo
  packages used to add only a sliver of torque (the turbo's boost never reached the wheels), and
  the ECU's higher revs and the transmission's own gearbox never made it into the car. Now each
  package builds the engine and gearbox the way the console versions do, for your car and for
  the rivals matched to it. Rachel's 350Z, flat out down Airport Road, now gets from 70 to
  166 km/h (45 to 103 mph) in 6.6 s, against 150 km/h (93 mph) before and 176 km/h (109 mph) on
  the PS2, and shifts later and quicker. In her car the rev counter now follows her preset
  engine, not a stock 350Z's ([#88]).
- Glancing off a wall feels like the original again. Brush a barrier at a shallow angle, on a
  straight or round a bend like the freeway tunnels', and the car now slides along it, losing a
  little speed, instead of being shoved square off the wall or stopped dead. Three things added
  up: where the road ends at a barrier's foot (raised tunnels, viaducts), the collision map
  stepped out in front of the barrier in one-metre blocks, and the corner of a block met head on
  counted as a crash; a car leaning on a wall lost 1.5% of its speed every frame it touched it,
  a quarter of its speed in a quarter of a second; and a touch that wasn't a crash still took
  the steering away for a second. On the PS2's own walls the slide now matches the original
  within a few mph ([#83]).
- Car Specialties and the other shops: your car keeps its paint while you try parts on it. On a
  PSP-1000, trying some headlights (EYELIDS on the Civic) could turn its metallic blue a lighter
  blue and show the stock lights, then back with the next part: when the console had no room
  for the car with that part, the game fell back to the stock car and drew it without your
  paint's finish. Now that car keeps your paint, vinyls and window tint, and the shop tells you
  there is not enough memory to show the parts on it ([#82]).
- The startup movies keep their original 4:3 picture: the EA GAMES "Challenge Everything" logo
  now shows whole, with the "EA GAMES is an ELECTRONIC ARTS brand" line under it, instead of
  zoomed in with its top and bottom cut off. The 4:3 movies (the logos, the opening warning and
  the story scenes with Rachel) play at their own size with black sides, as the PC version
  shows them; the widescreen attract movie still fills the width, as only its own black bars
  are left out. Skipping a movie with START works as before ([#89]).
- The title screen's dark band now comes in with "Press START button", as on the PS2. Before,
  the band sat empty under the logo from the first moment, during the boot's loading too; now
  the space stays clear until the prompt fades in, and the band fades in with it ([#89]).

## [0.2.5] - 2026-10-31 — Crashing Foreign Cars, Fluently

EA Trax: *Crashing Foreign Cars*, Helmet ([Spotify](https://open.spotify.com/artist/0qB0cTENhSUc0feov5qbg0)).

The outrun crews finally learn that Bayview's traffic is solid, the freeway stops hiding a wall
that belongs to the street below, every race gets its chequered lines back, and Rachel texts you
in your own language.

A new game executable and new converted game data: update your 0.2.0 to 0.2.4 output folder
with the 0.2.5 generator (same ISO) or generate into a new folder, and install the complete
result.

### Fixed

- Generator: a game made from the PS2 disc on Windows passes its final check again. The racing
  line through a few shortcuts is smoothed by a calculation that lands a little differently on
  each kind of processor, so one shortcut came out two points shorter than on the developers'
  Mac, and the check stopped the whole folder with "NOT verified" (`pack.n2pk`
  different) although the game itself was fine. The check now confirms that every shortcut is
  the same one, with the same signs, and lets its smoothed line differ by a point or two ([#86]).
- The street racers who challenge you to an outrun in free roam drive like cars again, not like
  ghosts on rails. Before, a rival rode its way across Bayview ignoring everything in it: it
  could run into a civilian car, carry it along merged into its own body and take both of them
  into a wall, slide through walls and the other rival, stop dead whenever you stopped, and
  sometimes spin round on the spot at a dead end and drive off the wrong way. Now it goes round
  a slower car when the road has room, or slows down behind it; when something does hit it near
  you (a traffic car, a wall or your own bumper) it takes the knock like any other car before
  getting back on its way; it keeps cruising at 60 mph or more beside you, as in the original
  game, instead of parking next to you; and it steers clear of dead-end streets ([#72], [#74]).
- Every race now has its chequered start and finish lines painted across the road, as in
  the original game. Run a course the other way in Quick Race and you get that way's own
  lines ([#64]).
- Rachel no longer walks you through every shop again each time you resume your career. Your
  save now remembers when she last talked about each shop screen, as in the original game: she
  explains it once, and only brings it up again after an hour or so of play. A save from an
  earlier version hears each shop's line one last time ([#68]).
- Paint in the Graphics Shop now lists every part the original game lets you paint: Base Paint,
  Spoiler, Roof Scoop, Mirrors, Rims, Spinners, Brakes, Engine Accents and Muffler Tip. The roof
  scoop and the mirrors take the body's Gloss, Metallic and Pearlescent paints; the spinners,
  engine accents and muffler tips have their own colours, and each one counts toward your Visual
  Rating. A part you can't paint yet stays on the list and tells you why when you pick it, as in
  the original: stock parts need an aftermarket part first, carbon fibre and aluminium pieces
  can't be painted, spinner colours need Spinners on the car, and engine accents need level 3
  Engine, ECU and Turbo upgrades. Engine accent colours are kept on your car, but the engine bay
  doesn't show them yet. Your saved cars keep their paint ([#66]).
- No more invisible wall at the edge of a freeway that runs over a street. Where the freeway's
  barrier and the wall of the street 14 m below passed through the same square metre of the
  city's collision map, the two were merged into one block, and a car on the freeway could hit
  the street's wall up to a metre short of the barrier it saw: it stopped dead in the lane
  instead of scraping along. Each level now keeps its own walls. The generator converts the
  city's walls again ([#75]).
- Playing in Spanish, French, German, Italian or Dutch, the button hints no longer slip back
  into English: "Back" in the pause menu and in Pause Options is now "Atrás" in Spanish, and
  the World Map's Full Map, Hide on World Map, Activate GPS and Back follow your language too,
  all with the original game's own words ([#76]).
- Rachel's texts now reach your phone in your language. The whole SMS section was in English
  whatever the PSP's language: the From and Subject lines, every message, the magazine and
  unique parts news, the mailbox list and its Go to Mailboxes and Return to Gameplay hints. They
  now use the original game's translations, the magazine's name filled in as the original does
  ([#78]).
- The race offer you get when you drive into a race marker now reads as in the original
  game, in your language: the text comes from one of the racers, the subject names the
  kind of race (Sponsored Sprint, URL...), and the message is the trash talk the original
  picks for that kind of race, or the prologue racers' own lines when Rachel's 350Z is
  still the car you drive ([#80]).

## [0.2.4] - 2026-10-31 — Give It All to Bayview

EA Trax: *Give it All*, Rise Against ([official channel](https://www.youtube.com/user/RiseAgainst)).

Fast, loud and in a hurry, like a release that ships everything that was ready: your garage stops
pretending to be a dealership, your own builds roll into Quick Race, the sponsors get their real
contract screen back, the "i" markers finally pay, and Xbox players can verify their games again.

A new game executable and new converted game data: update your 0.2.0 to 0.2.3 output folder
with the 0.2.4 generator (same ISO) or generate into a new folder, and install the complete
result. Players of the Xbox disc: this generator also fixes the final check that failed every
Xbox generation in 0.2.3, so updating an Xbox folder made by 0.2.2 or 0.2.3 now works.

### Added

- If the game stops responding for 2 seconds outside a loading screen, it now shows a panel
  with what it was waiting for. Please take a photo of it for your report: it tells us where
  the game got stuck ([#44]).

### Fixed

- Generator: a game made from the Xbox disc passes its final check again. In 0.2.3 the
  reference the generator checks against had been built with the PS2 controller icons
  (Cross, Circle, L, R, START) in the menus, which only the developers' machine had, so a
  complete Xbox generation, new or updated from 0.2.2, ended with "NOT verified" (`parts.n2ui`
  and `pack.n2pk` different) although the game itself was fine. Your prompts keep the icons
  drawn for this port, and an Xbox folder made by 0.2.3 is now recognized as such when you
  update it.
- Your garage is a garage again, not a dealership. In the career, its menu no longer lets you
  buy cars, parts, paint or performance upgrades: as in the original game, those are sold at
  the Car Lot and at Bayview's body, performance, graphics and car specialties shops, so you
  have to drive out and find them. The garage keeps Resume Career, Save and Main Menu, and
  now offers Car Select, to switch between the cars you already own for free, and Performance
  Tuning / Dyno, to tune the parts already fitted ([#67]).
- Quick Race: the cars you build in Customize Car are now in the car list, ready to race, as in
  the original game. All Cars shows the stock cars followed by your My Cars, and the list opens
  on the car you last customized or raced, so its paint, parts and performance go into the race
  with it. Before, All Cars held only the stock cars and your tuned ride sat behind the My Cars
  tab, so picking it from the list put you in a stock car. L and R switch between All Cars,
  Stock Cars and My Cars, in the original's order ([#61]).
- Sponsorships: the screen where you sign a sponsor at the start of a stage now looks and works
  like the original. Left and Right flip from one sponsor to the next, with its name in the bar
  and its logo on the left; the contract terms fill their own panel (Up and Down scroll them),
  and the signing bonus, each URL victory, the sponsor race purse and the sponsor's races sit
  in their boxes on the right. Before, the sponsors were a vertical list with the details
  written over the panels in the wrong places ([#63]).
- Dawn no longer turns the whole city pink. The red sunrise that suits the
  airport now follows each neighbourhood's own morning light: on the Resort
  Loop's grid the sky, the asphalt and the silver cars keep the grey dawn they
  have on the PS2.
- Rachel's crew calls at the start of the prologue now come again each time you resume the
  career while you're still in her 350Z, as in the original game, and no longer reach you once
  you've driven off the Car Lot in your own ride. The tips about races in other neighbourhoods
  work as in the original again: cross into another neighbourhood at least 5 minutes after the
  last tip, and a friend tells you where one of the hidden races is waiting ([#57]).
- The World Map in the pause now shows each place in its own colour, matching the minimap and
  the original game: the Circuit races in violet and your garage in purple, as on Rachel's first
  drive in the 350Z. Before, most rows borrowed another kind's icon, so the garage came up yellow,
  the Circuit races orange, and Drag, Street X, U.R.L. and the shops traded colours too ([#53]).
- The "i" info markers on the street now pay out, as in the original game: the first time you
  drive through one, its message from Rachel comes with cash in your bank, $25 for most of them
  and $50 for a few. Before, the message came but the money never did. Each marker pays once; the
  ones you already drove through in an earlier version keep their message but don't pay again
  ([#62]).

## [0.2.3] - 2026-10-31 — Rocket Ride

A new game executable and new converted game data: generate into a new, empty folder with the
0.2.3 generator and install the complete result (updating a 0.2.2 folder fails its final check in
this release; the generator then keeps the old folder as it was). The cars and their rims, brakes and mirrors, the neon underglow, the shops'
Visual Rating, the city, the tracks and their walls are converted again; copying only the
executable is not enough, and the 0.2.2 executable cannot read the new cars and rims.

### Added

- Customization: the Visual Rating meter is back at the right of the shop screens, as in the
  original game: the stars of the car as you browse, with two decimals, and a bar that fills
  toward the next star. It turns green when the part, paint, rims, vinyl or decal you are
  looking at would raise your rating and orange when it would lower it, so you can see what
  will get you onto a magazine cover before you pay. It shows in the parts, paint, rims,
  spinners, vinyls and decals browsers, in the career's shops and in Customize Car ([#58]).

### Changed

- Underglow: the glow your neon throws on the asphalt is now each car's own light pattern
  from the original game, laid on the road under the car the way the console versions lay
  it: a bright arc under the front bumper, a line along each skirt and one under the rear,
  following the street's slopes and crowns. It fades as the car leaves the ground over a
  jump and is a little stronger right under the bumper than before. The tubes themselves
  are unchanged ([#47]).

### Fixed

- No more invisible bumps along walls and highway barriers: where one stretch of a wall ended
  exactly on the edge of the game's collision grid, a 1 m stub of invisible wall stuck out into
  the road. Along the diagonal highway walls there was one every metre, so the car rode on
  their tips more than half a metre from the wall you could see, bumping as it went. Wall rides follow
  the real wall again, as in the original game ([#32]).
- The matte black trim on your car no longer catches a bright white glint on the street. Since
  the trim started using the car's own skin art in 0.2.0, the strip across the 206's rear bumper
  and other matte parts facing the sky shone like chrome under the streetlights; they stay dark
  now, as on the PS2 ([#21]).
- Your crew no longer phones you as Rachel once her 350Z is back in her hands. The two calls
  that open with "Yo, Rachel!" and "Hey Rachel, what up girl?" belong to the prologue, while
  you cruise Bayview in her car: they now come 15 and 40 seconds into that first free roam, as
  in the original game, and never after you've picked your own ride. Before, they kept coming
  in every session later in the career. The tips about races in other neighbourhoods also no
  longer pick the Fort Union call meant for Rachel. And as in the original, the prologue's
  races only show up on the map once that first call comes in, and they all close once the
  last of them is run, won or not, leaving the Car Lot as the next stop ([#57]).
- Car Specialties: when the trunk opens for Trunk Audio or Trunk Neon, everything mounted on
  the lid now lifts with it, as in the original game: the spoiler, the tail light pieces built
  into the lid and, on cars such as the Civic, the 206 and the Focus, the license plate. The
  lid's inner panel goes up too, so the trunk's interior and its audio layout show instead of
  a dark panel left behind, and on hatchbacks a rear window decal rises with the hatch ([#42]).
- Free roam: the rivals cruising the city, the cars you can challenge to an outrun, now sit on
  the road on slopes and banked corners, tilted with it like the rest of the traffic. Before,
  they stayed level and seemed to float along the road at an angle ([#46]).
- The skid sound no longer loops over the movie when you first pull into The Garage to hand
  Rachel's 350Z back. Before any movie the street goes quiet (tyres, wind, traffic, turbo, the
  plane overhead), as in the original game; before, whatever the car was doing on the last frame
  kept sounding until the movie ended ([#41]).
- Drag: lane changes are quicker to settle and smoother, as in the original game. The car heads
  for the new lane at the original's rate and settles in it, instead of swinging a couple of
  metres past it and weaving back. A short tap moves one lane, and steering into a rival
  alongside is called off instead of shoving the rival out of its lane ([#43]).
- Nitrous flames now shoot from the exhaust every time you hit the nitrous, at any speed and
  with any car. Before, each flame was drawn a frame ahead of the car, so once you were moving
  it ended up hidden inside the bodywork and only showed when the nitrous was fired almost from
  a standstill. They also came from a fixed spot high on the rear, near the tail lights, and
  inside the rear bumper on long cars such as the Escalade. Now your car's flames come out of
  its own exhaust tips, as in the original game: one flame on cars with a single tip, and the
  tips you fit at the shop move them too. The race intros and endings show them the same way
  ([#49]).
- Underglow neon: its light now lies on the road under the car wherever you drive, on crowned
  streets, slopes and bumps and while the car leans in a turn. Before, parts of the glow sank
  under the asphalt and vanished from under the car ([#47]).
- Suspending the PSP during play no longer cuts the music: after you switch it back on, the EA
  Trax song carries on from where it was, instead of playing a second of it and starting over
  from the top ([#48]).
- Side mirrors from the Body Shop now sit as a matching pair. The right one was flipped and
  pointed back into the cabin, on every car that takes them, from the Civic to the Hummer
  ([#50]).
- Rachel's 350Z now has the parts the original game gives it: every performance package up to
  the second level, as on the PS2 and PC, not only the turbo and the nitrous. It pulls harder
  and runs faster, as in the prologue of the console versions ([#45]).
- Cars turn harder in fast corners, as in the original game, which helps with the understeer
  some of you reported. The tyres now grip more as the downforce presses the car down at speed,
  so from about 80 km/h (50 mph) the car follows the stick into a bend instead of running wide
  and asking for the handbrake: about a quarter more turn at 145 km/h (90 mph), checked against
  Rachel's 350Z on the PS2. Slow corners are unchanged ([#45], [#55]).
- Shops: the floor of the City Core Graphics Shop, by the casino, no longer glitches while your
  car drives in. With the game generated from the PS2 disc, the pale paving of the plaza outside,
  which runs on under the shop, broke through the shop's dark floor in jagged, flickering
  stripes. The shops' floors now cover it, as in the original game. The fix is in the converted
  city, so it takes effect once the game is generated again ([#60]).
- Body Shop: fitting new side mirrors now takes the car's own off. On ten cars, among them the
  Corolla, the Tiburon, the Eclipse and the Skyline, the stock mirror stayed on next to the new
  one; on the Navigator, the Escalade, the Mustang GT, the Lancer and the Impreza WRX STi the
  shop had no mirrors to sell at all. Now they all do ([#56]).
- Rims now fit the car they go on, as in the original game. The shop offers each car only the
  sizes made for its tyres (16 to 18 inches on the Corolla, 18 to 20 on the 350Z), and the rims
  keep their real size on all four wheels. Before, every car got every size, and on the Corolla
  the rear rims came out about a quarter bigger than the front ones ([#56]).
- Brake upgrades now show on the car, as in the original game. The Street, Pro and Extreme
  brakes from the Performance Shop each fit their own discs and calipers behind the front
  wheels, and Rachel's 350Z wears her Pro brakes. With upgraded brakes on, Graphics Shop >
  Paint > Brakes paints their calipers; the stock brakes keep their own look, so that option
  appears once the brakes are upgraded ([#59]).

## [0.2.2] - 2026-10-30 — Riders on the Storm

A new game executable and new converted game data: update your 0.2.0 or 0.2.1 output folder with
the 0.2.2 generator (same ISO) or generate into a new folder, and install the complete result.
The traffic routes, the cars and their lights, the menus' and shops' scenes, the rain, the
city's walls and the street's markers are converted again; copying only the executable is not
enough.

### Added

- In the menus the analog stick turns your car on its turntable, as the right stick does in the
  console versions; the car stays where you leave it, and the D-pad still moves through the
  menus ([#29]).

### Fixed

- Menus: holding a direction on the D-pad now keeps moving through the options after a short
  pause, as in the original game. The menu icons are back to the original size and shape (the
  selected one full size, its neighbours a little smaller) instead of small and squashed, the
  dot on the bar above them follows the selected option, and the thin lines at both ends of
  the icon panel are gone ([#29]).
- The turntable in the menus no longer shows a second striped rim under its own: the extra ring
  belongs only to the floor's reflection in the original game. The car on it now has its
  headlights and tail lights off, as in the original, and the EA Trax card slides in at the
  left edge of the screen instead of covering the car ([#29]).
- Every shop's door is marked on the street again, as in the original game: the shop's icon
  over a turning ring of light on the ground, with the glow that pours down the beam from the
  roof, in the shop's own colour (green at the Body Shop). Hidden shops have theirs too, and in
  the prologue only the Car Lot and, once you have your own car, The Garage show it. Standing
  right in the glow as you leave a shop, it fades away near the camera to keep the frame rate
  ([#34]).
- Performance packages now cost less than their parts bought one by one, as in the original
  game: a package with two or more parts still to fit takes 10% off, and Megalow Parts, the
  hidden shop, takes 20%. The package screen shows the discount above the Total Cost ([#35]).
- Every shop now has its own room, as in the original game: the Car Lot, the performance
  shops, the Body Shops, the Graphics shops, the Car Specialties shops and The Garage each show
  their own interior around the car, instead of the main menu's street ([#36]).
- The camera stays on the scene during the career's opening at the airport until Rachel hands
  over the 350Z, as in the original game: the change-camera and look-back buttons wait for it,
  and with the Bumper or Hood camera chosen in Options the opening's shots are no longer
  replaced by the view from the car. The same applies to the scene on the grid before a race. ([#25])
- Career: you can no longer drive away from the Car Lot in Rachel's 350Z without picking your
  first car. Backing out now keeps you in the lot with Rachel's reminder that she needs her
  car back, as in the original game, from the street's Car Lot and from The Garage alike; the
  first car's question no longer offers to trade in a car that is Rachel's ([#26]).
- Traffic on the on-ramp that climbs to the overpass near the first car lot no longer drops to the
  street under the overpass and drives across it; the cars stay on the ramp, as in the original
  game ([#27]).
- Drafting now shows while it happens: tuck in behind a rival and "DRAFTING" appears above
  the nitrous gauge with its points counting up, as in the console versions. Before, the word
  only flashed after you left the slipstream and the points never showed. Power slides, hang
  time and the other bonuses that last show the same way, and every bonus shows its points
  in a car with nitrous ([#24]).
- Pushing against a wall with the throttle held no longer brings a high-pitched buzz every two
  seconds or so. The engine sound held at its lowest revs ran past the end of its recording
  and played noise; it now keeps a steady engine note, in every car ([#28]).
- The decals on Rachel's 350Z (the HKS and Sparco on its rear quarters) and every decal from the
  Paint Shop now sit on the paint. Before, they hovered a few centimetres off the body and showed
  as dark slivers beside the rear fenders when seen from behind ([#30]).
- Wheels sit where the original game puts them, their outer face just inside the fender. The
  Civic's stood out of its arches as if on spacers, and other cars' sat too deep (the 350Z, the
  Miata, the Tiburon). Rims from the shop and wide body kits follow the same rule ([#31]).
- No more rain inside tunnels and under covered roads: as in the original game, the drops stop
  where the road is covered and start again as you drive out into the open, while a road on
  top of the tunnel still gets the rain ([#33]).
- The "i" tips, the cash pickups and the other street markers no longer float above the road:
  a marker that comes into range before its patch of street has finished loading now waits for
  the ground instead of taking your car's height at that moment ([#38]).
- The chase camera no longer slips through tall walls: back the car up against a building or a
  high concrete wall and the camera now stops short of it and rises over your car, as in the
  original game, instead of ending up inside the wall with a dark screen ([#37]).
- Car Specialties: in Custom Gauges the tachometer you are trying out is drawn whole again. Its
  scale, needle and dial no longer drift apart from the blue ring, the boost gauge sits right
  against it, and the dark backing fills the frame, as in the console versions ([#40]).
- SUVs in traffic now light both tail lights, as in the original game; before, only the left one
  glowed. One of the Peugeot 206's aftermarket tail lights had the same problem and now lights
  on both sides too ([#39]).
- A Drift no longer sits on its loading screen for good when its original handling data cannot
  be read: it starts with the previous drift handling and says so ("No drift data: previous
  handling"), as it already did when memory ran short ([#16]).

## [0.2.1] - 2026-10-30 — Generator fix for Windows

The game is unchanged: the same 0.2.0 executable and the same game data; only the generator changed.
Updating a 0.2.0 output folder with this generator (same ISO) takes seconds: no conversion
step runs again.

### Fixed

- Generator: on some Windows computers the conversion stopped before its first step, with
  `OSError: [Errno 22] Invalid argument` while writing `.tools/browser-generator.log`. That log
  is only a copy of what the page shows, so the generator now reports the problem once and
  carries on with the conversion.

## [0.2.0] - 2026-10-30 — PSP-1000 support and the first tester fixes

A new game executable and new converted game data: update your 0.1.1/0.1.2 output folder with
the 0.2.0 generator (same ISO) or generate into a new folder, and install the complete result.

### Added

- PSP-1000 support, in testing: on a console without extra memory (a PSP-1000, or a later
  model with extended memory turned off) the game picks a compact memory profile by itself.
  It has been tested on a PSP-3000 limited to the PSP-1000's memory and in an emulator set
  to the PSP-1000, not yet on a physical PSP-1000.
- The game's version on the title screen, above the debug lines, in the XMB's game
  information and in bug files (`bug-N.n2bug`).
- The debug overlay shows memory in use and the memory profile's budget next to the frame rate.

### Changed

- Drift handling with Stability Control Off follows the original game's rotation limit more closely.
- Traffic cars knocked backwards in a collision now stop instead of driving away in reverse.

### Fixed

- Stability Control On now changes the handling as in the original game, Drift included: more
  rear grip when the car slides and a cap on how fast it rotates (and slightly less tyre grip
  outside Drag and Drift). Rivals keep their own handling. ([#12])
- The car lights on the asphalt are no longer a solid white patch in PPSSPP's hardware
  renderers at higher resolutions. ([#13])
- Manual transmission from Options > Player now applies in free roam and in career races,
  not only in Quick Race; Rachel's 350Z no longer shifts by itself. ([#14])
- The car no longer gets stuck on the steep ramp around the island at Hotel Plaza, which
  behaved like an invisible wall. ([#15])
- A sponsor's events no longer disappear from the map and the city after reloading a save
  (EUROLITE Drift events, for example). The one-time freeze on the loading screen in the same
  report was not reproduced; if a load stops advancing for 40 seconds, the loading screen now
  shows a panel of technical details: please photograph it for your report. ([#16])
- The minimap returns to the city after a Street X event instead of keeping the race's map. ([#17])
- Career races are offered in the original game's trigger zones around Bayview, not at the
  start line of the course. ([#19])
- No traffic cars appear in career Street X events, as in the original game. ([#18])
- The Mazda MX-5's exhaust tip points the right way, in the garage and on the rivals' cars;
  the same rule now places every car's exhaust tips. ([#20])
- Rachel's 350Z shows its reverse-light lenses, and other car parts painted with the car's
  own skin show it. ([#21])
- The stock Civic has its rear spoiler again, as do other cars whose stock spoiler is a separate
  part, including the rivals' stock Eclipse, Impreza, Lancer, Skyline and Supra. ([#22])
- The title screen keeps quiet while *Riders on the Storm* plays: other buttons no longer make
  menu sounds, and START plays the accept sound as it opens the main menu, as in the
  original. ([#23])
- Generator: the race-line step can no longer run for hours on some computers (reported with
  an Xbox disc on an Intel Core i5-12400); a stuck calculation gives up after 10 minutes and
  keeps the line it already has.
- PSP-1000 memory profile: a career race started right after saving no longer waits about a
  minute on the loading screen.
- PSP-1000: a Drift event right after another race no longer hangs on the loading screen ([#16]).
  When memory is tight, that Drift uses the previous drift handling and a notice says so.

## [0.1.2] - 2026-10-29 — Faster generator, updates and Linux

The game is unchanged: the same RC21 executable as 0.1.0; only the generator changed.

### Added

- Native Linux package for x86-64 (glibc 2.35 or later), including SteamOS on a Steam Deck or
  Steam Machine in Desktop Mode.
- Update instead of regenerating: choose the same ISO and your previous output folder, and only
  the steps whose converter, options or inputs changed are converted again. The result is
  verified like a complete generation.

### Changed

- Faster complete generation: several conversion steps run at once, and the audio, race-line,
  race and screen-map conversions are faster (PS2 on a Steam Deck running Windows: 1 h 41 min
  instead of 3 h 08 min; Apple M5 Pro Mac: 17 min instead of 55 min). The output is identical
  to 0.1.0 on the same computer.

## [0.1.1] - 2026-10-28 — Native generator

The game is unchanged: the same RC21 executable as 0.1.0; only the generator changed.

### Added

- Native generator packages for Windows (64-bit) and macOS (Apple Silicon and Intel), with
  Python, the conversion libraries and the audio/movie tools included: nothing to install.
- Quick Start guide (PDF).
- Xbox-only players get the port's own drawn button icons in the HUD and garage; no PS2 disc is needed.

### Changed

- The garage and vinyl conversions are much faster (about 20× and 6×, with identical output).
- On Windows and Intel Macs some movie, audio, geometry and race-line files are reported as
  *equivalent* to the reference (the same structure, rounded differently by an x86 processor),
  which is a successful result.

## [0.1.0] - 2026-10-27 — Closed Beta 1 (RC21)

The first closed beta: Rachel, the 350Z and the streets of Bayview on a PSP (build
`cdf93ef2c7`, executable SHA-256 `42d252df…`). An extended-memory build for the PSP-2000, PSP-3000 and
PSP Go; PSP-1000 support, all-device support, full-career completion and stable 30 fps
throughout the game were still pending.

### Added

- Kit with the tested RC21 PSP executable, the source-data converters and a local browser
  generator for your own US Xbox or US PS2 (SLUS_210.65) disc image.
- Source-derived suspension and handbrake data, native NOS/PURGE data and Drift handling
  derived from the original game.
- English setup, generation, installation and bug-reporting instructions, with an illustrated
  bug guide.

### Changed

- Quick Race and URL traffic behaviour, reverb-module parsing and menu focus updated since the
  earlier test kits.

### Fixed

- Sponsor-screen and audio-bank ownership problems found in earlier test kits.

[Unreleased]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.5.0...HEAD
[0.5.0]: https://github.com/jussimir-labs/OpenUG2-PSP/releases/tag/v0.5.0
[0.4.3]: https://github.com/jussimir-labs/OpenUG2-PSP/releases/tag/v0.4.3
[0.4.2.1]: https://github.com/jussimir-labs/OpenUG2-PSP/releases/tag/v0.4.2.1
[0.4.1]: https://github.com/jussimir-labs/OpenUG2-PSP/releases/tag/v0.4.1
[0.3.1]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.2.6...v0.3.0
[0.2.6]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.2.5...v0.2.6
[0.2.4]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.2.3...v0.2.4
[0.2.3]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.1.2...v0.2.0
[0.1.2]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/jussimir-labs/OpenUG2-PSP/releases/tag/v0.1.0
[#12]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/12
[#13]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/13
[#14]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/14
[#15]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/15
[#16]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/16
[#17]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/17
[#18]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/18
[#19]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/19
[#20]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/20
[#21]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/21
[#22]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/22
[#23]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/23
[#24]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/24
[#25]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/25
[#26]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/26
[#27]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/27
[#28]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/28
[#29]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/29
[#30]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/30
[#31]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/31
[#32]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/32
[#33]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/33
[#34]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/34
[#35]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/35
[#36]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/36
[#37]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/37
[#38]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/38
[#39]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/39
[#40]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/40
[#41]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/41
[#42]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/42
[#43]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/43
[#45]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/45
[#46]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/46
[#47]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/47
[#48]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/48
[#49]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/49
[#50]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/50
[#55]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/55
[#61]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/61
[#66]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/66
[#58]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/58
[#53]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/53
[#57]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/57
[#60]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/60
[#56]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/56
[#59]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/59
[#44]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/44
[#62]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/62
[#63]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/63
[#67]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/67
[#68]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/68
[#64]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/64
[#72]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/72
[#74]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/74
[#75]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/75
[#76]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/76
[#77]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/77
[#78]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/78
[#79]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/79
[#80]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/80
[#82]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/82
[#83]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/83
[#85]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/85
[#87]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/87
[#88]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/88
[#89]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/89
[0.2.5]: https://github.com/jussimir-labs/OpenUG2-PSP/compare/v0.2.4...v0.2.5
[#86]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/86
[#95]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/95
[#90]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/90
[#91]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/91
[#93]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/93
[#106]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/106
[#114]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/114

[#92]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/92
[#94]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/94
[#97]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/97
[#98]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/98
[#99]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/99
[#108]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/108
[#104]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/104
[#100]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/100
[#109]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/109


[#124]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/124
[#125]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/125
[#126]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/126
[#111]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/111
[#112]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/112
[#120]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/120

[#121]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/121
[#110]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/110
[#54]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/54
[#69]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/69
[#71]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/71
[#70]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/70
[#123]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/123
[#118]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/118
[#122]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/122
[#116]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/116
[#117]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/117
[#119]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/119
[#96]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/96
[#101]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/101
[#129]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/129
[#130]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/130
[#132]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/132
[#127]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/127
[#105]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/105
[#113]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/113
[#115]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/115
[#131]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/131
[#133]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/133
[#128]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/128
[#84]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/84
[#51]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/51
[#65]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/65
[#137]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/137
[#134]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/134
[#138]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/138
[#139]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/139
[#140]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/140
[#141]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/141
[#143]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/143
[#103]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/103
[#136]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/136
[#142]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/142
[#146]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/146
[#155]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/155
[#161]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/161
[#171]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/171
[#148]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/148
[#166]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/166
[#156]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/156
[#179]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/179
[#180]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/180
[#184]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/184
[#189]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/189
[#73]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/73
[#145]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/145
[#150]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/150
[#159]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/159
[#162]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/162
[#163]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/163
[#164]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/164
[#170]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/170
[#149]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/149
[#157]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/157
[#160]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/160
[#177]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/177
[#195]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/195
[#154]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/154
[#191]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/191
[#186]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/186
[#201]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/201
[#158]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/158
[#174]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/174
[#181]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/181
[#198]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/198
[#199]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/199
[#202]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/202
[#152]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/152
[#172]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/172
[#135]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/135
[#187]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/187
[#200]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/200
[#188]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/188
[#204]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/204
[#178]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/178
[#176]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/176
[#203]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/203
[#205]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/205
[#207]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/207
[#208]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/208
[#214]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/214
[#220]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/220
[#222]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/222
[#229]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/229
[#223]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/223
[#173]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/173
[#182]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/182
[#167]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/167
[#192]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/192
[#144]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/144
[#183]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/183
[#216]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/216

[0.4.0]: https://github.com/jussimir-labs/OpenUG2-PSP/releases/tag/v0.4.0

[#224]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/224
[#225]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/225
[#227]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/227
[#231]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/231
[#232]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/232
[#233]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/233
[#238]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/238
[#243]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/243
[#244]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/244
[#219]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/219
[#193]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/193

[#237]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/237
[#226]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/226
[#217]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/217
[#218]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/218
[#234]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/234
[#248]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/248
[#249]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/249
[#258]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/258
[#267]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/267
[#287]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/287
[#288]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/288
[#289]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/289
[#292]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/292
[#293]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/293
[#294]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/294
[#295]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/295
[#263]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/263
[#250]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/250
[#252]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/252
[#251]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/251
[#281]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/281
[#261]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/261
[#254]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/254
[#257]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/257
[#260]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/260
[#268]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/268
[#280]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/280
[#282]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/282
[#286]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/286
[#283]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/283
[#290]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/290
[#298]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/298
[#275]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/275
[#304]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/304
[#274]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/274
[#305]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/305
[#319]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/319
[#326]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/326
[#313]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/313
[#278]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/278
[#315]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/315
[#302]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/302
[#309]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/309
[#259]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/259
[#273]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/273
[#296]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/296
[#209]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/209
[#211]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/211
[#297]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/297
[#307]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/307
[#310]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/310
[#312]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/312
[#228]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/228
[#269]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/269
[#247]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/247
[#314]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/314
[#206]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/206
[#303]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/303
[#212]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/212
[#316]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/316
[#262]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/262
[#264]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/264
[#210]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/210
[#245]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/245
[#240]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/240
[#196]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/196
[#253]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/253
[#317]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/317
[#284]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/284
[#270]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/270
[#147]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/147
[#279]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/279
[#271]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/271
[#175]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/175
[#169]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/169
[#272]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/272
[#345]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/345
[#327]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/327
[#328]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/328
[#332]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/332
[#333]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/333
[#334]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/334
[#337]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/337
[#339]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/339
[#323]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/323
[#331]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/331
[#254]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/254
[#320]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/320
[#321]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/321
[#336]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/336
[#338]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/338
[#343]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/343
[#349]: https://github.com/jussimir-labs/OpenUG2-PSP/issues/349
