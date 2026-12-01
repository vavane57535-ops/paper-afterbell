# Film 30 min — "Le Grand Raid" (working notes, keep updated)

## Request (2026-11-02, user)
30-minute parody film, same style as his videos (0603_11.mp4, 0605.mp4) + epic like "Sonic & Shadow VS Metallix Part One" (MunkyBoi).
Characters = Discord profile pictures of members of an RP server (FPE / paper-school theme, but nothing from his game Paper Afterbell, no Simon).
- Evan = Sonic (SA3 sheet sonic_sa3.png) — OWNER (propriétaire) + founder, strongest
- Ink = Silver (silver.png, Cylent Nite) — founder (with Evan)
- Ashura = Shadow (shadow.png, Sonic Battle) — staff
- Luna = Blaze (blaze.png, Gabriel Frag) — staff
- Erzo = Knuckles (knuckles_full.png = kn3.png SA3) — member, ex-staff (hidden power when focused)
- Hanane = Surge (surge.png -> surge_t.png cleaned) — member, ex-founder, CREATED the server and passed it to Evan (hidden power)
- Sasaki = Tails (tails.png SA3) — member
- Darky = Eggman (eggman.png) — member
- Metallix (metallix.png) — big villain hacker who wants to destroy their servers
- other members = NPCs (e.g. Raven, who had a Metal Sonic skin in 0605)
Power = Discord role (owner > founder > staff > member); ex-founder/ex-staff have hidden power that resurfaces when they concentrate.
Wants: impact frames, cinematic multi-angle cuts (3D decor, 2D sprites), fluid logical motion, right sprite at the right time
(no death sprite used as a charge-up), no visible GIF-loop repetition (freeze a sprite when idle unless the loop is seamless),
correct facing, captivating vulgar dialogue (like his videos), drama/action/humour/sadness/rage, coherent 30-min story.
Sound: real sounds from the internet only (nothing synthesized), free Sonic-style music ("libre de droit"),
voice blips like in his videos (a short character sound when a line starts) — exactly the same ones.

