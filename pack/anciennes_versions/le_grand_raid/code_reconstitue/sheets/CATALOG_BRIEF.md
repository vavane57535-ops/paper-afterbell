# Sprite catalog brief (read fully before starting)

Goal: for a 30-minute French fan film made with GBA-style sprites, identify every useful animation on a character's
sprite sheet and write a JSON catalog the film's director script will use. The user is very strict about LOGIC:
the right sprite at the right moment (e.g. never use a death/dying sprite as a "charging a punch" pose), correct facing,
no visible loop seam (an idle loop is only used if it loops smoothly; otherwise the character is frozen on one frame).
So your naming must describe what each sprite REALLY shows. Look carefully; zoom in.

## Inputs
- Sheet images: /home/claude/work/film30/sheets/<key>.png  (Surge: use surge_t.png, background removed)
- Sheet analysis (from the SpriteRush app): /home/claude/work/film30/sheets/<key>_an.json
  {"groups": [{"name", "sprites": [global sprite indices]}], "sprites": [{"i", "x", "y", "w", "h"}], ...}
  A "group" = one row/run of sprites the slicer grouped; local index k = position inside the group.
- Contact pages already drawn: /home/claude/work/film30/sheets/<key>_p0.png, _p1.png... (each row labelled gN, each sprite
  labelled with its local index). Look at them first (Read tool shows images).
- Zoom tool (bigger view of chosen groups / ranges):
  python3 /home/claude/work/film30/tools/zoom.py <key> <scale> <out.png> g3 g7:0-5 ...
  then Read the out.png. Use scale 3-4 to see faces, hands, feet clearly. Write zoom outputs to your own scratch
  folder /home/claude/work/film30/sheets/scratch_<yourletter>/ (create it).
- (Only if you must re-run the analysis: python3 /home/claude/work/film30/tools/contact.py <sheet.png> <key> '<options json>' 2 ;
  it calls the local SpriteRush API on 127.0.0.1:7861 — use ONLY the sheet.analyze command, never anything else on that API.)

## Output: /home/claude/work/film30/sheets/<key>_anims.json
{
  "key": "<key>", "character": "<name>", "sheet": "<absolute sheet path>", "analyze_options": {},
  "faces": "R" | "L",            // the way the character faces in MOST sprites of the sheet
  "anims": [
    {"name": "idle", "frames": [[g, k], [g, k], ...], "fps": 10, "loop": "loop" | "once" | "pingpong",
     "seamless": true|false,       // for loops: does last frame flow into first without a visible jump?
     "faces": "R" | "L",           // which way THIS anim faces on the sheet
     "contact": null | k,          // for attacks: index IN THIS frames LIST where the blow lands (fist/foot fully extended)
     "desc": "what it shows, in a few words"}
  ],
  "missing": ["names from the vocabulary that do not exist on this sheet"],
  "notes": "anything the director must know (odd sizes, effects baked into sprites, props, etc.)"
}
Frames may combine several groups (e.g. [[12,0],[12,1],[13,0]]) and may skip sprites. Keep the drawn order unless
the sheet is clearly reversed. Exclude text, palettes, logos, credits, portraits/mugshots (but DO list big portraits
or face close-ups separately as "portrait_*" since the film may use them in close-ups).

## Vocabulary (use these names; add "_2", "_3" variants when there are several; add other descriptive
## names freely in snake_case for extra moves, e.g. "chaos_spear", "fire_tornado", "egg_mobile_fly")
idle (neutral standing; prefer a calm breathing loop), idle_bored / impatient (tapping foot etc.), talk (a gesture usable
while speaking, if any), walk, run, run_fast, skid (braking), turn (turning around), back (seen from behind),
crouch, jump (takeoff), rise, air / fall, land, spin (rolling ball), spin_dash (revving), dash,
guard (fighting stance), block, punch, punch_2, kick, kick_2, uppercut, combo (rapid hits), throw, grab,
hurt (recoil, standing), hurt_air (knocked off his feet / launched), down (lying on the ground, KO), getup,
dying (if there is a death/defeat sequence: name it dying, never anything else), dizzy (stunned with stars),
charge / power_up (gathering energy), super (golden/super form, if any), special moves (descriptive names),
fly / hover, swim (ignore unless clear), push, hang, climb (ignore unless clear),
point, cross_arms, thumbs_up, victory / pose, wave, laugh, angry, surprised / shocked, scared, sad / look_down,
think, shrug, facepalm, sit, sleep, tired / exhausted, look_up, look_at_watch, eat... (any emotional pose is precious:
the film is ~60% dialogue scenes where characters stand and talk, so name every expressive standing pose you find).

Per character, ALSO report in "notes": which single frame is the best neutral talking pose (as [g,k]), and which
frames show the mouth open / an expressive face, if any.

fps guidance: walk 10-12, run 14-20, idle 6-10, attacks 14-20, emotions 6-10. "once" for attacks, jumps, hurts,
getup, dying, poses that end; "loop" for walk/run/spin/hover/idle; "pingpong" if it reads better back-and-forth.

## Verify before finishing
Build a strip of every named anim (e.g. zoom.py on the groups you used) and LOOK at it: is every name right? Is the
contact frame really the extended fist/foot? Is facing right? Then write the JSON (valid JSON, no comments) and reply
with a short summary (< 250 words): counts, the special moves found, missing vocabulary, any doubts.
