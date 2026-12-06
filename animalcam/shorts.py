"""animalcam shorts: "Ranking The Funniest AI ___ Videos" — fake doorbell / CCTV / bodycam / dashcam clips of animals.

Every clip is one LTX-2.5 generation: picture AND sound (barks, crashes, the owner's voice) come from the model.
Clips play rank 5 -> 1 ("last one is the funniest"); the list on the left fills in as each clip starts.

Clip keys: id, rank, label, emoji, color (label colour), cam (CAMS key), still (Z-Image first frame), act (what happens,
present tense, one continuous take), sound (sfx + ambience), lines [(who, voice, "text", delivery)], sec.
"""

# ------------------------------------------------------------------ camera looks
_NOTXT = (" This image IS the camera's own view, so no security camera, dome camera or doorbell device is visible "
          "anywhere in the frame. No text, no timestamp, no logos, no watermark, no borders.")
CAMS = {
    "doorbell_day": dict(
        still="Real video doorbell camera footage, a single frame. Ultra-wide fisheye lens with strong barrel distortion "
              "and curved edges, camera mounted beside the front door at chest height looking out over the porch and the "
              "front steps, bright overcast daylight, slightly washed-out HDR security-camera colours, mild digital "
              "compression and sharpening halos, an ordinary American suburban house, genuine amateur footage.",
        motion="Real video doorbell camera footage with an ultra-wide fisheye lens. The camera is fixed to the wall and "
               "never moves.",
        stamp=None),
    "doorbell_night": dict(
        still="Real video doorbell camera footage at night, a single frame. Ultra-wide fisheye lens with strong barrel "
              "distortion and curved edges, mounted beside the front door at chest height, the porch lit by a warm yellow "
              "porch light, dark navy sky, slight sensor noise and compression, genuine amateur footage.",
        motion="Real night-time video doorbell camera footage with an ultra-wide fisheye lens. The camera is fixed to "
               "the wall and never moves.",
        stamp=None),
    "cctv_day": dict(
        still="Real indoor home security camera footage, a single frame. Wide-angle lens with slight fisheye, "
              "a high-angle view from up in the corner of the room near the ceiling looking down, flat daylight from the windows, "
              "slightly soft focus, mild compression, an ordinary lived-in home.",
        motion="Real indoor home security camera footage from a camera mounted high in the corner of the room. The "
               "camera is fixed and never moves.",
        stamp="CAM 02  {date}  {time}"),
    "cctv_ir": dict(
        still="Real infrared night-vision home security camera footage, a single frame. Black-and-white grainy night "
              "vision, camera mounted high in a corner near the ceiling looking down, animals' eyes glow bright white "
              "from the infrared light, heavy sensor noise, an ordinary home at night.",
        motion="Real black-and-white infrared night-vision home security camera footage, grainy, from a camera "
               "mounted high in the corner. The camera is fixed and never moves.",
        stamp="IR CAM 01  {date}  {time}"),
    "bodycam_night": dict(
        still="Real police body camera footage at night, a single frame. Chest-mounted camera with an extreme "
              "wide-angle fisheye lens, the officer's bright handheld flashlight beam, red and blue emergency lights "
              "reflecting on the parked car, the dark shoulder of a road, sensor noise and slight motion blur.",
        motion="Real police body camera footage at night from a chest-mounted fisheye camera that bobs and sways "
               "gently with the officer's breathing and small steps.",
        stamp="{iso} T{time}Z  UNIT 0427"),
    "dashcam_day": dict(
        still="Real car dashcam footage, a single frame. Ultra-wide lens looking through the windshield, the top of "
              "the car's hood visible at the bottom of the frame, a quiet two-lane country road between fields, "
              "daylight, slight windshield reflections, compression.",
        motion="Real car dashcam footage through the windshield with an ultra-wide lens. The camera is fixed to the "
               "windshield.",
        stamp="{iso} {time}  0 MPH"),
    "store_cctv": dict(
        still="Real convenience store security camera footage, a single frame. Camera high in the ceiling corner "
              "looking down at the snack aisle, the checkout counter and the automatic glass entrance doors, "
              "fluorescent lighting, slight fisheye, mild compression.",
        motion="Real convenience store security camera footage from a fixed ceiling camera. The camera never moves.",
        stamp="CH03 FRONT  {date}  {time}"),
    "lobby_cctv": dict(
        still="Real hotel lobby security camera footage, a single frame. Camera high on the ceiling looking down at "
              "the elevator doors, polished marble floor, warm ceiling lights, slight fisheye, mild compression.",
        motion="Real hotel lobby security camera footage from a fixed ceiling camera. The camera never moves.",
        stamp="LOBBY CAM 4  {date}  {time}"),
    "drivethru": dict(
        still="Real fast-food drive-through security camera footage at night, a single frame. Camera high inside the "
              "drive-through booth looking past the employee and out through the open sliding window at a car pulled "
              "up outside, fluorescent booth light spilling onto the car, slight fisheye, mild compression.",
        motion="Real fast-food drive-through security camera footage from a fixed camera inside the booth. The camera "
               "never moves.",
        stamp="DT WINDOW  {date}  {time}"),
}
for _c in CAMS.values():
    _c["still"] += " Vertical 9:16 frame, photorealistic." + _NOTXT

