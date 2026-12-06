"""memelive: famous animal memes recreated as the photo, then the photo comes alive as a real-looking video.

Each meme = the iconic pose as a Z-Image first frame (shown frozen for a moment with its classic Impact caption),
then one LTX-2.5 image-to-video take with its own sound (fur, crashes, the unseen owner reacting). Optional `then` =
a second take that starts from the exact last frame of the first, so the two play as one unbroken shot.

Keys: id, title (lower-left name), top/bot (Impact caption on the frozen photo), cam (CAMS key), photo (the still),
act (what happens, one continuous take, present tense), sound, lines [(who, voice, "text", delivery)], sec,
then=dict(act, sound, lines, sec), sting (synth "dun dun dunn" + crash zoom on the freeze).
Original recreations of the meme situations with look-alike animals; trademarked meme names are not used.
"""

# ------------------------------------------------------------------ looks (16:9)
CAMS = {
    # stills never say "smartphone"/"video"/"filmed": Z-Image then draws a phone around the picture (2026-11-24)
    "phone": dict(
        still="A candid, unposed real-life photograph inside an ordinary lived-in home, natural window light mixed "
              "with warm lamp light, true-to-life colours, crisp focus on the animal, the picture fills the whole "
              "image edge to edge.",
        motion="Real pet video filmed at home, held steady and framed on the animal the whole time."),
    "phone_out": dict(
        still="A candid, unposed real-life photograph outdoors, bright natural daylight, true-to-life colours, "
              "crisp focus on the animal, the picture fills the whole image edge to edge.",
        motion="Real video filmed outdoors, held steady and framed on the animal the whole time."),
    "zoo": dict(
        still="A candid real-life photograph of an animal in its zoo enclosure, natural daylight, true-to-life "
              "colours, crisp focus on the animal, the picture fills the whole image edge to edge.",
        motion="Real video filmed by a zoo visitor, held steady and framed on the animal the whole time."),
    "wild": dict(
        still="A frame from a real nature documentary filmed in landscape with a long lens, natural light, rich "
              "true-to-life colours, crisp focus on the animals.",
        motion="Real nature documentary footage with a long lens, steady and locked off on the animals."),
    "cctv": dict(
        still="A frame from real indoor home security footage, wide-angle view from high up in the corner of the "
              "room looking down, flat daylight, slightly soft, mild compression, an ordinary home.",
        motion="Real indoor home security footage from high in the corner of the room. The view is fixed and never moves."),
    "doorbell": dict(
        still="A frame from real video doorbell footage at night, ultra-wide fisheye view with curved edges, the "
              "porch lit by a warm yellow porch light, slight sensor noise, genuine amateur footage.",
        motion="Real night-time video doorbell footage with an ultra-wide fisheye view. The view is fixed and never moves."),
}
_PHOTO = (" Landscape 16:9 frame, photorealistic, real animal anatomy and fur. No text, no logos, no watermark, "
          "no borders.")
for _c in CAMS.values():
    _c["still"] += _PHOTO

# fixed voice descriptions (reused so the same kind of person sounds the same)
WOMAN = "a warm, expressive American woman's voice in her thirties"
MAN = "a friendly, laid-back American man's voice in his thirties"
KEEPER = "a cheerful Australian man's voice, a zookeeper"
FARMER = "a gravelly, deadpan American farmer's voice in his sixties"
TINNY = "a tinny, scripted telemarketer's voice coming out of the phone receiver"
CALL = "a slightly compressed office worker's voice coming out of the laptop speaker"
TOURIST = "a bright, chatty British woman's voice, a tourist"
OFF = " (who is never seen)"


def L(who, voice, text, how):
    return (who, voice, text, how)


def M(id, title, top, bot, cam, photo, act, sound, lines=(), sec=7, then=None, sting=False):
    return dict(id=id, title=title, top=top, bot=bot, cam=cam, photo=photo, act=act, sound=sound,
                lines=list(lines), sec=sec, then=then, sting=sting)


def T(act, sound, lines=(), sec=6):
    return dict(act=act, sound=sound, lines=list(lines), sec=sec)