## His style (from 0603/0605)
- Close-up big sprites, static drawn backgrounds (pastel room with shelves/TV/stars; white-brick classroom with TV static, extinguisher, alarm "PRESS HERE").
- Subtitles "Name: text", Montserrat-like bold, coloured per character with outline, top or bottom, 2 lines centred.
  Evan fill #003ce4 / black outline; Ashura #f01818 / black; Erzo #f01800 / black; Hanane #00a800 / black;
  Luna fill lavender (~#e2b6f0) / outline #783054; Darky fill #e41818 (red-orange) / outline #fcd800 (yellow); Raven fill #788490 / outline #d8d8d8.
- Voice blip at each line start (several different clips per character). Darky clip at 0605 46.3s == 0603 1.3s.
- TV static transitions; outro card "merci d'avoir regardé!" on blue/green wave bg with small Sonic.
- Running jokes: Darky "ON PEUT PAS REGARDER UN BEST OF TRANQUILLE !", "BORDEL SASAKI!!!", Erzo "je suis pas assez dans la vidéo",
  Evan "Monsieur je sais tout faire", Hanane "tout ça pour ça", Luna "la vidéo était très bien je trouve", Raven "pourquoi je suis Metal Sonic".
## MunkyBoi reference: painted skies, extreme close-ups, speed-line backgrounds, auras, impact frames (b/w silhouettes),
  split screens, red scanning HUD "[DATA COPIED]" for Metallix, persona-style boxes (not used: we keep his subtitle style).

## Files
- sheets/: *_an.json (SpriteRush sheet.analyze), *_p*.png contact pages, zoom.py in tools/
- tools/contact.py, tools/zoom.py, tools/sr.py (API client, port 7861 token test123)
- audio sourcing: subagent writes /home/claude/work/film30/audio/{sfx,music,catalog.json,CREDITS.txt}
- refs: ref/ (frames, spectrograms, a0603.wav, a0605.wav)

## Voice clips (his videos) — /home/claude/work/film30/audio/voices (extract2.py in ref/)
CONFIRMED by subtitles: hanane_1 (0605 1.86), erzo_1 (0605 5.06), evan_1 (0605 7.52), evan_2 (0605 39.13 "bah quoi Ashura"),
luna_1 (0605 28.68 "peut etre car tu avais un skin Metal Sonic"), raven_1 (0605 25.78), ashura_1 (0605 36.36), darky_1 (0605 46.22 == 0603 1.3).
0603 Darky lines: 1.6 "bordel qu'est ce qu'il se passe encore", 3.4 "ON PEUT PAS REGARDER UN BEST OF TRANQUILLE !", 5.3 "Sasaki, règle ce problème" -> 3 different Darky blips (~1.3, ~3.15, ~5.05).
UNSURE: ink_1 (0605 21.96: Silver attacks Knuckles, harmonic voice-like -> use as Ink attack shout), luna_2/darky_4 (drop).
0603 background: white brick classroom, TV static, extinguisher, "THIS MEAN CALL ALICE" sign, "I Hate Myself" sign, PRESS alarm bell, black wall + clock.

## Plan
- Subagents: audio sourcing (running); sprite cataloging A (Sonic SA3 + Tails), B (Shadow + Blaze + Surge), C (Eggman + Silver + Metallix + Knuckles kn3 extend KNUX);
  backgrounds agent (FPE paper-school pixel art, 2D interiors + 3D envs).
- Each catalog -> sheets/<key>_anims.json  (frames as [group, local index]).
- SpriteRush: new screen fx overlay/glitch/static/filter + actor fx glitch (dissolve) added to fx.js/render.js (tested OK).
- Pipeline: per-scene srush (silent) -> export mp4 -> concat; subtitles/HUD text/countdown via ASS (libass, Montserrat in fonts/);
  HD images (notifications, title, HUD panels) via 'overlay' fx; audio mixed in numpy from an event list.

## Built so far (2026-11-02 morning)
- tools/hd.py: HD overlays (Discord system_line/chat_msg/command_box/member_counter, red HUD hud_panel/hud_reticle/red_frame, title_card, caption). Fonts in fonts/ (OFL, LICENSES.txt).
- tools/kit30.py: director kit (Actor with A()/pose()/once()/still(); fx; layer()/env3d()/overlay() embed PNGs; sfx()/amb()/music() audio events
  (mixed outside SpriteRush); shots with center=(cx,cy)+zoom or who=[names]; say()/script() dialogue DSL:
  "Name: text {pose=a/b; shot=close|two|group|xcu|wide; to=X; react=X,close,pose; extra=N; pos=top; push=0.06; gap=N; then=idle}",
  commands "= beat N kind A,B", "= pose X anim", "= face X L|R|Y", "= sfx name db", "= wait N"; checks dirs/facing/long loops; save(name, len)
  -> scenes/<name>.srush + .json (subs, mix, music).
- tools/build_base.py: catalogs -> base30.srush + base30_info.json (chars Evan/Ink/Ashura/Luna/Erzo/Hanane/Sasaki/Darky/Metallix,
  NPC recolours Kevin/Ines/Lucas/Raven). Anim names "<Char> <vocab>".
- tools/post.py: render (API export silent mp4) / mix (numpy per scene wav) / film (concat + ASS burn + audio).
- Scene plan S00..S18 (see scenario.md, to be expanded to ~30 min).

## Progress (2026-11-02 ~07:30)
- All catalogs done (sheets/<key>_anims.json); base30.srush built (chars Evan Ink Ashura Luna Erzo Hanane Sasaki Darky Metallix,
  NPC Kevin Ines Lucas Raven, EvanGold (palette swap), Props tv_static/tv_bestof/tv_red/tv_off/paper_ball/server_sheet/robot_eye).
  SCALE in stage.py: SA3/Battle chars x1.333. Rebuild: python3 tools/build_base.py (port 7861).
- SpriteRush fixes: slicer keeps enclosed white pixels; new fx overlay/glitch/static/filter/beam/orb + actor glitch(dissolve). App on 7861.
- Backgrounds: bg/manifest.json -> MAN['sets2d'][k] (layers, variants.red_alert, spots), MAN['sets3d'][k] (objects x relative to cx).
- Scenes built (scenes_src/*.py -> scenes/*.srush+json): s00_open 55s, s01_title 14s, s02_general 260s, s05_metallix 116s,
  s07_escape 56s, s08_archive 207s (flashback uses actors Evan2.. + ALIAS/remap). Rendered+mixed: s00,s01,s02,s05.
- Tools: tools/review.py <scene> shots|every N -> test/rev_*.png ; tools/fight.py (melee, shoot, dash_to, explosion).
- TODO: s11_cour (battle+Darky+Evan rage, mark count_start), s14_ruines, s15_corbeille, s16_toit (+S17 finale, mark count_end), s18_epilogue,
  credits; review each; render all; post.py film all --out le_grand_raid.
- (08:00) Built also: s11_cour 99s, s14_ruines 132s, s15_corbeille 67s, s16_toit 85s (S16+S17, marks count_end), s18_epilogue 108s (credits pages
  from tools/credits.py -> out/credits_pages.json). Total ~20 min -> need ~+8 min: add best-of viewing in s02 (TV clips gag), longer courtyard
  battle (second wave), Ink alone in corbeille + Darky arrival, longer rooftop fight, epilogue best-of. Render batch c running (test/render_c.log).

## Progress (2026-11-02 ~08:20) — final assembly phase
- Film order (17 scenes, ~30.1 min): s00_open s01_title s02_general s05_metallix s07_escape s07b_lair s08_archive s10b_walk s11_cour
  s12b_corbeille s13b_delete s14_ruines s15_corbeille s16_toit s17b_apres s18_epilogue s19_stinger.
- New scenes: s10b_walk (Metallix's "@everyone la cour" message, walk left down the red corridor, Erzo at SALLE STAFF door, Ashura teleports
  instead of walking, Sasaki apologises "on en parle après"); s13b_delete (channel list HUD del_0..3); s17b_apres (restored courtyard,
  "on en parle maintenant ?" payoff, Darky "une heure" / Ink "six minutes"); s19_stinger (Raven reinvited then banned for his skin).
- s16 finale rebuilt: Ink's hidden founder force holds Metallix; Hanane reclaims the ownership ("le bouton créer un serveur");
  golden Evan; Metallix breaks the hold with copied psychokinesis; duel (ball clash, saber dodge + flip kick, spears vs golden tornado,
  uppercut + aerial smash); "chaos... et feu" beam vs Evan's spin ball; Evan gives back Ashura/Luna/Ink roles -> everyone's attack -> boost blast -> /ban.
- s18: Erzo's first ban (Raven) sets up the stinger; credits music happy_boy -> cipher; merry_go cut by the record scratch (hold=True).
- Kit fixes: overlay() x/y were swallowed by fx() world coords (all HUD/toasts were centred!) -> now screen params; music cues chained at
  save (cut at next cue, gaps < 60 s filled unless hold=True); camera clamped inside 2D sets (no black edges); pose@N in DSL; gap 11.
- HD: per-image Discord times (raid 21:47-22:17, flashback dates 2024/2025, next day 17:30), '→' drawn with Montserrat (NotoSans lacks it).
- Countdown (ASS Count style) moved to top-left (toasts are top-right).
- post.py mix: run one scene per process (batch mix gets OOM-killed). Two render instances: 7861 and 7862 (SR_PORT env).
