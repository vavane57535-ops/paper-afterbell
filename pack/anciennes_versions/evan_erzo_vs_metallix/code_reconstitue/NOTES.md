# CLASH — "Evan VS Erzo … VS Metallix" sprite battle film (working notes, keep updated)

## Request (2026-11-14 20:37, user, French — reply in French)
Analyse the two reference videos in depth and reproduce EXACTLY the same animation style (motion design, dynamic camera, beautiful).
- /mnt/user-data/uploads/Sonic_VS_Knuckles__Sprite_Battle.mp4 (1:49.8, 1080p30)  = "SvK"
- /mnt/user-data/uploads/Sonic___Shadow_VS_Metallix__Part_One_1.mp4 (13:05, 1080p30, MunkyBoi) = "MTX"
Story: Sonic (= EVAN) and Knuckles (= ERZO) fight each other briefly at the start; then Metallix (as seen in MTX) joins and
fights them; Evan + Erzo team up to beat Metallix. Dialogue bubbles must say Evan / Erzo (never Sonic / Knuckles).
Length = the whole music he sent ("3 min 32").  "Je veux que ça soit le même style, la même qualité."
Standing constraints: real recorded royalty-free SFX only (no synth "pixel" noises); never touch/control his PC;
deliver with SendUserFile (< 400 MiB); French; voice blip when a character starts a line (his videos do that).

## Inputs found
- Music (3:32.856 = 212.856 s): /mnt/user-data/attachments/88931623-…/fa8f6a7a-Hide__Seek_V2_Rage_Mode_OUTCOM__x_Shock_The_World_Melody_Version_-__Mashup.mp3
  (tag: artist "miranaevan", "made with suno") -> copied to clash/audio/music_src.mp3, music.wav (48k stereo). Only file that is 3:32.
- Sprites (given earlier by the user, same SA3 style as SvK):
  Evan  = /home/claude/work/film30/sheets/sonic_sa3.png  (+ sonic_sa3_an.json boxes, sonic_sa3_anims.json catalog, 128 anims; faces L;
          palette PNG: transparent idx 103 + pure white 255 panels = background; glove white is 248)
  Erzo  = /home/claude/work/fight2/kn3.png (RGBA) (+ film30/sheets/knuckles_an.json, knuckles_anims.json, 59 anims; faces L)
  Metallix = /home/claude/work/film30/sheets/metallix.png (RGBA) (+ metallix_an.json, metallix_anims.json, 65 anims; faces R; 54 px tall;
          modular sheet: only catalogued frames are complete)
  Contact pages: film30/sheets/<key>_p*.png (rows gN, local index k). Heights: Sonic 33 px, Knuckles 34 px, Metallix 54 px (keep all at scale 1).
- SFX library (real recordings, credits tracked): film30/audio/sfx (262 files, catalog.json, CREDITS.txt), work/sfx4 (punch/kick/whoosh/boom, CREDITS.txt),
  fight/assets/sfx (hit_l/m/h, block… BigSoundBank CC0), work/sfxdl (raw packs). Voice blips from HIS videos: film30/audio/voices (evan_1, evan_2, erzo_1 …),
  fight/assets/voices/{evan,erzo,metallix}.ogg.
- Fonts: film30/fonts (Montserrat etc., OFL).

## Music map (155 BPM, beat 0.387 s, bar 1.548 s; first hit 1.71 s)
0.00-1.71 silence | 1.71-4.0 loud intro stab | 4.0-9.1 quiet riff | 9.1-9.9 accent burst | 10-13 no bass (stare-down) | 13.0 bass in |
14.1 groove starts -> 42.6 | 42.6-51.1 section B (onsets every beat 44.91 45.30 45.69 46.08 46.46 46.86, 48.01 48.79 49.56 50.33 50.92 51.11) |
51.1-88.3 full (onsets 57.31 57.69 60.41 61.95 63.49) | 88.3-102.2 lighter section | 102.2-115.0 full | 115.0-116.6 bass drop-out |
116.6-118.5 fast fill (116.82 117.10 117.39 117.59 117.88) | 118.5 DROP -> 129.2 | 129.2-130.4 short dip | 130.5 hit -> 143.0 |
143.0-154.5 BREAKDOWN (quiet) | 155.2 bass swell | stabs 156.76 158.31 159.86 160.64 161.41 162.97 164.51 | 167.6 BIG HIT |
heavy hits 167.6 170.70 172.25 175.35 176.89 180.0 181.53 183.09 184.62 185.41 187.73 189.28 | 189-193 dense | 193-195.4 quieter |
195.5 hit, low until 198.5 | 198.6-201.5 build (199.73 200.89) | 201.6-208.6 FINAL CLIMAX (202.25 202.83) | 208.3-208.9 gap |
209.0 final hit sustained to 210.85 | silence to 212.856.

