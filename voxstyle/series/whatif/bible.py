"""DEXTER: WHAT IF? - the series bible: worlds, voices, the 10 Dexter moments and the 30 episode scripts.

Script DSL (one line each):
  @set_name cast:L cast:R ...    new shot on a set; positions L / C / R (pose with name/pose, e.g. deb/shock:L)
  name: text                     dialogue (name/pose: text for a pose; a speaker not on stage is heard off-screen)
  vo: text                       Dexter's inner monologue (red page, dark close-up) - its own shot
  th name: text                  talking-head interview shot (mockumentary frame)
  close name/pose: text          one-person close-up shot
  +prop                          a prop sticker pops onto the current shot
  [laugh] [laugh big] [laugh small] [ooh] [aww] [gasp]   audience reactions
  [look name]                    a silent look into the camera (close-up, ~1.3 s)
  [zoom name]                    a snap zoom onto someone, silent (~1.1 s)
  [stamp TEXT]                   a rubber stamp slams onto the shot
  [beat 0.6]                     silence
  {bleep}                        inside a line: the rest of the word is bleeped
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

SERIES = "DEXTER: WHAT IF?"

WORLDS = {
    "o": {"name": "THE OFFICE", "header": "DEXTER × THE OFFICE", "q": "WHAT IF DEXTER\nWAS IN\nTHE OFFICE?",
          "dexter": "dexter_office", "style": "mock", "bg": (243, 236, 222)},
    "b": {"name": "THE BIG BANG THEORY", "header": "DEXTER × THE BIG BANG THEORY", "q": "WHAT IF DEXTER\nLIVED ACROSS\nTHE HALL?",
          "dexter": "dexter", "style": "multicam", "bg": (243, 236, 222)},
    "a": {"name": "AVENGERS", "header": "DEXTER × AVENGERS", "q": "WHAT IF DEXTER\nJOINED\nTHE AVENGERS?",
          "dexter": "dexter_hero", "style": "comic", "bg": (243, 236, 222)},
}

# edge-tts voice, rate, pitch
VOICES = {
    "dexter": ("en-US-AndrewMultilingualNeural", "-4%", "-2Hz"),
    "deb": ("en-US-AvaNeural", "+10%", "+0Hz"),
    "doakes": ("en-US-GuyNeural", "+4%", "-12Hz"),
    "harry": ("en-US-ChristopherNeural", "-10%", "-8Hz"),
    "brian": ("en-US-RogerNeural", "+4%", "+0Hz"),
    "trinity": ("en-US-SteffanNeural", "-10%", "-4Hz"),
    "miguel": ("en-AU-WilliamMultilingualNeural", "+0%", "-6Hz"),
    "hannah": ("en-US-EmmaNeural", "-6%", "+0Hz"),
    "laguerta": ("en-US-MichelleNeural", "+4%", "-2Hz"),
    "masuka": ("en-NZ-MitchellNeural", "+10%", "+6Hz"),
    "mitch": ("en-US-BrianMultilingualNeural", "+10%", "+4Hz"),
    "dwayne": ("en-US-EricNeural", "+8%", "-2Hz"),
    "tim": ("en-CA-LiamNeural", "+0%", "+0Hz"),
    "angie": ("en-US-JennyNeural", "+4%", "+6Hz"),
    "sheldrick": ("en-GB-ThomasNeural", "+14%", "+6Hz"),
    "lenny": ("en-US-BrianNeural", "+8%", "+6Hz"),
    "pennie": ("en-US-AriaNeural", "+6%", "+2Hz"),
    "howie": ("en-US-RogerNeural", "+10%", "+14Hz"),
    "stork": ("en-GB-RyanNeural", "+10%", "+0Hz"),
    "captain": ("en-US-EricNeural", "-2%", "-6Hz"),
    "thorvald": ("en-GB-ThomasNeural", "-6%", "-16Hz"),
    "biggreen": ("en-US-GuyNeural", "-18%", "-30Hz"),
    "furry": ("en-ZA-LukeNeural", "-2%", "-10Hz"),
}

NAMES = {"dexter": "DEXTER", "deb": "DEB", "doakes": "DOAKES", "harry": "HARRY", "brian": "BRIAN", "trinity": "ARTHUR",
         "miguel": "MIGUEL", "hannah": "HANNAH", "laguerta": "LAGUERTA", "masuka": "MASUKA", "mitch": "MITCH",
         "dwayne": "DWAYNE", "tim": "TIM", "angie": "ANGIE", "sheldrick": "SHELDRICK", "lenny": "LENNY",
         "pennie": "PENNIE", "howie": "HOWIE", "stork": "TONY STORK", "captain": "CAPTAIN PATRIOT",
         "thorvald": "THORVALD", "biggreen": "BIG GREEN", "furry": "DIRECTOR FURRY"}

# lower-third titles in the talking heads
TITLES = {"dexter": "BLOOD SPATTER ANALYST", "mitch": "REGIONAL MANAGER", "dwayne": "ASSISTANT TO THE REGIONAL MANAGER",
          "tim": "SALES", "angie": "ACCOUNTING", "doakes": "SECURITY", "miguel": "CLIENT", "trinity": "ACCOUNTING, 30 YEARS",
          "hannah": "LANDSCAPING", "deb": "DEXTER'S SISTER", "brian": "CORPORATE"}

# the 10 moments (the spine of every world), from the series' most-ranked scenes
MOMENTS = [
    ("THE CODE", "SEASON 1 · THE PILOT"),
    ("THE ICE TRUCK KILLER", "SEASON 1"),
    ("THE BAY HARBOR BUTCHER", "SEASON 2"),
    ("SURPRISE", "SEASON 2 · DOAKES"),
    ("THE FRIEND", "SEASON 3 · MIGUEL PRADO"),
    ("HELLO, DEXTER MORGAN", "SEASON 4 · TRINITY"),
    ("HUNGRY MAN", "SEASON 4 · THANKSGIVING"),
    ("OH MY GOD", "SEASON 6 · THE CHURCH"),
    ("THE POISONER", "SEASON 7 · HANNAH"),
    ("THE LUMBERJACK", "SEASON 8 · THE ENDING"),
]

EPS = {}

# =====================================================================================  THE OFFICE (mockumentary)
EPS["o01"] = """
@set_bullpen mitch:L dexter:R
mitch: Everybody, this is Dexter! New guy, from Miami. He's a blood spatter analyst!
th dwayne: We are a paper company. Why do we need a blood spatter analyst?
[laugh small]
@set_bullpen mitch:L dexter:R
mitch: Dexter, tell everybody a fun fact about yourself.
dexter: I like to keep things... neat.
mitch: That's what she said!
[laugh]
vo: My father taught me a code. Only hurt people who deserve it. Never get caught. And never, ever tell Mitch anything.
[laugh small]
th mitch: I put him on the birthday committee. He said he'd rather handle the cake alone. In plastic.
[laugh]
@set_bullpen dexter:C
+slides
dexter: Every slide is a memory. One drop per... client.
th tim: He keeps a box of blood slides in the air conditioner. Honestly? Best hire we've ever made.
[look tim]
[laugh big]
"""

EPS["o02"] = """
@set_bullpen angie:L dexter:R
angie: Somebody put a doll's head in the break room freezer.
+doll
dexter: That's actually beautiful work. No blood. Very clean.
[laugh]
th dwayne: Doll parts. On ice. No fingerprints. This is the work of a professional. I have suspected Tim for years.
[laugh]
@set_bullpen tim:L dwayne:R
tim: It wasn't me, Dwayne.
dwayne: That's exactly what the Ice Truck Killer would say.
[laugh small]
vo: Taped to the freezer was a note. Do you want to play? Someone here knows me. Someone gets me.
th brian: Hi! I'm Brian, from Corporate. New guy. Also his brother. He doesn't know that part yet.
[ooh]
@set_conf mitch:L brian:R
mitch: Brian is going to be my new best friend!
th dexter: Every serial killer wants a brother. Nobody wants a brother in H R.
[laugh big]
"""

EPS["o03"] = """
@set_conf mitch:C
mitch: Bad news, everyone. Somebody has been dumping trash bags in the Scranton reservoir. Thirty of them.
+bag
th dexter: Thirty one. Not that I'm counting.
[laugh]
@set_conf mitch:L dwayne:R
dwayne: The press calls him the Bay Harbor Butcher. Scranton has no harbor. Which means he is not local.
[look tim]
[laugh]
mitch: We need a team name to catch him. The Scranton Stranglers!
dexter: Maybe something less... accurate.
[laugh big]
vo: Thirty bags. Every one of them a monster. And now my boss was throwing a fundraiser to catch me.
th mitch: We raised four hundred dollars. And a lot of awareness. About bags.
[laugh]
@set_bullpen angie:L dexter:R
angie: Dexter, why do you buy so many trash bags?
dexter: I'm very... pro recycling.
[laugh]
"""

EPS["o04"] = """
th doakes: I'm Doakes. Security. I've watched that man for six months. He eats lunch alone. He smiles with no teeth. Something is wrong with him.
[laugh small]
th dwayne: Finally. Someone who sees it. Doakes and I have formed an alliance.
@set_bullpen doakes:L dexter:R
dexter: Morning, Doakes. Donut?
+donuts
doakes: I don't eat your donuts, Morgan. Nobody knows where they come from.
[laugh]
vo: Doakes followed me everywhere. The copier. The parking lot. The men's room. It was almost flattering.
@set_bullpen dexter:C
[beat 0.7]
close doakes/yell: Surprise, mother{bleep}!
[laugh big]
th mitch: He jumped out of the supply closet at the Christmas party. Best surprise party we have ever had.
[laugh]
th dexter: I locked Doakes in a cabin in the woods. Mitch calls it a team building retreat.
[laugh]
"""

EPS["o05"] = """
@set_conf mitch:L miguel:R
mitch: Everyone, this is Miguel. Our biggest client. Be cool. Be cool!
th miguel: Dexter and me? We're brothers now. We share everything. Secrets. Lunch. The Code.
[ooh]
@set_bullpen dexter:L miguel:R
miguel: Teach me, Dexter. I want to take somebody out.
dexter: That's not how the Code works.
miguel: What about the guy from the warehouse?
[laugh]
vo: Miguel didn't want justice. He wanted a hobby. And worse, he kept bringing me lunch.
[laugh small]
th dwayne: Miguel has a list. I am on the list, as assistant regional manager. That is wrong. It's assistant TO the regional manager.
[laugh big]
th dexter: I had to end the friendship. Professionally. In the parking lot.
[laugh]
th mitch: Miguel moved away very suddenly. He didn't even take his stapler.
+jello
[laugh]
"""

EPS["o06"] = """
th trinity: I'm Arthur. Accounting. Thirty years with the company. Family man. Deacon. I love this place.
[aww]
th dexter: Nicest man in Scranton. He has also been killing people in sets of three since nineteen seventy nine.
[laugh]
@set_bullpen trinity:L dexter:R
vo: For a month I was Kyle Butler, from the Utica branch. I learned his routines. His lunch order. His three hole punch.
[laugh small]
@set_conf mitch:L trinity:R
mitch: Arthur, I want you to meet our top guy, Dexter Mor...
trinity/dark: Hello... Dexter Morgan.
[ooh]
[zoom dexter]
th dexter/shock: He knows my real name now. Because Mitch put it on a cake.
[laugh big]
th mitch: Dexter Morgan, Employee of the Month. With his face on it. I'm very proud of the cake.
[laugh]
th tim: Arthur got Dexter a mug for Secret Santa. It just says, I know. That's it. I know.
+mug
[laugh big]
"""

EPS["o07"] = """
th dexter: Arthur invited me to Thanksgiving. That's like a lion inviting a lion over to eat a third lion.
[laugh]
@set_dinner trinity:L dexter:R
+turkey
trinity: In this house, we all say what we're thankful for.
dexter: I'm thankful for... no witnesses.
[laugh]
trinity/dark: What did you say?
dexter: Nice biscuits.
[laugh big]
trinity: Kyle, would you carve the turkey?
dexter: Arthur. I was born to carve.
[ooh]
vo: Then Arthur lost his temper at the table, and his whole family froze. I have never wanted to end a man more. Also, the pie was great.
[laugh small]
th mitch: Wait. Dexter went to Arthur's house and I wasn't invited? I made a casserole shaped like a heart. It's in my car.
[aww]
th dwayne: I was not invited either. I had my own Thanksgiving. With beets.
+beets
[laugh]
th tim: Dexter brought leftovers for the whole office. Nobody asked what kind of meat.
[laugh big]
"""

EPS["o08"] = """
th deb: I'm Deb. Dexter's sister. I'm only here because my brother forgot his lunch. Again.
@set_killroom dexter/dark:C
vo: After hours. Conference room B. Fully wrapped. Nobody books conference room B after five.
[laugh small]
@set_killroom deb/shock:L dexter/shock:R
[beat 0.5]
deb/shock: Oh my God.
[gasp]
dexter/shock: Deb. It's a pottery class.
[laugh big]
deb/yell: You wrapped the whole room in plastic, Dex!
dexter: It's a very messy pottery class.
[laugh]
th deb: I had two choices. Arrest my brother, or let Mitch find out we used the conference room without booking it.
[laugh]
th mitch: Somebody used conference room B without booking it. I will find you. That is a promise.
[laugh big]
th dexter: For the record, I did book it. Under Dwayne.
[laugh]
"""

EPS["o09"] = """
th hannah: I'm Hannah. Landscaping. I brought a little plant for every desk.
+flower
th angie: The plants are beautiful. Kenny's plant is dead. Kenny is also at home. Not feeling great.
[laugh]
@set_bullpen hannah:L dexter:R
vo: Hannah had poisoned three men and a paralegal. I should have stopped her. Instead, I asked her to lunch.
[aww]
hannah: You can trust me, Dexter. I always bring my own food.
dexter: That's the most romantic thing anyone has ever said to me.
[laugh]
@set_bullpen deb:L hannah:R
deb/yell: Don't drink anything she hands you!
hannah: It's just coffee.
+mug
[beat 0.4]
th tim: Dwayne drank it. He's fine. He's been speaking Pennsylvania Dutch to the copier, but he's fine.
[laugh big]
"""

EPS["o10"] = """
@set_conf mitch:C
mitch: Bad news. Dexter is gone. His boat was lost in the storm. He resigned by email. From the boat.
+boat
[aww]
th dwayne: No body. No witnesses. A man who keeps blood slides does not just drown. I have searched every lumber yard in Oregon.
[laugh]
@set_forest dexter_lumber:C
vo: I faked my death. I grew a beard. I cut down trees. For the first time in my life, I'm surrounded by things I'm allowed to chop.
+axe
[laugh]
@set_forest dwayne:L dexter_lumber:R
dwayne: Dexter Morgan.
dexter_lumber: Name's Jim. Jim Lindsay.
[laugh small]
dwayne: Well, Jim, I will take one cord of firewood. And your confession.
[laugh]
dexter_lumber: You drove all the way to Oregon to find me?
dwayne: I also came for the beet farms. They are terrible.
[laugh]
th mitch: We turned his desk into a shrine. Then Tim put it in jello.
[laugh big]
th tim: Best prank I ever pulled. Eight seasons in the making.
[look tim]
"""

# =====================================================================================  THE BIG BANG THEORY (multi-cam)
EPS["b01"] = """
@set_stairs sheldrick:L dexter:R
sheldrick: Knock knock knock, Dexter. Knock knock knock, Dexter. Knock knock knock, Dexter.
dexter: It's two in the morning, Sheldrick.
sheldrick: Your apartment smells like bleach. I respect that.
[laugh]
@set_apt sheldrick:L dexter:R
sheldrick: I have drafted a Neighbor Agreement. Section nine. No loud noises after ten.
dexter: My dad wrote me one too. Rule one. Only bad people.
sheldrick: Only bad people... what?
dexter: Get loud noises.
[laugh]
vo: Sheldrick is the only man I've met who fakes being human worse than I do. It's like looking into a very annoying mirror.
[laugh]
@set_apt lenny:L dexter:R
+slides
lenny: Why do you keep blood slides in your air conditioner?
dexter: Why do you keep your action figures in the box?
lenny: Resale value.
dexter: Exactly.
[laugh big]
@set_apt sheldrick:L dexter:R
sheldrick: Dexter, you are my favorite neighbor. You never talk. You never touch my things.
dexter: And I never leave a trace.
sheldrick: Finally, a man Pennie should date!
[laugh]
"""

EPS["b02"] = """
@set_apt pennie:L dexter:R
pennie: Dexter, there's a doll head in my freezer. Did you do this?
+doll
dexter: No. But whoever did it has real talent.
[laugh]
@set_apt sheldrick:L lenny:R
sheldrick: A killer who leaves frozen dolls. Clearly a man with a sense of humor. Unlike Howie.
[laugh]
@set_apt brian:L dexter:R
brian: Hi! I'm Brian. I just moved into four C. Also, I'm your brother.
dexter: I'm an only child.
brian: That's what they told you!
[laugh]
lenny: Wait. Dexter has a brother? Sheldrick, did you know?
sheldrick: Of course. Same smile. It never reaches the eyes.
[laugh small]
vo: My brother wanted us to kill together. Like a family business. Lenny and his brother just argue about Thanksgiving.
[laugh small]
@set_apt sheldrick:L brian:R
sheldrick: Brian, you're sitting in my spot.
brian: And what happens if I don't move?
sheldrick: Dexter happens.
[ooh]
[laugh big]
"""

EPS["b03"] = """
@set_apt sheldrick:C
sheldrick: The news says thirty bags were found in the bay. Statistically, that is a man with excellent organizational skills.
+bag
[laugh]
@set_apt howie:L dexter:R
howie: They call him the Bay Harbor Butcher. Ladies love a dangerous man.
dexter: Ladies love danger?
howie: I wouldn't know. Ladies hate me.
[laugh]
@set_apt pennie:L dexter:R
pennie: Dexter, you're a blood guy. Should I be scared?
dexter: Only if you're a bad person, Pennie.
pennie: I ate Sheldrick's yogurt.
dexter: Then sleep with one eye open.
[laugh]
vo: Thirty bags. Thirty monsters. And Sheldrick was building a spreadsheet of my habits. For fun.
@set_apt sheldrick:L dexter:R
sheldrick: Dexter, you go boating every Tuesday night. With bags. And you come back without bags.
dexter: I'm very into fishing.
sheldrick: What do you catch?
dexter: Mostly... feelings.
[laugh big]
"""

EPS["b04"] = """
@set_stairs doakes:L dexter:R
doakes: I'm watching you, Morgan.
dexter: Sergeant Doakes. You took the stairs. All four floors.
doakes: Elevator's been broken for nine years. Just like your story.
[laugh]
@set_apt sheldrick:L doakes:R
sheldrick: You think Dexter is a killer? Preposterous. He's a lab scientist. Like me, but worse.
doakes: Something about him ain't right.
sheldrick: Agreed. He never laughs at my jokes.
[laugh]
vo: Doakes hid in Lenny's closet for three days. Lenny thought he finally had a roommate who liked him.
[laugh]
@set_apt lenny:C
[beat 0.6]
close doakes/yell: Surprise, mother{bleep}!
[gasp]
close lenny/shock: I just came in for my inhaler!
[laugh big]
@set_apt sheldrick:L dexter:R
sheldrick: Dexter, there is a police officer in Lenny's closet.
dexter: That's Doakes. He lives there now.
sheldrick: Does he pay rent?
dexter: He pays attention.
[laugh]
"""

EPS["b05"] = """
@set_apt miguel:L dexter:R
miguel: Dexter, my friend! I brought tequila. And a list of people I would like to... discuss.
[laugh]
@set_apt sheldrick:L miguel:R
sheldrick: Sir, friendship with Dexter requires a formal application. He and I have an agreement.
miguel: I am Dexter's best friend.
sheldrick: That position is held by me. Allegedly.
[laugh]
vo: Miguel learned my secret in a week. Sheldrick has lived across the hall for a year and still thinks I'm into fishing.
[laugh]
@set_apt miguel:L dexter:R
miguel: I want to do one on my own. That lawyer lady.
dexter: That's not the Code.
miguel: Come on. Codes are for scientists.
@set_apt sheldrick:C
sheldrick: Excuse me. Codes ARE for scientists. That is literally true.
[laugh big]
"""

EPS["b06"] = """
@set_apt trinity:L pennie:R
pennie: Guys, this is Arthur, my new neighbor. He builds birdhouses!
trinity: Three at a time.
[laugh]
@set_apt sheldrick:L trinity:R
sheldrick: Three at a time? That is an inefficient birdhouse production model.
trinity: I have... a pattern.
sheldrick: So do I! Monday is pizza. Tuesday is Thai food. Wednesday is laundry.
[laugh]
vo: I introduced myself to Arthur as Kyle Butler. The perfect cover. Until Sheldrick joined the conversation.
@set_stairs sheldrick:L trinity:R
sheldrick: Kyle? You mean Dexter. Dexter Morgan. Apartment four B. Blood spatter. Terrible at board games.
trinity/dark: Hello... Dexter Morgan.
[ooh]
@set_apt dexter/shock:C
dexter/shock: Sheldrick. Why?
sheldrick: Lying is wrong, Dexter. Boom. Science.
[laugh big]
"""

EPS["b07"] = """
@set_dinner trinity:L dexter:R
dexter: Arthur invited me to Thanksgiving. Sheldrick invited himself.
@set_dinner sheldrick:L trinity:R
+turkey
sheldrick: I've prepared some light dinner conversation. Did you know turkeys can drown looking up at the rain?
trinity: That's a myth.
sheldrick: So is your wife's pie being good.
[laugh]
trinity/dark: Don't you talk about my family.
[ooh]
sheldrick: I wasn't talking about your family. I was talking about the pie. The pie is the victim here.
[laugh]
vo: Arthur's family was terrified of him. Sheldrick wasn't. Sheldrick doesn't understand fear. Or sarcasm. Or doors.
[laugh]
@set_dinner trinity:L sheldrick:R
trinity: Sheldrick, would you like to say grace?
sheldrick: Certainly. Dear Newton. Thank you for gravity, and for keeping this turkey on the table.
[laugh]
@set_dinner sheldrick:L dexter:R
sheldrick: Dexter, I believe your friend Arthur is a sociopath.
dexter: Takes one to know one.
sheldrick: Why, thank you!
[laugh big]
"""

EPS["b08"] = """
@set_killroom dexter/dark:C
vo: The laundry room. Midnight. Nobody does laundry at midnight. Except Sheldrick. On Saturdays. It was Saturday.
[laugh]
@set_killroom sheldrick:L dexter:R
sheldrick: Dexter, you're using my washer. And there's a man on it. Wrapped.
dexter: It's a very big load.
[laugh]
sheldrick: You wrapped the dryer too. That's my lucky dryer.
dexter: It's still lucky. Just sealed.
[laugh]
@set_killroom deb/shock:L dexter/shock:R
deb/shock: Oh my God.
[gasp]
deb/yell: Dex! Sheldrick! What is this?
sheldrick: I believe it's a violation of the Neighbor Agreement. Section four. No wet work after ten.
[laugh big]
@set_apt deb:L sheldrick:R
deb: Is somebody going to explain?
sheldrick: Gladly. It all began with the Big Bang.
deb/yell: Not that far back!
[laugh]
deb: Sheldrick, you can never tell anyone about this.
sheldrick: I can't lie. I get a facial tic.
deb: Then just don't talk.
sheldrick: That's worse.
[laugh big]
"""

EPS["b09"] = """
@set_apt hannah:L pennie:R
pennie: Hannah baked us all homemade cookies!
hannah: Eat them while they're... fresh.
[laugh small]
@set_apt howie:L hannah:R
howie: Hannah, has anyone ever told you you're stunning? Like, physically. My legs are numb.
hannah: Thank you, Howie. That might be the cookies.
[laugh]
vo: Hannah was a poisoner. She was also the first woman who saw my kill room and asked where I buy my plastic.
[aww]
@set_apt dexter:L hannah:R
dexter: You'd never poison me. Right?
hannah: Dexter, I'd never waste a good cookie on you. You'd just wrap the evidence.
dexter: That's fair.
[laugh]
@set_apt deb:L hannah:R
+flower
deb/yell: Nobody eat the cookies!
@set_apt sheldrick:L lenny/shock:R
lenny/shock: I had four!
sheldrick: Relax. Your symptoms are psychosomatic. Mine are real. I had five.
[laugh big]
"""

EPS["b10"] = """
@set_apt sheldrick:L lenny:R
lenny: Dexter's boat went into the hurricane. He's gone.
sheldrick: Nonsense. Dexter is very organized. He would never die without a schedule.
[laugh]
@set_forest dexter_lumber:C
vo: I faked my death and moved to Oregon. No neighbors. No knocking. Just trees, and silence.
+axe
[beat 0.6]
sheldrick: Knock knock knock, Jim. Knock knock knock, Jim. Knock knock knock, Jim.
[laugh big]
@set_forest sheldrick:L dexter_lumber:R
dexter_lumber: How did you find me?
sheldrick: You still buy the same bleach. Brand loyalty is a fingerprint, Dexter.
[laugh]
dexter_lumber: Are you going to tell anyone?
sheldrick: Of course not. I need a new roommate. Lenny got married.
[laugh]
dexter_lumber: You can't live here, Sheldrick.
sheldrick: Relax. I brought the Neighbor Agreement. Section one. Nothing goes in the wood chipper without a permit.
[laugh big]
"""

# =====================================================================================  AVENGERS (comic spoof)
EPS["a01"] = """
@set_tower furry:L dexter_plain:R
furry: Dexter Morgan. We know what you do at night.
dexter_plain: Forensics?
furry: The other thing.
[ooh]
@set_tower stork:L dexter_plain:R
+slides
stork: So your superpower is... a lunch box full of blood?
dexter_plain: Blood slides. One for every bad guy I've, uh, filed.
stork: I have a suit that flies. You have a craft project.
[laugh]
vo: Every hero has a code. The Captain's is honor. Thorvald's is ancient law. Mine is a list my dad wrote on a napkin.
[laugh small]
@set_tower captain:L dexter_plain:R
captain: Only fight bad guys. Never hurt civilians. Always do the right thing.
dexter_plain: Same. Except I also bring plastic.
[laugh big]
@set_tower dexter:C
stork: Welcome to the team. Your code name is The Wrapper.
dexter: I hate it.
[laugh]
"""

EPS["a02"] = """
@set_freezer thorvald:L dexter:R
thorvald: A villain who freezes his victims! Surely a frost giant from the frozen realms!
dexter: Or a guy with a refrigerated truck.
[laugh]
+doll
@set_tower stork:L dexter:R
stork: Doll parts in a freezer? That's not a villain. That's my ex's apartment.
[laugh]
vo: The Ice Truck Killer left clues only I could read. Like fan mail. From a fan with a hacksaw.
@set_tower brian:L dexter:R
brian: Hey, little brother. Want to join my team? It's called Brian.
dexter: Your team is just you.
brian: For now!
[laugh]
@set_tower thorvald/hammer:L brian:R
thorvald/hammer: Thorvald too has a brother who is a villain! We should start a support group!
[laugh big]
"""

EPS["a03"] = """
@set_battle captain:L furry:R
furry: Thirty bags in the bay. The press calls him the Bay Harbor Butcher. I want him on the team.
captain/shock: We hire murderers now?
furry: We hired a god who sleeps in a hammock. Standards are flexible.
[laugh]
captain: Does he at least have a code?
furry: He has a code. It's on a napkin.
[laugh small]
@set_tower biggreen:L dexter:R
+bag
biggreen: BIG GREEN SMASH BAG!
dexter: Please don't smash the bag. That's evidence.
biggreen: Big Green... gently place bag.
[laugh big]
vo: For once, I was on the task force hunting myself. Like hide and seek, when you're also the one counting.
[laugh small]
@set_tower stork:L dexter:R
stork: My satellites say the Butcher drives a boat called Slice of Life.
dexter: Huh. What a coincidence. I also have a boat.
stork: What's it called?
dexter: ...Not that.
[laugh]
"""

EPS["a04"] = """
@set_tower doakes:L dexter:R
doakes: I don't trust you, Morgan. You don't have powers. You have a vibe.
[laugh]
dexter: A vibe?
doakes: A bad one. Like a guy who alphabetizes his knives.
dexter: Everyone should alphabetize their knives.
[laugh]
@set_tower stork:L doakes:R
stork: Sergeant Doakes. No armor, no powers. Why are you on this team?
doakes: Because I'm the only one who sees him.
[ooh]
vo: Doakes followed me through three dimensions and a time heist. Nothing scared him. Except my smile.
@set_battle dexter:C
[beat 0.6]
close doakes/yell: Surprise, mother{bleep}!
[stamp KA-POW!]
[laugh big]
@set_tower captain:L doakes:R
captain: Language!
[laugh big]
doakes: Man, I've been waiting two whole seasons to say that.
[laugh]
"""

EPS["a05"] = """
@set_tower miguel:L dexter:R
miguel: Dexter, teach me your Code. I want to be a vigilante. Like you. Like Batman.
dexter: Wrong universe.
[laugh]
@set_tower miguel:L captain:R
miguel: I'm the city's best prosecutor. My superpower is paperwork.
captain: That's not a superpower.
miguel: Tell that to the guys I put away.
[laugh small]
@set_tower stork:L biggreen:R
stork: Fine. You want a suit? Everybody gets a suit. Big Green, show him your suit.
biggreen: BIG GREEN NOT FIT IN SUIT.
[laugh]
vo: Miguel learned the Code in a week. By week two, he'd broken it. By week three, Stork had given him a suit.
[laugh]
@set_tower stork:L dexter:R
stork: Yeah, I gave him a suit. Everybody gets a suit.
dexter: He wanted to kill a lawyer.
stork: Everybody wants to kill a lawyer.
[laugh big]
"""

EPS["a06"] = """
@set_tower furry:C
furry: Our worst villain yet. The Trinity Killer. Thirty years. Never caught. Always in threes.
[ooh]
@set_tower thorvald/hammer:L trinity:R
thorvald/hammer: Fear not, mortals! I shall smite him with my hammer!
trinity: Hi there. I'm Arthur. I'm a deacon.
thorvald: I cannot smite a deacon. It is very bad luck.
[laugh]
vo: Undercover, I was Kyle Butler. No suit. No powers. Just a very forgettable face.
@set_tower trinity:L dexter_plain:R
trinity: Kyle, you're a good friend.
stork: Hey, Dexter Morgan! Your plastic wrap order came in!
trinity/dark: Hello... Dexter Morgan.
[ooh]
[stamp BUSTED]
[laugh big]
"""

EPS["a07"] = """
@set_dinner trinity:L dexter:R
trinity: Welcome to Thanksgiving. Family only. And Kyle.
@set_dinner biggreen:L trinity:R
+turkey
biggreen: BIG GREEN LIKE TURKEY!
trinity/dark: Who invited the giant?
dexter: He's my... plus one.
[laugh]
vo: Arthur's family was so scared of him, nobody reached for the gravy. The team just ate the table.
[laugh]
@set_dinner thorvald/hammer:L trinity:R
thorvald/hammer: This cider is delicious! ANOTHER!
[stamp SMASH!]
trinity/dark: That was my grandmother's plate.
[ooh]
thorvald/hammer: Then she shall be honored in the great hall of the fallen!
trinity: She's alive. She lives in Ohio.
[laugh]
@set_dinner stork:L dexter:R
stork: Best Thanksgiving ever. I'm thankful I'm not in that family.
dexter: I'm thankful for... leftovers.
[laugh big]
"""

EPS["a08"] = """
@set_church dexter/dark:C
vo: The church. Midnight. My Doomsday case, all wrapped up. Literally. Nobody goes to church at midnight.
@set_church deb/shock:L dexter/shock:R
deb/shock: Oh my God.
[gasp]
dexter/shock: Deb. This is a... superhero thing.
[laugh]
deb/yell: What kind of superhero wraps people?
dexter: The Wrapper.
[laugh]
@set_church captain:L deb/yell:R
captain: Ma'am, he's with us.
deb/yell: He's wrapping a guy in plastic!
captain: We all have our methods.
[laugh big]
@set_church biggreen:C
biggreen: BIG GREEN SEE NOTHING.
[laugh]
@set_church stork:L deb:R
stork: Detective, relax. I'll just buy the church.
deb/yell: You can't buy a church!
stork: I bought three this morning.
[laugh]
close furry/shock: Somebody explain how my team has a higher body count than the villains.
[laugh big]
"""

EPS["a09"] = """
@set_tower hannah:L stork:R
hannah: Hi. I'm Hannah. I brought flowers for the lab.
+flower
stork: Scanning. Oleander. Foxglove. Deadly nightshade. Thanks, I hate it.
[laugh]
hannah: They're for your desk, Mr. Stork.
stork: My desk is a robot.
hannah: Then it won't mind.
[laugh small]
vo: Hannah was a poisoner with a garden. The only one on the team who didn't need a suit to be terrifying.
@set_tower hannah:L dexter:R
dexter: You poisoned Thorvald.
hannah: He's a god. He'll be fine.
@set_tower thorvald:C
thorvald: I am fine! I can taste colors!
[laugh big]
@set_tower deb/yell:L hannah:R
deb/yell: Dex, she poisoned a god!
hannah: Only a little.
[laugh]
@set_tower hannah:L dexter:R
dexter: Hannah, you can't poison the team.
hannah: Then who am I supposed to poison?
dexter: We'll make you a list.
[laugh big]
"""

EPS["a10"] = """
@set_battle furry:L captain:R
furry: Dexter Morgan drove his boat into a hurricane. No body.
captain: Should we have a funeral?
furry: He'd want us to wrap it in plastic.
[laugh]
@set_forest dexter_lumber:C
vo: I faked my death. No team. No mission. Just me, an axe, and trees that never ask about my weekend.
+axe
[laugh small]
@set_forest stork:L dexter_lumber:R
stork: Nice beard. Who are you now, Jim Lindsay?
dexter_lumber: That's my name.
stork: My satellites found you in four seconds. I timed it.
[laugh]
@set_forest thorvald/hammer:L dexter_lumber:R
thorvald/hammer: A lumberjack! A noble trade! I shall join you!
dexter_lumber: Please don't.
thorvald/hammer: Too late! TIMBER!
[stamp TIMBER!]
[laugh big]
"""


def ep_meta(eid):
    w, n = eid[0], int(eid[1:])
    title, src = MOMENTS[n - 1]
    nxt = MOMENTS[n][0] if n < 10 else None
    return {"id": eid, "world": w, "n": n, "title": title, "src": src, "next": nxt, **{"w_" + k: v for k, v in WORLDS[w].items()}}


def all_ids():
    return [f"{w}{n:02d}" for w in "oba" for n in range(1, 11)]


if __name__ == "__main__":
    for eid in all_ids():
        words = sum(len(l.split(":", 1)[1].split()) for l in EPS[eid].strip().splitlines() if ":" in l and not l.startswith("@"))
        print(eid, ep_meta(eid)["title"], words, "words")
