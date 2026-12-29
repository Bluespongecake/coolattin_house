# Snag explorers: walk the viewer and log every fault. You do not fix anything.
The owner walked the model and found 15 faults in seven minutes. Your job is to find what they would find next, before they do.

PROJ = /Users/maxmccormack/Library/Mobile Documents/com~apple~CloudDocs/Projects/2023 B House/L&H ; SURVEY = PROJ/model/source/survey
You explore a frozen copy of exactly what the owner has: W = ~/Library/Caches/coollattin-snagwalk (viewer/, work/model.json). Change nothing in W/viewer, W/work, CORE, PROJ or another agent's clone. Your own scripts go in W/work/<your name>_*.mjs.
Frame: metres, x W to E along the south front, y S to N, z up, 0 at the Main House lower floor. Floors: Main House L1 0, L2 3.5, L3 8.5; East Wing -0.7, 3.5; West Wing 0, 3.5, 7.3; Middle Yard -1.1, 3.3.

## How to look
LOCK = lockf -k /private/tmp/claude-502/s/113351345013/scratchpad/gpu.lock      (put it before EVERY Chrome or Blender command; one job, then release; never leave a browser open; 1280x720 at most)
  cd W; $LOCK node work/tour.mjs rooms MH-L2017 MH-L2011        six views per room, about 10 rooms per call at most
  $LOCK node work/tour.mjs doors MainHouse 3 0 12               both sides of each door, by index range
  $LOCK node work/tour.mjs windows MainHouse 2 0 12             each outside window from outside and inside
  $LOCK node work/tour.mjs at name x,y,z tx,ty,tz ...           any view you like
It prints contact sheets in W/ren; READ every sheet, and take closer free views of anything odd. The camera may land inside a wall or behind an open door: move it before logging. Several other agents wait for the same lock, so batch your views.
The standard views are only the start. Then move as a person would: along every corridor, up every stair, through each doorway, look up, look back, look into corners, look from outside in.

## What to look for
Doors: blocked, doubled, a second sheet behind, gaps beside the frame, frame or skirting on one side only, leaf through a wall, opening on to nothing, wrong kind against the photos. Windows: walled up inside or outside, shutters or sash clipping, light through a wall. Walls, floors, ceilings: holes, gaps, missing parts, slivers, flicker (view from two close positions), stone inside, wallpaper outside, floating or buried things, seams, steps between rooms that should be level. Stairs: gaps, headroom, rails that stop short or cross a doorway. Light: black rooms, burnt-out views, blotches that look like stains, light patches with no source. Walking: stuck, falling, stepping up on to nothing. Truth: compare with SURVEY/img, PROJ/images, SURVEY/*.md, rooms_*.json, finishes.json; anything visibly unlike the evidence is a snag. Private pictures: never copy them out of this computer, and never use the web for them.

## Log: SURVEY/snags/<your name>.json, a list, saved as you go
{"id":"L3-01","area":"MH-L3014","at":[x,y,z of the fault],"from":[camera x,y,z],"to":[look at x,y,z],"kind":"door|window|wall|floor|ceiling|stair|joinery|roof|ground|light|walking|viewer|truth","severity":1-3,"what":"plain description of what is wrong","should":"what it should be, with the evidence file, or 'unknown'","same_as":"J1 etc. if another case of an owner snag","picture":"snags/<name>_<id>.jpg"}
severity 1 = anyone walking through would notice at once, or it blocks the way; 2 = seen when looking round the room; 3 = small. Save a single full-size picture for each severity 1 and 2 (crop from the sheet or a free view). "from"/"to" must reproduce the picture, because the fixer proves the fix from the same spot.
Owner's own list: SURVEY/snags_owner.md. Do not log those exact places again, but DO log other cases of the same fault, each with its place.
Log what you see, not what you guess. If one cause gives many cases, one entry per place is still needed, short. Do not log furniture or empty rooms: the house is deliberately unfurnished. The red "unsure" marks are deliberate.
Hand back: rooms, doors and windows covered out of the total, number by severity, the ten worst, and anything you could not look at. Do not claim cover you did not do.

# Added by the owner: compare every fault with the real house
Interior: the Matterport tour. Exterior: the flyover videos. Each severity 1 or 2 entry gets two more fields:
 "evidence": the file (or video still with its time) that shows the same spot in reality, or "not covered: <where you looked>"
 "real": one sentence on what is really there. Put this in "should" as well, so that the fixer builds the real thing and not just a tidy version of the wrong one.
Look in this order: (1) captures already taken in SURVEY/img and the notes in SURVEY/*.md; (2) PROJ/images; (3) exterior: stills in ~/Library/Caches/coollattin-video/{mansion4k,quinn,golf}; if you need another moment, take it with ffmpeg from the video files already in PROJ/images, never from YouTube (the owner asked for the videos not to be opened over and over); (4) interior, only if still open: the live tour https://my.matterport.com/show/?m=nXdSLMqPyuv in Claude in Chrome.
Live tour rules: first finish your walk and gather all the open questions, then one visit for all of them. One explorer in the tour at a time: hold it with `mkdir /private/tmp/claude-502/s/113351345013/scratchpad/tour.busy` (if it exists, carry on with other work and try later), and remove it with rmdir as soon as you leave. Open your own tab, close it at the end. On-screen looking, screenshots and the page's own measuring tool only: no raw mesh or files, no access limits bypassed. Save captures to SURVEY/img as snag_<your name>_<id>_real.jpg. No people in them. Private reference only.
Also log places where nothing looks broken but the model differs from the tour or the film: kind "truth".
If neither tour, film nor photo covers the spot, say so: it then goes on the owner's red list.