## Style analysis (what "the same style" means)
SvK (pixel-art temple BG, Advance sprites):
- Camera never rests: slow push-ins during pauses, snap zoom-in on hits (1-2 frames), zoom-out when fighters separate, cuts when the action
  moves far, whip pans, roll/dutch tilt, shake. Wide shots (sprite ~80 px tall) <-> close two-shots (500 px) <-> extreme close-ups (face fills frame).
- Rhythm: 0.3-0.6 s bursts of exchanges, then 0.3-0.8 s pauses (stance / empty frame with dust = anticipation beat).
- Hits: HD (non-pixel) spiky white/yellow/orange flash + radiating sparks, smear arcs (smooth white crescent, blue edge for Sonic, red for
  Knuckles), 1-2 frame white flash frames, whole-frame zoom/directional blur on big impacts, hit-stop.
- Motion blur on dashing sprites, dust puffs = PIXEL-ART cream clouds, ground cracks decals under feet, sparks at contact while grinding
  (spin dash vs guard), radial white speed lines + transparent shock sphere on clashes, god rays behind a posing character, BG darkening while
  charging + star glint on the fist, diagonal speed-line BACKGROUND (orange streaks) for a dive, tumbling launched bodies followed by the camera,
  wall impacts, swirling disc (red/pink) for spinning attacks, blue swirl sphere for the spin dash, horizontal streak trail when launched.
MTX (MunkyBoi; painted HD BGs, heavy depth of field):
- Painted sunset sky (purple/pink/gold clouds), blurred forest hills, pixel pine tree line on the horizon, flat grass plane with perspective,
  scorched dirt, blurred foreground grass tufts. Extreme close-ups with big pixels. Radial rays / horizontal streak lines / vertical focus lines.
- Anime impact frames: black frame + white jagged burst (1 frame), white-outs, flat cyan silhouettes, lens-flare glint in the eye before an attack
  (core + anamorphic streak + pink halo), thruster flame detail inserts, huge dust walls, explosions (grey smoke + fire), blue aura + lightning,
  ground shock rings, beams, split screens with a diagonal black divider.
- Metallix arrival: explosion in the distance -> full-screen smoke, dark silhouette, red eyes light up -> RED HUD POV (dark red, scanlines, visor
  borders, waveform top-left, reticle, target boxes on the heroes) -> "??????" dialogue -> thrusters blow the smoke away -> wide reveal on a
  scorched crater -> hero shot close-up -> "[DATA COPIED]" when he copies a technique.
- Dialogue: Persona-like slanted black box, big portrait, name tag. (We make our OWN box design; names EVAN / ERZO / METALLIX.)
Old attempt (fight5/master5.mp4): flat GBA look, static camera -> NOT the style. Hence a new dedicated renderer.

## Decisions
- 1920x1080, 30 fps (both refs are 30), length 6386 frames = music length. Python + numpy + OpenCV renderer, frames piped to ffmpeg,
  one mp4 per scene chunk, concat -c copy, audio muxed with -c:v copy (video-making skill).
- Everything is a pure function of the frame number (random access): actor tracks, fx instances (seeded), camera arrays.
- Original procedural painted backgrounds (sky, hills, tree line, mode-7 ground, billboards) with DOF blur. No SEGA level rips,
  no frames copied from the references, no redrawn characters: only the user's sprite frames (transformed).
- Do NOT use my old "puppet" poses (work/puppet).

## Files
- clash/tools/: sheet.py, burst.sh, stills.py (reference analysis)
- clash/ref/: svk_s_*.jpg, mtx_s_*.jpg (overviews), b*.jpg m*.jpg (bursts), st*.jpg (stills)
- clash/audio/: music.wav, beats.json, music_overview.png

## Progress (2026-11-14 ~22:25)
- Engine: engine/{gfx,sprites,backdrop,camera,fx,pixfx,render,ui,director,moves}.py ; film/film.py = full choreography (acts: intro, duel,
  arrival, mtx_fight, teamup, team_attack, team_combo, mtx_rage, breakdown, powerup, finale, last_stand, climax, epilogue), 6386 frames.
- Build: python3 film/film.py -> out/film.pk ; previews: python3 film/rtool.py sheet|frames ... ; sound: python3 film/audio.py out/film_render.pk out/film_mix.wav
- Render: film/render_all.py <wi> <nw> <crf> (2 workers, 400-frame chunks -> out/chunks/cNNN.mp4) ; ~0.2-0.6 s/frame.
- Mix: music 0.82, sfx 0.7, duck 0.25 ; integrated -13.4 LUFS before final -1.5 dB trim at mux.
- Dialogue (French): Erzo "Aujourd'hui, c'est moi qui gagne, Evan." / Evan "Tu dis ça à chaque fois, Erzo." ... Metallix "Je suis Metallix..." ...
  final: Erzo "On reprend notre combat ?" Evan "Demain."
- Final assembly: concat chunks (-c copy) + mux out/film_mix.wav (aac 256k, -1.5 dB) -> out/Evan-Erzo-vs-Metallix.mp4