# ------------------------------------------------------------------ the memes, in playing order
MEMES = [
    M("m01", "Woman Yelling at Cat", "YOU SAID YOU'D TRY IT", "I SAID NO SUCH THING", "phone",
      "A fluffy white cat with a pink nose sits upright on a white wooden chair at a dinner table, leaning back "
      "slightly with a disgusted, squinting face, ears half back, a white plate of green leafy salad with cherry "
      "tomatoes on the table right in front of it, a glass of water beside the plate, a warm dining room behind.",
      "The white cat stays sitting on its chair in the same spot the whole time. It leans back from the salad "
      "with total disgust and squints, then reaches out one front paw onto the table and slowly, deliberately "
      "slides the plate of salad a little way away from itself, still sitting, its disgusted squint never changing.",
      "a woman yelling, the plate scraping softly on the table, a quiet room",
      [L("The woman" + OFF, WOMAN, "You told me you would try it! You promised!", "yelling, close to tears")],
      then=T("The white cat stays sitting on its chair, pulls its paw back, turns its head away from the salad "
             "with its nose in the air and its eyes closed, completely done with the conversation.",
             "a room tone, a long exhausted sigh from the woman",
             [L("The woman" + OFF, WOMAN, "Fine. More for me.", "quiet, defeated")])),

    M("m02", "Doge", "MUCH COUCH", "VERY INNOCENT", "phone",
      "A Shiba Inu dog with cream and red fur lies on a beige living-room sofa, paws crossed in front, its body "
      "and head turned to the left but its eyes rolled sideways toward the viewer in a suspicious side-eye, "
      "the whites of its eyes showing, eyebrows raised, a torn sofa cushion next to it with "
      "white fluffy stuffing spilling out across the seat, a small tuft of white stuffing stuck to its nose.",
      "The Shiba holds its side-eye, then very slowly turns its head away to look at the wall, pretending nothing "
      "happened. Its nose twitches and it sneezes once, and the tuft of white stuffing puffs off its nose.",
      "a man's voice, a small dog sneeze, soft stuffing falling, a quiet living room",
      [L("The owner" + OFF, MAN, "Hey. Who did this? Who ate the couch?", "slow, flat, trying not to laugh")],
      then=T("The Shiba slowly turns its head back and gives the viewer the same side-eye again, then gently "
             "rests one paw on top of the torn cushion.",
             "a quiet living room, a man's voice",
             [L("The owner" + OFF, MAN, "You're not even sorry.", "flat, defeated")])),

    M("m03", "The Grumpiest Face", "I HAD FUN ONCE", "IT WAS AWFUL", "phone",
      "A small fluffy grey-and-white cat with a natural downturned frown and half-closed eyes sits on a cream knit "
      "blanket on a bed, wearing a tiny pointed paper party hat with an elastic under its chin, looking straight "
      "ahead with the grumpiest expression, a single lit birthday candle on a small cupcake in front of it.",
      "A woman's hand comes in from the right edge of the frame holding a paper party blower and blows it right "
      "beside the cat, the paper curl unrolling with a toot. The cat does not blink and keeps its grumpy frown. "
      "The blower toots again. The cat slowly lowers its ears and sinks down flat into the blanket, still frowning.",
      "a cheerful woman singing one line, two loud party-blower toots, a soft bedroom",
      [L("The owner" + OFF, WOMAN, "Happy birthday, sweetie! Happy birthday!", "singing brightly, a bit off-key")],
      then=T("The grumpy cat stays lying flat in the same spot on the blanket in its party hat, chin down, and "
             "lets out one long, low, unimpressed growl without moving, its frowning eyes staring at the cupcake.",
             "a long low cat growl, a quiet bedroom, a woman's voice",
             [L("The owner" + OFF, WOMAN, "Okay. No cake. Got it.", "deflated")])),

    M("m04", "Play Him Off", "PLAY HIM OFF", "MAESTRO", "phone",
      "A ginger tabby cat wearing a tiny light-blue short-sleeved button-up shirt sits upright on a stool behind a "
      "black electronic keyboard on a stand, both front paws resting on the white keys, a plain living-room wall "
      "behind it, looking seriously at the keys.",
      "The ginger cat in the blue shirt bats the keys with both front paws, alternating left and right, and the "
      "keyboard plays a bouncy, clumsy, upbeat electric-piano riff under its paws. It stops, looks straight ahead "
      "with total confidence, then presses one final low note with one paw.",
      "an electric keyboard playing a clumsy bouncy riff in time with the paw presses, a man laughing quietly",
      [L("The owner" + OFF, MAN, "Play him off. Play him off!", "laughing, delighted")]),

    M("m05", "Cheems", "BONK", "", "phone",
      "A cream-coloured Shiba Inu sits on a wooden floor with a soft, slightly derpy closed-mouth smile and squinty "
      "eyes, a man's hand at the top of the frame holding a bright yellow-and-red squeaky toy hammer just above the "
      "dog's head, a living room behind.",
      "The squeaky toy hammer taps the Shiba gently on the top of its head with a squeak, and the dog squints its eyes "
      "shut for a moment with each tap, three times, keeping the same derpy smile. After the third squeak the Shiba "
      "calmly takes the toy hammer in its mouth and turns its head away holding it.",
      "three rubber toy-hammer squeaks, a man laughing, a living room",
      [L("The owner" + OFF, MAN, "Bonk. Bonk. Bonk. Hey! Give it back!", "playful, then laughing")]),

    M("m06", "Polite Cat", "I AM BEING", "VERY POLITE", "phone",
      "A grey-and-white cat with huge round eyes and its mouth neatly closed sits perfectly upright and polite at a "
      "small wooden table, a white china teacup of milky tea on a saucer right in front of it, a lace doily, a "
      "cosy kitchen behind.",
      "The polite cat keeps eye contact with the viewer, slowly lifts one front paw, dips it into the teacup, and "
      "licks the tea off its paw with tiny licks, still sitting perfectly upright. Then it calmly dips the paw in again.",
      "a teacup clinking on the saucer, tiny cat licks, a kitchen clock ticking",
      [L("The owner" + OFF, WOMAN, "Excuse me. That is my tea.", "very polite, shocked")],
      then=T("The polite cat licks its paw clean, then calmly nudges the teacup and saucer a little way across the "
             "table toward the viewer with one paw, as if handing it back, and sits upright again.",
             "china scraping on wood, a kitchen clock ticking",
             [L("The owner" + OFF, WOMAN, "Thank you? I guess?", "baffled")])),

    M("m07", "Crying Cat", "YOU'RE LEAVING?", "FOR FIVE MINUTES?", "phone",
      "A small tabby cat sits on the hallway floor by a front door looking straight up, enormous wet shiny eyes "
      "brimming, a trembling lip, ears down, the frame looking down at it from standing height, shoes on a mat.",
      "The tabby cat stares up with huge wet eyes and opens its mouth wide in a long, drawn-out, heartbroken meow, "
      "then a second even longer and sadder one, ears flattening.",
      "two very long heartbroken cat meows, keys jingling, a hallway",
      [L("The owner" + OFF, MAN, "Buddy, I'm just taking out the trash.", "gentle, guilty")],
      then=T("The tabby cat keeps staring up and lets out one more tiny, broken meow, its eyes still glistening.",
             "a tiny cat meow, a long sigh, keys jingling",
             [L("The owner" + OFF, MAN, "Okay. Fine. You can come.", "giving in, soft")])),

    M("m08", "Vibing Cat", "WHEN THE SPIN CYCLE", "HITS DIFFERENT", "phone",
      "A black-and-white tuxedo cat sits on top of a white front-loading washing machine in a small laundry room, "
      "eyes half closed, its head tilted forward mid-nod, the round glass door below showing spinning clothes.",
      "The washing machine shakes and thumps in a steady rhythm on its spin cycle, and the tuxedo cat sits up and "
      "nods its head in big, obvious, bouncy nods, down and up, down and up, exactly on every thump, the whole "
      "time from start to finish, eyes half closed, totally in the groove, its shoulders bouncing with each nod.",
      "a washing machine thumping in a steady rhythm, the drum whirring, a man whispering and giggling",
      [L("The owner" + OFF, MAN, "He's vibing. He's actually vibing.", "whispering, giggling")]),

    M("m09", "Huh Cat", "HUH?", "", "phone",
      "A cream-and-orange cat sits on a wooden floor with its head tilted sharply to one side, ears swivelled, eyes "
      "wide and confused, staring just off to the right of the viewer, a sofa behind.",
      "A recorded cat meow plays from a phone speaker off to the right. The cat tilts its head the other way, "
      "ears swivelling, looks right, looks left, then twists around to check behind itself, completely baffled.",
      "a recorded cat meow from a small phone speaker, played twice, a woman stifling laughter",
      [L("The owner" + OFF, WOMAN, "Who was that? Who's that?", "whispering, teasing")]),

    M("m10", "Pop Cat", "AH", "AHHHH", "phone",
      "A grey tabby cat sits on a white windowsill facing a closed window, its mouth wide open in a big round O, "
      "a fat grey pigeon standing on the outside ledge right on the other side of the glass, daylight.",
      "The tabby stays sitting on the inside windowsill the whole time and chatters at the pigeon through the "
      "closed glass, its jaw opening and snapping open and shut rapidly, tail twitching. The pigeon stays on the "
      "outside ledge, tilts its head and taps the glass once with its beak. The cat flinches, its ears flatten and "
      "it crouches low on the sill, still staring.",
      "rapid cat chattering clicks, a sharp tap of a beak on window glass, a startled cat chirp",
      []),

    M("m11", "Breaded Cat", "IN BREAD", "I TRUST", "phone",
      "A ginger cat lies on a kitchen counter with its face poking through a slice of white bread with the middle "
      "torn out, the crust framing its face like a picture frame, looking straight ahead completely unimpressed.",
      "The ginger cat holds its unimpressed stare through the bread slice, blinks slowly, then turns its head down "
      "and takes a big bite out of the crust around its own face, chewing calmly.",
      "a woman giggling, a cat chewing bread, a quiet kitchen",
      [L("The owner" + OFF, WOMAN, "He's eating his costume.", "giggling")]),

    M("m12", "Shark Vacuum Cat", "DUN DUN", "DUN DUN", "phone",
      "A grey tabby cat wearing a soft grey shark costume with a fin on top and a row of felt teeth around its face "
      "sits calmly on top of a round black robot vacuum on a kitchen tile floor, a small fluffy white dog standing "
      "a little way off staring at it.",
      "The robot vacuum glides slowly across the kitchen floor with the shark-costumed cat riding on top, perfectly "
      "still and expressionless. As it slides past, the little white dog backs away, barking at it.",
      "the humming whir of a robot vacuum, a small dog yapping, a woman laughing quietly",
      [],
      then=T("The robot vacuum bumps softly into a kitchen cabinet, turns slowly around and glides back the other "
             "way, the shark-costumed cat riding on top still completely expressionless.",
             "a soft plastic bump, the robot vacuum whirring, a small dog yapping",
             [L("The owner" + OFF, WOMAN, "He does this every single day.", "whispering, amused")])),

    M("m13", "Cats vs Cucumbers", "JUST EATING", "MINDING MY BUSINESS", "phone",
      "A grey tabby cat crouches on a kitchen floor eating from a metal food bowl with its head down, a long green "
      "cucumber lying on the tiles right behind its tail.",
      "The cat finishes a mouthful, turns its head, sees the cucumber right beside it, and instantly springs "
      "straight up off all four paws in fright with its back arched, lands a little further away still in the "
      "middle of the picture, tail puffed up like a bottle brush, and stares at the cucumber.",
      "a cat eating crunchy food, a startled yowl, paws skidding on tiles, a man bursting out laughing",
      []),

    M("m14", "Spinning Cat", "SPIN", "", "phone",
      "A grey-and-white cat with a round face sits on a wooden lazy-susan turntable in the middle of a dining table, "
      "deadpan face, eyes half closed, a man's hand resting on the edge of the turntable from the right edge of the frame.",
      "The man's hand gently turns the lazy susan and the cat rotates slowly in a full circle on it, perfectly still, "
      "its deadpan face sliding out of view and then coming back around to stare straight ahead again.",
      "the soft rumbling of a wooden turntable, a man trying hard not to laugh",
      [L("The owner" + OFF, MAN, "Sorry. I'm sorry. I'm so sorry.", "trying not to laugh")],
      then=T("The man's hand turns the lazy susan once more and the cat rotates slowly in another full circle, and "
             "when its face comes back around its eyes are closed, done with all of this.",
             "the soft rumbling of a wooden turntable, a man wheezing with laughter",
             [L("The owner" + OFF, MAN, "Okay, okay. Last one. Last one.", "wheezing")])),

    M("m15", "Big Floppa", "FLOPPA", "IS DISPLEASED", "phone",
      "A large caracal with sandy fur and long black ear tufts sits on a grey sofa in an apartment living room, "
      "staring at the viewer with a heavy-lidded, judging stare.",
      "The caracal holds its stare, its ear tufts twitching, opens its mouth in a low gravelly growl, then slowly "
      "flops over sideways onto the sofa cushions, turning its back on the viewer.",
      "a low gravelly caracal growl, the sofa cushions creaking, a quiet apartment",
      [L("The owner" + OFF, MAN, "Floppa. Dinner's ready.", "gently")]),

    M("m16", "Moo Deng", "BITE FIRST", "ASK QUESTIONS LATER", "zoo",
      "A tiny, wet, shiny baby pygmy hippo with pinkish-grey skin stands on a muddy concrete floor next to a "
      "zookeeper's black rubber boot, its little mouth wide open clamped on the toe of the boot, eyes fierce.",
      "The baby pygmy hippo chomps on the rubber boot, lets go, does an angry little bounce on all four stubby legs, "
      "snorts, and chomps on the boot again, wiggling its ears.",
      "a tiny hippo snort and squeak, rubber squeaking, splashing water, a man laughing",
      [L("The zookeeper" + OFF, KEEPER, "Ow! Okay, okay, you're tough, you're tough!", "laughing")]),

    M("m17", "Raccoon Party", "MIDNIGHT", "SNACK", "doorbell",
      "A raccoon stands upright on its hind legs on a front porch at night next to a metal cat food bowl, holding "
      "a handful of kibble in its little front paws close to its mouth, looking straight at the viewer.",
      "The raccoon munches kibble from its paws. When the voice comes out of the doorbell speaker it freezes "
      "mid-chew and stares straight into the lens, then slowly grabs another handful of kibble and keeps eating "
      "while still staring.",
      "kibble crunching, the doorbell speaker crackling, crickets",
      [L("The homeowner" + OFF, MAN, "Hey! Hey! That's the cat's food!", "through a crackly doorbell speaker, outraged")],
      then=T("The raccoon keeps chewing with its eyes locked on the lens, then picks up the whole bowl in both paws "
             "and waddles away on its hind legs off the edge of the porch.",
             "the metal bowl scraping, kibble rattling, crickets",
             [L("The homeowner" + OFF, MAN, "Are you serious right now?", "through a crackly doorbell speaker, in disbelief")])),

    M("m18", "Dramatic Chipmunk", "", "", "zoo",
      "A prairie dog stands up in a sandy zoo enclosure, its body facing left, small paws held to its chest, a "
      "rocky burrow behind it.",
      "The prairie dog suddenly whips its head around to stare straight at the viewer with wide, intense eyes and "
      "holds the stare completely still.",
      "a quiet zoo, distant children, wind",
      [], sec=5, sting=True),

    M("m19", "O RLY?", "O RLY?", "YA RLY", "zoo",
      "A white snowy owl with yellow eyes sits on a thick branch in a zoo aviary, a mouse tail hanging out of the "
      "corner of its beak, staring straight at the viewer.",
      "The snowy owl stays perched upright on the branch, its body still. It slowly tilts only its round head to "
      "one side, keeping its big yellow eyes locked on the viewer, blinks once slowly, then slurps the mouse tail "
      "into its beak and gulps.",
      "a soft owl hoot, wind through an aviary, a woman gasping",
      [L("The keeper" + OFF, TOURIST, "Did you just eat the whole thing?", "shocked")]),

    M("m20", "Socially Awkward Penguin", "WAVES AT THE GROUP", "THEY WEREN'T WAVING AT ME", "wild",
      "A single Adelie penguin waddles toward a group of six penguins standing together on a rocky snowy shore, "
      "flippers slightly raised, the group facing away, grey sea behind.",
      "The single penguin waddles up to the group. The whole group turns their heads together and stares at it in "
      "silence. The penguin stops, freezes, then turns around and waddles quickly back the way it came.",
      "wind, waves, the patter of penguin feet on rocks, one awkward little penguin squawk",
      []),

    M("m21", "Pancake Bunny", "BALANCE", "PERFECTED", "phone",
      "A small grey bunny sits perfectly still on a white table with a small round golden pancake balanced flat "
      "on top of its head between its ears, a single strawberry on top of the pancake.",
      "The same grey bunny sits perfectly still the whole time with the pancake still balanced on its head and its "
      "ears standing straight up. Only its nose twitches and its eyes slowly roll upward toward the pancake. The "
      "strawberry slowly rolls off the edge of the pancake and drops onto the table with a tiny bounce. The "
      "bunny's nose twitches once more.",
      "soft nose snuffles, a pancake flopping onto the table, a woman groaning then laughing",
      [L("The owner" + OFF, WOMAN, "Nooo. So close.", "groaning, laughing")]),

    M("m22", "Hello, Yes, This Is Dog", "HELLO?", "YES, THIS IS DOG", "phone",
      "A yellow Labrador sits at a desk with a beige corded landline telephone receiver held against its ear by "
      "its paw, mouth open, looking slightly to the side as if listening, the phone base on the desk.",
      "The Labrador pants into the receiver as a tinny voice talks out of it. It tilts its head at the voice, then "
      "lets out one loud single bark straight into the receiver, and the receiver drops out of its paw onto the desk.",
      "a tinny voice from the receiver, a dog panting, one loud bark, the receiver clattering on the desk",
      [L("The caller from the phone" + OFF, TINNY, "Hello, we've been trying to reach you about your car's extended warranty.",
         "chirpy, scripted")],
      then=T("The Labrador looks down at the receiver lying on the desk, then slowly lays its chin down flat on top "
             "of it and closes its eyes.",
             "a tinny voice from the receiver, a dog sighing",
             [L("The caller from the phone" + OFF, TINNY, "Hello? Sir? Are you still there?", "chirpy, muffled")])),

    M("m23", "Nobody Knows You're a Dog", "ON THE INTERNET", "NOBODY KNOWS YOU'RE A DOG", "phone",
      "A brown mixed-breed dog sits in an office chair at a home desk, both front paws resting on a computer "
      "keyboard, facing a glowing monitor, seen from behind and slightly to the side, a doorway on the left.",
      "The view never moves: the dog stays in the same place in the frame, in the chair at the monitor. It taps at "
      "the keyboard with one paw, then the other. When the man's voice comes from behind the viewer the dog freezes, "
      "slowly lifts its paws off the keyboard, and looks back over its shoulder with its ears flat. The doorway "
      "stays empty and the dog is the only one in the room the whole time.",
      "paws tapping on a keyboard, a computer chime, a man's voice from off screen",
      [L("The owner" + OFF, MAN, "Who ordered forty pounds of bacon?", "stunned, holding a receipt")],
      then=T("The dog stares back over its shoulder, ears flat, then very slowly turns back to the keyboard and "
             "taps one more key with its paw.",
             "a single keyboard tap, a computer chime, a stunned silence",
             [L("The owner" + OFF, MAN, "Did you just order more?", "in disbelief")])),

    M("m24", "Business Cat", "I SCHEDULED A MEETING", "ABOUT MY LACK OF TREATS", "phone",
      "A grey British shorthair cat wearing a small navy necktie sits upright behind a desk with an open laptop "
      "facing it, the laptop screen showing a grid of video-call tiles, a mug and a pen on the desk.",
      "The cat in the tie stares at the laptop. It lifts a paw and pushes the pen slowly off the desk, then steps "
      "forward and sits right down on the laptop keyboard.",
      "voices from a laptop video call, a pen dropping, a rapid string of keyboard beeps",
      [L("A coworker from the laptop" + OFF, CALL, "Mark, you're on mute. Mark? Is that a cat?", "patient, then confused")],
      then=T("The cat in the tie lies down across the laptop keyboard, curls its tail around itself and closes its "
             "eyes, the keyboard beeping under it.",
             "a string of keyboard beeps, a laptop call",
             [L("A coworker from the laptop" + OFF, CALL, "Okay. I guess the meeting's over.", "resigned")])),

    M("m25", "Courage Wolf", "HOWL AT THE MOON", "WITH CONVICTION", "wild",
      "A large grey wolf stands on a snowy ridge at dusk, chest out, head raised toward the sky, mouth just "
      "opening to howl, pine trees and a pale moon behind.",
      "The wolf throws its head back and lets out a long, majestic, deep howl that echoes across the snow, then its "
      "voice suddenly cracks into a high squeaky yip. It closes its mouth, lowers its head and looks around.",
      "a deep majestic wolf howl echoing, then a ridiculous squeaky voice crack, wind over snow",
      []),

    M("m26", "Ceiling Cat", "CEILING CAT", "IS WATCHING", "phone",
      "A ginger cat's head pokes down through a square hole in a white ceiling where a ceiling panel is missing, "
      "looking straight down at the viewer, the frame looking up at the ceiling of a hallway.",
      "The ginger cat stares down through the hole, blinks slowly, then slowly pulls its head back up into the "
      "darkness until it disappears. A moment later one ginger paw reaches down out of the hole and swipes at the air.",
      "a cat chirp from inside the ceiling, a dusty creak, a woman's voice",
      [L("The owner" + OFF, WOMAN, "How did you even get up there?", "baffled, looking up")],
      then=T("The paw slips back up into the hole, and a moment later the ginger cat's head pokes back down through "
             "the hole and stares straight down at the viewer again.",
             "a dusty creak, a cat chirp, a woman's voice",
             [L("The owner" + OFF, WOMAN, "Please come down. Please.", "begging")])),

    M("m27", "I Can Has Cheezburger?", "I CAN HAS", "CHEEZBURGER?", "phone",
      "A chubby grey cat with a wide happy face sits on a kitchen counter next to a white plate with a big "
      "cheeseburger on it, looking straight at the viewer with an innocent grin.",
      "The grey cat keeps its innocent eyes locked on the viewer and, without looking down, slowly drags the plate "
      "with the cheeseburger toward itself with one paw, a little at a time.",
      "the plate sliding on the counter, a man's voice, a fridge humming",
      [L("The owner" + OFF, MAN, "No. Absolutely not. I can see you.", "firm, then cracking up")],
      then=T("With the plate now right in front of it, the grey cat leans down and licks the melted cheese on the "
             "edge of the cheeseburger, still glancing up at the viewer.",
             "small cat licks, a fridge humming, a man's voice",
             [L("The owner" + OFF, MAN, "That's it. That's his burger now.", "giving up")])),

    M("m28", "Sad Hamster", "WHEN THEY SAY", "THE BOWL IS STILL FULL", "phone",
      "A small golden hamster sits on wood shavings in its cage with huge, sad, glistening black eyes, its cheeks "
      "already puffed out, holding a sunflower seed in its tiny paws next to a full ceramic food bowl.",
      "The hamster stuffs the sunflower seed into its cheek, grabs another from the bowl and stuffs it in too, its "
      "cheeks getting even rounder, staring up with sad eyes the whole time.",
      "tiny crunching and rustling of wood shavings, a woman's voice",
      [L("The owner" + OFF, WOMAN, "Buddy. You have a whole bowl.", "gently, amused")]),

    M("m29", "Capybara", "OK I", "PULL UP", "wild",
      "A capybara sits chin-deep in a steaming outdoor hot spring with a round yellow yuzu fruit balanced on its "
      "head, eyes half closed, more yuzu floating in the water, a small duck paddling right next to it.",
      "The capybara sits perfectly calm in the steaming water. The little duck paddles up and hops onto its back. "
      "The capybara does not react at all and slowly closes its eyes.",
      "water lapping, a duck quacking softly, steam hissing, birds",
      []),

    M("m30", "Walter", "WALTER", "", "phone",
      "Seen from inside a house through a closed sliding glass patio door: a white bull terrier standing outside "
      "on the deck presses its long egg-shaped nose hard against the glass, the nose squished flat and pale against "
      "the pane with a foggy smudge of breath around it, the glass reflecting a little of the room, its small eyes "
      "staring straight in, its face filling the middle of the picture, a sunny backyard lawn behind it.",
      "The bull terrier keeps its nose pressed on the glass and slowly slides its face down the glass with a long "
      "squeak, leaving a wet smear, until only its eyes peer over the bottom of the frame.",
      "a long rubbery squeak of a wet nose on glass, a man's voice",
      [L("The owner" + OFF, MAN, "Walter. Walter, no.", "flat, tired")]),

    M("m31", "Sneezing Panda", "", "ACHOO", "zoo",
      "A mother giant panda sits on the grass of a zoo enclosure chewing a stalk of bamboo, a tiny baby panda "
      "lying on the grass beside her, both seen side-on.",
      "The mother panda chews her bamboo. The baby panda's face scrunches up and it lets out a surprisingly loud "
      "sneeze. The mother panda flinches and freezes mid-chew, the bamboo stalk hanging out of her mouth, still "
      "sitting in the same spot, and slowly turns her head to stare down at the baby in shock.",
      "bamboo crunching, a tiny but very loud sneeze, a startled grunt, visitors laughing",
      []),

    M("m32", "Screaming Goat", "GOOD MORNING", "AAAAAAAAH", "phone_out",
      "A brown-and-white goat stands at a wooden farm fence at sunrise, head up, looking straight at the viewer, "
      "a red barn and a muddy yard behind.",
      "The goat opens its mouth wide and lets out a long, loud, shockingly human-sounding scream, stops, looks "
      "around, then screams again.",
      "a goat screaming like a person, a rooster in the distance, a farmer's voice",
      [L("The farmer" + OFF, FARMER, "Good morning, Gary.", "flat, cheerful")],
      then=T("The goat closes its mouth and stares at the viewer, chewing slowly.",
             "the goat chewing, a rooster, morning birds",
             [L("The farmer" + OFF, FARMER, "Yeah. Same, buddy. Same.", "deadpan")], sec=5)),

    M("m33", "Otters Holding Hands", "DON'T", "LET GO", "zoo",
      "Two sea otters float on their backs side by side in calm blue water, holding each other's small front paws, "
      "eyes closed, sleepy.",
      "The view never moves and both otters stay floating on their backs in the middle of the picture. Their paws "
      "slowly slip apart and a little gap of water opens between them. One otter opens its eyes, reaches across "
      "and takes the other's paw again, and they both close their eyes and settle.",
      "gentle water lapping, soft otter squeaks, visitors going aww",
      []),

    M("m34", "Shoebill", "", "", "zoo",
      "A tall grey shoebill stork with its enormous clog-shaped bill stands in a marsh enclosure, staring straight "
      "at the viewer with pale, unblinking eyes.",
      "The shoebill stares without blinking, then suddenly rattles its huge bill open and shut very fast, making a "
      "loud machine-gun clattering noise, then stops and slowly bows its head.",
      "a loud rapid bill clattering like a machine gun, a quiet marsh, a man whispering",
      [L("The visitor" + OFF, MAN, "I think... he likes you?", "whispering, terrified")]),

    M("m35", "Surprised Kitty", "TICKLE", "TICKLE", "phone",
      "A tiny grey kitten lies on its back on a soft beige blanket, belly up, front paws curled at its chest, a "
      "woman's fingertips reaching in from the right edge of the frame toward its belly.",
      "The woman's fingertips gently tickle the kitten's belly. The kitten throws both front paws up into the air "
      "with its mouth wide open in surprise and holds them there, then curls them back. She tickles again and the "
      "paws shoot up again.",
      "a tiny squeaky kitten mew, a woman giggling",
      []),

    M("m36", "Cat Smells the Sock", "WHEN YOU SMELL", "THE GYM SOCK", "phone",
      "A tabby cat on a living-room carpet sniffs a crumpled white sock lying on the floor, its nose touching it.",
      "The tabby sniffs the sock, then pulls its head back with its mouth hanging open in a frozen, horrified "
      "grimace, staring into space. It slowly leans in, sniffs again, and recoils even further with its mouth open.",
      "cat sniffing, a man's voice, a quiet room",
      [L("The owner" + OFF, MAN, "They're not that bad!", "offended")]),

    M("m37", "Bingus", "BINGUS", "IS COLD", "phone",
      "A pink hairless sphynx cat with big ears and wrinkled skin sits wrapped tightly in a fluffy cream blanket "
      "like a burrito on a sofa, only its wrinkly head poking out, staring at the viewer.",
      "A woman's hand comes in from the right and lifts the edge of the blanket. The sphynx narrows its eyes, "
      "opens its mouth in a long, raspy, offended meow, and the hand quickly tucks the blanket back.",
      "a raspy hoarse cat meow, blanket rustling, a woman's voice",
      [L("The owner" + OFF, WOMAN, "Okay, okay. Sorry, Your Majesty.", "apologetic, amused")]),

    M("m38", "Seal of Approval", "SEAL OF", "APPROVAL", "zoo",
      "A grey harbour seal lies on the wet rock edge of a pool, propped up on its front flippers, looking straight "
      "at the viewer with big dark eyes and long whiskers.",
      "The seal looks at the viewer, slowly claps its front flippers together twice, then rolls sideways off the "
      "rock and belly-flops into the pool with a huge splash that sprays water toward the viewer.",
      "two wet flipper slaps, a big belly-flop splash, water spraying, a man's voice then a yelp",
      [L("The trainer" + OFF, MAN, "So, what do you think of my new haircut?", "hopeful")],
      then=T("The water settles and the seal's head pops up out of the pool, only its head above the surface, "
             "staring at the viewer with big dark eyes.",
             "water dripping, gentle ripples, a man's voice",
             [L("The trainer" + OFF, MAN, "Okay. I'll grow it out.", "dripping wet, deflated")], sec=5)),

    M("m39", "This Is Fine", "THIS IS", "FINE", "phone",
      "A golden retriever wearing a small black bowler hat sits calmly on a chair at a kitchen table with a mug "
      "of coffee in front of it, a toaster on the counter behind it with thick grey smoke rising out of it.",
      "Grey smoke keeps rising from the toaster behind the dog. A smoke alarm starts beeping. The golden retriever "
      "sits perfectly calm in its bowler hat, slowly blinks, and licks its lips.",
      "a smoke alarm beeping, a toaster crackling, a man rushing in panic",
      [L("The owner" + OFF, MAN, "The toast! Oh my god, the toast!", "panicking")],
      then=T("The golden retriever stays perfectly calm in its bowler hat and slowly leans down to sniff the "
             "coffee mug while the smoke drifts behind it.",
             "the smoke alarm still beeping, a window being shoved open, a man coughing",
             [L("The owner" + OFF, MAN, "You could have barked!", "coughing, exasperated")])),

    M("m40", "If I Fits, I Sits", "IF I FITS", "I SITS", "phone",
      "A very fat, round orange tabby cat stands on a living-room floor with its four paws crammed into a tiny "
      "shallow cardboard shoebox lid that is only as big as the cat's paws, the cat's huge body towering far above "
      "the little box, its big belly hanging over all four edges, staring determinedly at the viewer.",
      "The fat orange cat slowly lowers itself to sit down in the tiny box, its body squishing and spilling over "
      "all four sides, the cardboard bulging, until it is settled with a satisfied look.",
      "cardboard creaking and tearing slightly, a woman laughing",
      [L("The owner" + OFF, WOMAN, "It does not fit, buddy.", "laughing")]),

    M("m41", "Laughing Horse", "WHY DID THE CHICKEN", "CROSS THE ROAD", "phone_out",
      "A brown horse with a white blaze puts its head over a wooden stable door, ears forward, looking at the viewer.",
      "The horse listens, then curls its upper lip way up showing all its big teeth in a huge goofy grin, lifts its "
      "head and lets out a loud whinny that sounds like laughter, then curls its lip again.",
      "a loud whinny like laughter, hooves shuffling on straw, a man's voice",
      [L("The owner" + OFF, MAN, "To get to the other side. It wasn't that funny!", "flat, then laughing")]),

    M("m42", "Cat Jump Fail", "I HAVE CALCULATED", "THE JUMP", "phone",
      "A black cat crouches on the arm of a sofa, wiggling its back end, eyes locked on a tall bookshelf a metre "
      "and a half away, ready to jump.",
      "The view never moves: the sofa and the bookshelf stay exactly where they are in the frame. The black cat "
      "wiggles its back end, leaps, falls short, its front paws catching the edge of one shelf, hangs there "
      "scrabbling for a second, then drops onto the carpet in front of the bookshelf, sits up and licks its "
      "shoulder as if nothing happened.",
      "claws scrabbling on wood, a thud, books wobbling, a woman gasping then howling with laughter",
      [],
      then=T("The black cat stops licking its shoulder and slowly turns its head to glare straight at the viewer.",
             "a woman trying to stop laughing",
             [L("The owner" + OFF, WOMAN, "I'm sorry! I'm sorry, I didn't see anything!", "laughing")], sec=5)),

    M("m43", "Kangaroo Standoff", "YOU WANT", "THE BUCKET?", "zoo",
      "A huge old male red kangaroo, famous for being enormously muscular, stands tall and upright on its hind "
      "legs and thick tail in a dusty outback sanctuary, close to the viewer and filling most of the picture, "
      "with massive bulging forearms and biceps, a wide heavily muscled chest and shoulders like a bodybuilder, "
      "short reddish fur showing every muscle, holding a dented metal feed bucket against its chest with both "
      "front paws, staring at the viewer.",
      "The buff kangaroo stares, slowly flexes its big arms as it squeezes the bucket a little flatter, then uses "
      "one paw to scratch its chest, unbothered.",
      "metal crumpling, a low kangaroo grunt, flies buzzing, a man's voice",
      [L("The zookeeper" + OFF, KEEPER, "Mate. Mate, give it back.", "nervous")]),

    M("m44", "Monkey Looks Away", "", "", "phone_out",
      "A macaque monkey sits on a stone wall at a tourist spot wearing a pair of women's oversized sunglasses, "
      "looking straight at the viewer, temple trees behind.",
      "The macaque in the sunglasses holds eye contact, then slowly and awkwardly looks to the side, then looks "
      "back for a second, then looks away again, frozen.",
      "birds, distant tourists, a woman's voice",
      [L("The tourist" + OFF, TOURIST, "Are those my sunglasses?", "sweetly suspicious")],
      then=T("The macaque keeps looking away, then slowly reaches up and pushes the sunglasses up onto the top of its "
             "head like a headband, still not looking at the viewer.",
             "birds, distant tourists, a woman's voice",
             [L("The tourist" + OFF, TOURIST, "They were eighty pounds!", "outraged")], sec=5)),

    M("m45", "Sad Banana Cat", "WHY AM I", "A BANANA", "phone",
      "A small white cat sits on a bed wearing a bright yellow banana costume hood with only its face showing, "
      "big watery eyes, mouth slightly open.",
      "The cat in the banana hood opens its mouth and lets out a long, wailing, heartbroken cry, pauses, then "
      "wails again even louder.",
      "a long wailing cat cry, twice, a woman's voice",
      [L("The owner" + OFF, WOMAN, "It's just for one picture!", "pleading, laughing")]),

    M("m46", "Party Parrot", "", "", "phone",
      "A white sulphur-crested cockatoo stands on the back of a kitchen chair, its yellow crest raised, head "
      "bowed forward mid-headbang.",
      "A man beatboxes off-screen and the cockatoo headbangs in time, bobbing its head up and down, kicking one "
      "foot out, crest flaring, spinning around once on the chair back.",
      "a man beatboxing, the cockatoo screeching happily in rhythm, claws on the chair",
      []),

    M("m47", "Pizza Rat", "NEW YORK", "DINNER PLANS", "phone_out",
      "A brown rat drags a whole slice of cheese pizza in its mouth down a dirty concrete subway staircase, the "
      "slice twice its size, a metal handrail on the side.",
      "The rat drags the pizza slice down one step, hops down, tugs again, and pulls it down the next step, "
      "never letting go.",
      "a subway train rumbling below, footsteps echoing, a man's voice",
      [L("A commuter" + OFF, MAN, "Respect. Honestly, respect.", "mumbling, impressed")]),

    M("m48", "I Have No Idea What I'm Doing", "I HAVE NO IDEA", "WHAT I'M DOING", "phone",
      "A black Labrador wearing clear safety goggles sits at a kitchen table set up like a chemistry lab, glass "
      "beakers and flasks of coloured liquid in front of it, one big flask of blue liquid right under its nose.",
      "The Labrador in goggles sniffs the blue flask. The flask suddenly fizzes and white foam erupts up out of it "
      "and spills over the table. The dog jerks its head back, ears up, and stares at the foam.",
      "a loud fizzing whoosh, foam bubbling, a dog's startled woof, a woman laughing",
      []),

    M("m49", "Corgi Sploot", "WE'RE GOING", "TO THE VET", "phone",
      "A corgi lies flat on its belly on a wooden floor in a full sploot, back legs stretched straight out behind "
      "it, chin flat on the floor, a leash clipped to its collar running out of the frame.",
      "The leash pulls gently and the splooted corgi does not get up at all; its whole flat body slides slowly "
      "across the wooden floor, legs still stretched out, chin on the floor, staring ahead.",
      "a furry body sliding on a wooden floor, a man's voice",
      [L("The owner" + OFF, MAN, "Come on. Come on, buddy. Get up.", "pleading")],
      then=T("The corgi keeps lying perfectly flat and lets out a long, dramatic groan, still sliding slowly.",
             "a long dramatic dog groan, wood squeaking",
             [L("The owner" + OFF, MAN, "It's just a check-up!", "exasperated")], sec=5)),

    M("m50", "Dog Shaming", "I ATE THE", "TOILET PAPER", "phone",
      "A brown-and-white beagle sits in a hallway surrounded by shredded white toilet paper all over the floor, a "
      "bit stuck to its ear, eyes squeezed into guilty slits, lips pulled back in a sheepish toothy grin, ears flat "
      "back, head lowered.",
      "The beagle keeps grinning guiltily with its ears back, lowers itself down onto the shredded paper, and rolls "
      "slowly onto its back with its belly up and its paws curled.",
      "paper rustling, a little whine, a woman's voice",
      [L("The owner" + OFF, WOMAN, "Did you do this? Look at me. Did you do this?", "stern, cracking")],
      then=T("The beagle stays lying belly-up in the shredded paper in the same spot, its head and body still, "
             "only its tail wagging along the floor and sweeping paper bits, its guilty grin never changing.",
             "a tail thumping on the floor, paper rustling, a sigh",
             [L("The owner" + OFF, WOMAN, "Don't you dare be cute right now.", "giving up, laughing")], sec=5)),

    M("m51", "Got Any Grapes?", "GOT ANY", "GRAPES?", "phone_out",
      "A white duck stands in front of a small wooden lemonade stand in a sunny front yard, looking up at a jug of "
      "lemonade and paper cups on the stand.",
      "The white duck stays in the middle of the picture the whole time. It stares up at the stand and quacks "
      "once. A man's hand reaches in and taps the jug. The duck tilts its head, quacks again, then turns half away "
      "in a huff and takes two small steps, still in the middle of the picture.",
      "a duck quacking, birds, a man's voice",
      [L("The lemonade man" + OFF, MAN, "We've only got lemonade.", "polite")],
      then=T("The same white duck stops, turns straight back to the stand, looks up and quacks once more, very "
             "insistent, staying in the middle of the picture.",
             "a single insistent quack, birds",
             [L("The lemonade man" + OFF, MAN, "Still no grapes.", "patient")], sec=5)),

    M("m52", "Longcat", "LONGCAT IS", "LOOOOOONG", "phone",
      "A slim white cat is held up under its front legs by a man's two hands coming down from the top edge of "
      "the picture, in a living room, the cat hanging down in a very long stretched-out dangle, its back paws "
      "still touching the floor, deadpan face.",
      "The man lifts his hands higher and higher, and the white cat just keeps dangling longer and longer, its "
      "back paws still resting on the floor, completely calm and deadpan.",
      "a man laughing in disbelief, a quiet room",
      [L("The owner" + OFF, MAN, "How are you still going?", "laughing in disbelief")]),

    M("m53", "Llama Drama", "SAY", "CHEESE", "zoo",
      "A shaggy white llama stands at a wooden farm fence chewing, its face close to the viewer, ears back, "
      "a grassy petting farm behind.",
      "The llama chews, its ears go flat back, it lifts its chin and spits a big wet splat of green grass mush "
      "straight at the viewer, the spit hitting the lens and running down it.",
      "a llama chewing, a wet spitting splat, a woman shrieking then laughing",
      [L("The tourist" + OFF, TOURIST, "Smile! Ooh, come on, smile!", "sing-song, then shrieking")],
      then=T("The llama keeps chewing calmly behind the green spit smeared on the lens, looking pleased with itself.",
             "a llama chewing, a woman laughing and gagging",
             [L("The tourist" + OFF, TOURIST, "It's in my mouth! It's in my mouth!", "shrieking, laughing")], sec=5)),

    M("m54", "Peace Was Never an Option", "PEACE WAS", "NEVER AN OPTION", "phone_out",
      "A big white farm goose stands in a park path with its wings spread wide and its neck stretched forward, "
      "beak open, hissing straight at the viewer, a pond behind.",
      "The view holds still and the pond stays behind. The goose stays on the path in the middle of the picture, "
      "its wings held wide open and frozen in place, hissing with its beak wide open, and stomps slowly toward the "
      "viewer, step by step, neck stretched low, honking, getting closer and bigger in the frame.",
      "furious goose hissing and honking, flapping wings, a man yelling, running footsteps on gravel",
      [L("The man filming" + OFF, MAN, "No no no no no! I don't have any bread!", "panicking, running")],
      then=T("The goose stops in the middle of the path, folds its wings, and stands tall staring at the viewer, "
             "victorious, then lets out one final honk.",
             "one loud honk, a man panting hard, ducks on the pond",
             [L("The man filming" + OFF, MAN, "Okay. You win. You win.", "out of breath")], sec=5)),
]