SPEAK_RULE = ("Animals make only real animal sounds and never talk.")


def L(who, voice, text, how):
    return (who, voice, text, how)


# ------------------------------------------------------------------ shorts
SHORTS = {
    # ============================================================ DOGS
    "dogs": dict(
        title="AI Dog Videos", title_emoji="😂🐾", clock=("11/22/2026", 14, 7, 0),
        clips=[
            dict(id="d5", rank=5, label="Package Thief", emoji="📦", color="#ffd84a", cam="doorbell_day", sec=7,
                 still="A chubby little corgi standing on the wooden porch boards right in front of the camera, a big brown "
                       "cardboard delivery box with shipping labels on the doormat, the corgi gripping the corner of the box "
                       "in its mouth and looking straight up into the camera, porch steps and a front lawn behind it.",
                 act="The corgi grips the corner of the big cardboard box in its mouth and drags it backwards across the porch, "
                     "its short legs scrabbling and the box scraping along the boards. It pauses, looks straight up into the "
                     "camera for one second, then keeps dragging the box away toward the front steps.",
                 sound="cardboard scraping on wooden boards, little claws scrabbling, the corgi's muffled growl through the "
                       "cardboard, a short huff, birds chirping and a distant lawnmower"),
            dict(id="d4", rank=4, label="Doorbell Spam", emoji="🔔", color="#7fe3ff", cam="doorbell_day", sec=6,
                 still="A golden retriever's happy face extremely close to the doorbell camera, its big wet black nose bulging "
                       "huge in the centre from the fisheye lens, tongue out, the porch and front yard curving around the "
                       "edges of the frame.",
                 act="The golden retriever pokes its wet nose into the camera again and again, its nose bulging huge in the "
                     "fisheye lens each time it presses the doorbell, its tail wagging behind it, then it gives the lens one "
                     "big lick that smears the picture.",
                 sound="the doorbell chime ringing ding-dong over and over very fast, overlapping chimes, the dog panting "
                       "excitedly and snuffling right against the microphone, an excited whine, a loud wet lick on the microphone"),
            dict(id="d3", rank=3, label="Zoomies", emoji="💨", color="#b8ff6a", cam="cctv_day", sec=7,
                 still="A living room seen from high up in the corner of the room, a grey sofa with cushions, a round rug and a "
                       "coffee table, a husky dog mid-sprint on the rug beside the sofa, its body stretched out and its ears "
                       "pinned back.",
                 act="The husky sprints in fast tight circles around the sofa at full speed, skidding on the rug and kicking "
                     "cushions flying off the sofa. Then it suddenly stops, sits perfectly upright in the middle of the rug "
                     "and stares innocently up at the camera.",
                 sound="thundering paws on the wooden floor, the rug sliding, cushions thumping on the floor, the coffee table "
                       "rattling, then sudden silence, and the husky lets out one long dramatic awoo howl"),
            dict(id="d2", rank=2, label="Caught", emoji="🍗", color="#ffb04a", cam="cctv_ir", sec=7,
                 still="A kitchen at night seen from high up in the corner in infrared night vision, a large labrador standing on its "
                       "hind legs with its front paws on the kitchen counter, a whole roast chicken held in its mouth, its eyes "
                       "glowing white in the infrared light.",
                 act="The labrador stands on its hind legs at the counter with a whole roast chicken in its mouth. When the voice "
                     "speaks, the labrador freezes, slowly turns its head toward the camera with the chicken still in its "
                     "mouth, and very slowly lowers itself back down to the floor.",
                 lines=[L("The homeowner, a man who is never seen, speaking through the security camera's little speaker,",
                          "a tired, flat, middle-aged American man's voice, tinny through the small speaker",
                          "Buster. I can see you. Put it down.", "slowly, dead calm")],
                 sound="the quiet hum of the fridge, the labrador's muffled breathing, claws clicking on the tiles"),
            dict(id="d1", rank=1, label="Drive-Thru", emoji="🍔", color="#ff6b6b", cam="drivethru", sec=8,
                 still="Seen from inside a fast-food drive-through booth: a teenage employee in a red cap and a headset leaning "
                       "toward the open sliding window, and outside an old silver sedan pulled up with an English bulldog "
                       "sitting upright in the driver's seat, both front paws on the steering wheel, staring at her.",
                 act="The teenage employee in the red cap stares at the bulldog in the driver's seat, holding a paper takeout bag. "
                     "The bulldog keeps both paws on the steering wheel and stares back without blinking, drool hanging from "
                     "its jowls. She speaks, the bulldog lets out one short deep bark, and she slowly hands the paper bag out "
                     "through the window.",
                 lines=[L("The teenage employee in the red cap", "a young American woman's voice, confused and deadpan",
                          "Okay... one burger, no bun, extra burger.", "hesitant, deadpan")],
                 sound="the car engine idling, fluorescent lights humming, a fryer timer beeping inside the booth, the paper bag "
                       "rustling, one short deep bulldog bark"),
        ]),

    # ============================================================ CATS
    "cats": dict(
        title="AI Cat Videos", title_emoji="😹", clock=("11/21/2026", 2, 47, 0),
        clips=[
            dict(id="c5", rank=5, label="Gravity Test", emoji="🥛", color="#ffffff", cam="cctv_day", sec=7,
                 still="A kitchen seen from high up in the corner of the room, a fluffy grey tabby cat sitting on the edge of the "
                       "kitchen counter next to a full glass of milk, the cat staring straight up into the camera, a tiled "
                       "floor below.",
                 act="The tabby cat stares straight up into the camera without blinking, then slowly reaches out one paw and "
                     "pushes the glass of milk along the counter, still staring at the camera, until the glass tips off the "
                     "edge and shatters on the tiled floor with milk splashing everywhere. The cat does not even flinch.",
                 sound="glass sliding slowly on the stone counter, then a loud glass shatter and splash on the tiles, a quiet "
                       "kitchen with a clock ticking"),
            dict(id="c4", rank=4, label="Fridge Raid", emoji="🐟", color="#7fe3ff", cam="cctv_ir", sec=7,
                 still="A dark kitchen at night seen from high up in the corner in infrared night vision, a black cat hanging from the handle "
                       "of a tall refrigerator door by both front paws, its body dangling, its eyes glowing white.",
                 act="The black cat hangs from the refrigerator handle and swings its body back and forth until the door pops "
                     "open and bright fridge light floods the dark kitchen. The cat drops down, then jumps straight inside "
                     "onto the middle shelf and sits there among the food.",
                 sound="the rubber door seal popping open, the fridge motor humming, bottles clinking, a pleased chirping meow"),
            dict(id="c3", rank=3, label="Stuck", emoji="😹", color="#ffb04a", cam="cctv_day", sec=7,
                 still="A living room seen from high up in the corner, a very fat fluffy orange cat standing in the middle of "
                       "the wooden floor with its whole head stuck inside an empty cardboard tissue box, the box completely "
                       "covering its head, its fat fluffy body and tail sticking out behind, a sofa and a bookshelf nearby.",
                 act="The fat orange cat with its head stuck inside the tissue box stays in the middle of the frame the whole "
                     "time: it shuffles blindly backwards a few steps, shakes its head hard, freezes, takes two slow steps "
                     "forward, bonks the box softly against the leg of the coffee table, and flops down sitting in defeat, "
                     "the box still on its head.",
                 sound="paws padding on the wooden floor, the cardboard box scraping and rustling, a soft bonk on the "
                       "bookshelf, one long muffled, deeply annoyed meow from inside the box"),
            dict(id="c2", rank=2, label="Shark Patrol", emoji="🦈", color="#6aa8ff", cam="cctv_day", sec=7,
                 still="A long hallway with wooden floors seen from high up near the ceiling, a grey cat wearing a little "
                       "blue shark costume with a fin, sitting perfectly upright on top of a round black robot vacuum cleaner "
                       "in the middle of the hallway.",
                 act="The robot vacuum slowly drives down the hallway with the cat in the shark costume sitting upright on top, "
                     "completely unbothered. The vacuum bumps into the wall and spins around in place, and the cat keeps "
                     "sitting perfectly still, staring at the camera as it turns.",
                 sound="the robot vacuum whirring and its brushes sweeping, a soft bump against the wall, the vacuum's cheerful "
                       "two-tone beep"),
            dict(id="c1", rank=1, label="The Meeting", emoji="🌙", color="#d9a8ff", cam="cctv_ir", sec=8,
                 still="A dark living room at night seen from high up in the corner in infrared night vision, nine different cats "
                       "sitting perfectly still in a neat circle on the rug, all facing a single sock lying in the centre of "
                       "the circle, their eyes glowing white from the infrared light.",
                 act="The nine cats sit perfectly still in a circle around the sock and nobody moves. Then, all at the same "
                     "time, every cat slowly turns its head and stares straight up into the camera, eyes glowing white.",
                 lines=[L("The homeowner, a man who is never seen, whispering off camera while he watches the feed,",
                          "a shaky, whispering middle-aged American man's voice",
                          "Babe... we only have one cat.", "whispering, terrified")],
                 sound="a dead silent room, a clock ticking, the faint hum of the camera, one single low meow"),
        ]),

    # ============================================================ WILD / MIXED
    "wild": dict(
        title="AI Animal Cam Videos", title_emoji="🙈", clock=("11/20/2026", 8, 14, 0),
        clips=[
            dict(id="a5", rank=5, label="Goose Toll", emoji="🦆", color="#b8ff6a", cam="dashcam_day", sec=7,
                 still="Dashcam view through the windshield on a quiet country road, the top of the car's hood at the bottom of "
                       "the frame, a large angry Canada goose standing in the middle of the road right in front of the car, "
                       "wings spread wide, neck stretched out and beak open hissing.",
                 act="The car is stopped. The Canada goose spreads its wings, hisses and charges straight at the car, flaps up "
                     "onto the hood and beats its wings against the windshield, then stands on the hood staring in through "
                     "the glass.",
                 lines=[L("The driver, a man who is never seen, inside the car,", "a nervous young American man's voice",
                          "Nope. Nope. Nope. We're going back.", "panicked, fast")],
                 sound="the car engine idling, the goose honking and hissing loudly, wings beating on the windshield glass, "
                       "webbed feet thumping on the metal hood"),
            dict(id="a4", rank=4, label="Snack Break", emoji="🐻", color="#ffd84a", cam="doorbell_night", sec=7,
                 still="The porch of a wooden cabin at night seen from a fisheye doorbell camera, a large black bear sitting "
                       "upright in a white plastic porch chair like a person, holding a family-size bag of potato chips with "
                       "both paws, an open cooler beside the chair.",
                 act="The black bear sits in the porch chair like a person, reaches into the bag of chips, shoves a pawful into "
                     "its mouth and chews loudly, then slowly turns its head and looks directly into the doorbell camera "
                     "while chewing, and keeps eating.",
                 sound="the chip bag crinkling loudly, heavy crunching, the plastic chair creaking under the bear's weight, "
                       "crickets and night insects"),
            dict(id="a3", rank=3, label="Going Up", emoji="🐄", color="#ffffff", cam="lobby_cctv", sec=8,
                 still="A hotel lobby seen from high up near the ceiling, the elevator doors wide open and a brown and "
                       "white dairy cow standing calmly inside the elevator, a businessman in a navy suit with a rolling "
                       "suitcase standing frozen outside, staring at the cow.",
                 act="The elevator doors are open and the cow stands inside chewing calmly. The businessman with the suitcase "
                     "stares at the cow, the cow lets out a long low moo, the businessman speaks and takes one step back, and "
                     "the elevator doors slowly slide shut on the cow.",
                 lines=[L("The businessman in the navy suit", "a flat, tired middle-aged British man's voice",
                          "I'll take the next one.", "calm, resigned")],
                 sound="the quiet hum of the hotel lobby, the cow's long low moo, the elevator doors sliding shut with a soft thud"),
            dict(id="a2", rank=2, label="Seagull Heist", emoji="🐦", color="#7fe3ff", cam="store_cctv", sec=7,
                 still="Inside a seaside convenience store seen from high up in the corner of the room, a large seagull standing on "
                       "the floor in front of the snack shelf with a bag of chips gripped in its beak, the automatic glass "
                       "doors behind it, a young cashier in a green apron behind the counter at the side.",
                 act="The seagull pulls the bag of chips off the low shelf with its beak, turns around and calmly walks out "
                     "through the automatic glass doors as they slide open, while the cashier in the green apron leans over "
                     "the counter and shouts after it.",
                 lines=[L("The cashier in the green apron", "a young American man's voice, outraged",
                          "Hey! HEY! Not again!", "shouting")],
                 sound="the chip bag crinkling, the automatic doors whooshing open, a door chime, webbed feet slapping on "
                       "the tiles, a seagull squawk outside"),
            dict(id="a1", rank=1, label="Stolen Cruiser", emoji="🦝", color="#ff6b6b", cam="bodycam_night", sec=8,
                 still="Body camera view at night of a white police cruiser with its red and blue lights flashing, a raccoon "
                       "sitting behind the steering wheel in the driver's seat with its little hands on the wheel, eyes glowing, "
                       "and a uniformed police officer standing outside the driver's window shining a flashlight in at the "
                       "raccoon.",
                 act="The officer stands at the driver's window of his own police cruiser and shines his flashlight at the "
                     "raccoon behind the wheel. The officer speaks, and the raccoon slowly lets go of the steering wheel, raises "
                     "both little hands up in the air and freezes, eyes glowing in the flashlight, a french fry hanging from "
                     "its mouth.",
                 lines=[L("The police officer standing at the driver's window", "a stern, deep American man's voice that "
                          "turns exasperated", "Hands up... that is MY car, buddy.", "stern, then exasperated")],
                 sound="wind, the cruiser's engine idling, a short police radio beep, snack wrappers rustling"),
        ]),
}
