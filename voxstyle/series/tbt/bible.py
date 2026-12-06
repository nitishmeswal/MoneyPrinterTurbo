"""TOKEN BY TOKEN - LLMs from zero to expert, one 60-second reel a day for 20 days.

The series bible: every episode's day, level, format, on-screen title, narration beats and caption keywords.
`python voxstyle/series/tbt/bible.py` writes eps/dNN-slug/script.json for each one (engine/vo.py reads it).

Formats (three kinds of reel, rotated so no two days in a row feel the same):
  EXPLAINED       Vox paper-collage story: halftone cutouts, torn prints, tape, stamps, one cobalt accent
  UNDER THE HOOD  motion-graphics diagram on graph paper: chips, grids, arrows, bars, counters
  TRY IT          hands-on: real terminal output and real numbers measured on our own PC (RTX 5070, Ryzen 5 7600X)
Levels: 0 = basics, 1 = under the hood, 2 = control + hands-on, 3 = expert.

Facts: every number is either from a public primary source named in `facts`, or measured on this PC on 2026-11-27
(voxstyle/films/flayel-v2-local/llm_log, ollama show/ps). Illustrative numbers are labelled ILLUSTRATIVE on screen.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SERIES = "TOKEN BY TOKEN"
VOICE, RATE = "en-US-BrianMultilingualNeural", "+8%"
FORMATS = {"E": "EXPLAINED", "H": "UNDER THE HOOD", "T": "TRY IT"}

EPISODES = [
    dict(day=1, slug="guessing-machine", level=0, fmt="E", title="EVERY ANSWER IS A GUESS",
         hot=["guess", "guess.", "next", "one", "word", "stacked.", "autocomplete", "novel."],
         facts="LLM = next-token predictor (GPT = Generative Pre-trained Transformer). Probabilities on screen are ILLUSTRATIVE.",
         beats=[
             "Every answer ChatGPT ever gave you was a guess. One word at a time.",
             "A large language model does exactly one thing. It reads your text and predicts what comes next.",
             "Type: the cat sat on the. It doesn't know the answer. It ranks every possible next word. Mat? Very likely. Sofa? Maybe. Spaceship? Nah.",
             "It picks one, adds it to the text, and asks the same question again. And again. Thousands of times.",
             "That's the whole magic trick. Your essay, your code, your breakup text. All one-word guesses, stacked.",
             "So why does it feel smart? Because guessing well across the whole internet forced it to soak up grammar, facts, and how people think.",
             "Your phone's autocomplete guesses your next word. An LLM is that idea, scaled up until it can write a novel.",
             "Day two: it can't even see words.",
         ]),
    dict(day=2, slug="tokens-strawberry", level=0, fmt="H", title="WHY AI CAN'T SPELL STRAWBERRY",
         hot=["strawberry", "tokens.", "tokens", "token", "numbers.", "hidden", "four", "currency"],
         facts="tiktoken cl100k_base (GPT-4): 'strawberry' -> [496 'str', 675 'aw', 15717 'berry']; ' strawberry' -> [73700]. "
               "OpenAI rule of thumb: 1 token ~ 4 characters ~ 3/4 of an English word.",
         beats=[
             "Ask an AI how many R's are in strawberry, and for years it said two. Wrong.",
             "Here's why. AI doesn't read letters. It reads tokens.",
             "Before your message reaches the model, a tokenizer chops it into chunks. GPT-4's tokenizer cuts strawberry into three: S-T-R, A-W, berry.",
             "Each chunk becomes an ID number. Four ninety-six. Six seventy-five. Fifteen seven seventeen. The model only ever sees the numbers.",
             "And in the middle of a sentence, strawberry is just one token. Number seventy-three thousand seven hundred. The letters are hidden inside.",
             "Counting R's in that is like counting letters in a word you've only ever seen as an emoji.",
             "Rule of thumb: one token is about four characters, or three quarters of a word.",
             "And tokens are the currency of AI. Limits, speed, and prices are all counted in tokens.",
             "Day three: how a pile of numbers went to school.",
         ]),
    dict(day=3, slug="ai-school", level=0, fmt="E", title="HOW AN AI GOES TO SCHOOL",
         hot=["pre-training.", "trillion", "fine-tuning.", "feedback.", "RLHF.", "knowledge.", "manners."],
         facts="Meta: Llama 3 pretrained on over 15 trillion tokens (Apr 2024). Pipeline: pretraining -> supervised fine-tuning -> "
               "preference tuning (RLHF, InstructGPT 2022).",
         beats=[
             "Before an AI says hello, it reads more text than you could read in a thousand lifetimes.",
             "Step one: pre-training. It reads trillions of tokens of websites, books and code. Its only job: guess the next token, check the real one, get a little less wrong.",
             "Meta trained Llama 3 on over fifteen trillion tokens. Every wrong guess nudged billions of tiny dials.",
             "What you get is a genius weirdo. Ask it a question, and it might reply with more questions. It knows stuff, but it's not an assistant.",
             "Step two: fine-tuning. Humans write examples of great answers, and the model learns the format. Question in, helpful answer out.",
             "Step three: feedback. People rank answers from best to worst, and the model is pushed toward what humans prefer. That's RLHF.",
             "Pre-training gives it knowledge. Fine-tuning gives it manners.",
             "Day four: what those billions of dials actually are.",
         ]),
    dict(day=4, slug="billions-of-dials", level=0, fmt="H", title="AN AI IS JUST A FILE OF NUMBERS",
         hot=["file.", "billion", "parameters,", "weights.", "dials.", "dials", "nudged", "B", "orchestra."],
         facts="Our local model: 9.2B parameters (ollama show), f16 file 17.14 GB (Hugging Face listing). "
               "DeepSeek-V3: 671B total parameters (DeepSeek-V3 technical report, Dec 2024).",
         beats=[
             "The AI I run on my PC is just one file. Inside it: nine point two billion numbers.",
             "Those numbers are called parameters, or weights. Think of them as dials.",
             "Your tokens go in, get multiplied and added through layer after layer of dials, and out comes the next-token guess.",
             "Training is just tuning the dials. Every wrong guess, every dial gets nudged a tiny bit toward the right answer.",
             "No single dial means Paris or grammar. Knowledge is smeared across billions of them, like a song spread across a whole orchestra.",
             "More dials, more room for patterns. Nine billion runs on a gaming PC. DeepSeek V3 has six hundred seventy-one billion.",
             "So when you see a 7B model, the B means billion. Billion dials.",
             "Day five: why your AI forgets you.",
         ]),
    dict(day=5, slug="goldfish-memory", level=0, fmt="E", title="YOUR AI HAS GOLDFISH MEMORY",
         hot=["remember", "entire", "forgets", "context", "window,", "window.", "blank", "trick:"],
         facts="Chat APIs are stateless: the client resends the conversation each turn. Our local model: context length 262,144 "
               "tokens (ollama show). ~196k words ~ two novels.",
         beats=[
             "Your AI doesn't remember you. Not even your last message.",
             "Here's the secret. Every time you hit send, the app sends the entire conversation back to the model, from the very top.",
             "The model reads it all, writes one reply, and forgets everything. No memory between messages.",
             "How much it can read at once is the context window, counted in tokens. The model on my PC holds two hundred sixty-two thousand. About two novels.",
             "Go past the window, and the oldest messages fall off the edge. That's when it forgets what you said an hour ago.",
             "Start a new chat? Window empty. Blank slate. Your project, your vibe, gone.",
             "And those memory features? A trick: the app saves notes about you and quietly pastes them into the window.",
             "Day six: we open the hood.",
         ]),
    dict(day=6, slug="inside-an-llm", level=1, fmt="H", title="INSIDE AN LLM IN 60 SECONDS",
         hot=["tokenizer.", "embeddings.", "attention.", "feed-forward", "output.", "One:", "Two:", "Three:", "Four:", "Five:"],
         facts="Transformer decoder: tokenizer -> embedding -> N x (attention + MLP) -> LM head -> sampling. Our model: "
               "embedding length 4096 (ollama show). MLP layers store much factual recall (Meng et al. 2022, ROME).",
         beats=[
             "Here's everything inside an LLM, in sixty seconds. Five parts.",
             "One: the tokenizer. Your text is chopped into tokens, and each becomes an ID number.",
             "Two: embeddings. Each ID turns into a long list of numbers, a location in meaning space. In my model, four thousand and ninety-six numbers per token.",
             "Three: attention. Every token looks at the others for context. Bank next to river is not bank next to money.",
             "Four: the feed-forward layers, where a lot of the stored knowledge lives. Attention plus feed-forward make one block, and models stack dozens of blocks.",
             "Five: the output. The last layer scores every token in the vocabulary, and one gets picked.",
             "That token is added to the text, and the whole machine runs again. Token by token. That's literally how it writes.",
             "Day seven: attention, the idea that started the AI boom.",
         ]),
    dict(day=7, slug="attention", level=1, fmt="H", title="THE IDEA THAT STARTED THE AI BOOM",
         hot=["attention", "it", "it?", "animal.", "street.", "query:", "key:", "value", "heads", "GPUs."],
         facts="Vaswani et al., 'Attention Is All You Need' (Google, 2017) introduced the Transformer. 'it was too tired/wide' "
               "example from Google AI blog (2017). Query/key/value = scaled dot-product attention.",
         beats=[
             "In 2017, a Google paper called Attention Is All You Need introduced the Transformer. The T in GPT. Here's the idea.",
             "Read this. The animal didn't cross the street because it was too tired. What's it? The animal. Easy.",
             "Change one word. Because it was too wide. Now it is the street. You switched instantly. Older AI couldn't.",
             "Attention lets every word look at every other word, and decide which ones matter for its meaning.",
             "Each word sends a query: what am I looking for? Every word holds a key: here's what I've got. When a query matches a key, that word's value flows in.",
             "So it asks, tired points to animal, and the meaning of animal flows into it.",
             "Models run dozens of these attention heads at once, on every layer. All parallel math. Which is exactly what GPUs are built for.",
             "Day eight: why the AI race is a race for GPUs.",
         ]),
    dict(day=8, slug="why-gpus", level=1, fmt="E", title="WHY AI RUNS ON GAMING CHIPS",
         hot=["video", "games.", "six", "army.", "6,144", "matrix", "multiplication.", "thirty.", "GPUs,"],
         facts="Ryzen 5 7600X: 6 cores. RTX 5070: 6,144 CUDA cores, 12 GB GDDR7 (NVIDIA spec). Measured 2026-11-27: qwen3:8b on CPU "
               "6.5 tok/s; 9.2B Q4_K_M on GPU ~30 tok/s.",
         beats=[
             "The most valuable chips in the AI race were built to draw video games.",
             "A CPU is a few genius workers. My PC's processor has six cores. Each one is fast, and does one task after another.",
             "A GPU is an army. My RTX 5070 has six thousand one hundred forty-four cores. Each one is simple, but they all work at the same time.",
             "Games needed that to colour millions of pixels at once. Turns out AI needs the exact same thing.",
             "Because an LLM is mostly one operation: multiplying giant grids of numbers. Matrix multiplication. Millions of tiny independent sums. Perfect for an army.",
             "On my PC, an 8 billion model on the CPU wrote about six tokens a second. A 9 billion model on the GPU? About thirty.",
             "That's why companies fight over GPUs, why data centers are built around them, and why Nvidia became one of the most valuable companies on Earth.",
             "Day nine: the real limit isn't speed. It's memory.",
         ]),
    dict(day=9, slug="will-it-fit", level=1, fmt="T", title="WILL THIS MODEL FIT ON MY GPU?",
         hot=["ten-second", "math.", "two", "bytes.", "eighteen", "twelve.", "fits.", "VRAM.", "faster."],
         facts="bytes = params x bits/8. 9.2B x 2 B = 18.4 GB (fp16). Q4_K_M file 5.38 GB (HF). ollama ps: 6.6 GB at 40,960 ctx, "
               "100% GPU. Decode is memory-bandwidth bound: each token reads all weights once.",
         beats=[
             "Before you download any AI model, do this ten-second math. It saves you a seventeen gigabyte mistake.",
             "Size in gigabytes equals parameters in billions, times bytes per parameter.",
             "Full precision, sixteen bit, is two bytes. So a nine billion model needs about eighteen gigabytes. My card has twelve. Doesn't fit.",
             "Eight bit is one byte: about nine gigabytes. Four bit is half a byte: about five. The real file I downloaded was five point four.",
             "Then add room for the context, the model's working memory. With a forty thousand token window, it loaded at six point six gigabytes.",
             "It fits. And it has to: the whole model should sit in VRAM. Spill into normal RAM, and speed falls off a cliff.",
             "Second rule: every new token reads every weight once. So smaller files aren't just smaller. They're faster.",
             "Day ten: how to shrink a model to a third of its size.",
         ]),
    dict(day=10, slug="quantization", level=1, fmt="H", title="HOW A 17 GB AI FITS IN 5",
         hot=["Quantization.", "rounding,", "sixteen", "fewer", "groups,", "dumb.", "sweet", "spot", "bit"],
         facts="Same model on Hugging Face (mradermacher GGUF): f16 17.14, Q8_0 9.11, Q6_K 7.04, Q4_K_M 5.38, Q2_K 3.65 GB. "
               "K-quants store block-wise scales.",
         beats=[
             "This AI is seventeen gigabytes. This one is five. Same model, same brain. What happened?",
             "Quantization. It's rounding, done very carefully.",
             "Each weight is stored as a sixteen bit number, like three point one four one five nine. Quantization keeps fewer bits, like three point one four.",
             "Eight bit: nine gigabytes, almost identical. Six bit: seven. Four bit: five point four. Two bit: three point seven.",
             "The clever part: weights are rounded in small groups, each with its own scale, so the important detail survives.",
             "Push too far and it gets dumb. Two bit is where models start to slur. Four bit is the sweet spot most people run.",
             "Those codes on Hugging Face, like Q8, Q4 K M, Q2 K? That's the bit depth. Now you can read them.",
             "Day eleven: let's run one on your own PC.",
         ]),
    dict(day=11, slug="run-it-locally", level=2, fmt="T", title="RUN YOUR OWN AI IN 3 STEPS",
         hot=["Free,", "offline,", "private.", "Ollama", "ollama", "GGUF", "checksum", "GPU"],
         facts="Ollama: ollama run / create / ps. qwen3:8b download 5.2 GB (ollama list). Our GGUF download was mangled by an "
               "overlapping resume and confirmed fixed by its SHA-256 matching Hugging Face. ollama ps showed 100% GPU.",
         beats=[
             "You can run an AI on your own computer tonight. Free, offline, private. Three steps.",
             "Step one: install Ollama from ollama dot com. It's the app that loads and runs models.",
             "Step two: open a terminal and type: ollama run qwen3, colon, 8b. It downloads about five gigabytes and opens a chat.",
             "Step three: talk to it. No internet needed. Nothing leaves your machine.",
             "Want a model that isn't in the library? Grab a GGUF file from Hugging Face, write a two-line Modelfile, and run ollama create.",
             "Pro tip: check the file's checksum against Hugging Face. My download got mangled, and the checksum is how I knew it was fixed.",
             "Then run ollama ps. One hundred percent GPU means you're flying.",
             "Day twelve: why the same question gets different answers.",
         ]),
    dict(day=12, slug="temperature", level=2, fmt="H", title="THE CREATIVITY DIAL",
         hot=["dial.", "dice.", "Temperature", "temperature", "zero:", "flatten.", "soup.", "top", "P:"],
         facts="Sampling: softmax(logits / T); T->0 = greedy. Top-p (nucleus) sampling, Holtzman et al. 2019. Probabilities on "
               "screen are ILLUSTRATIVE. Our harness used top_p 0.95.",
         beats=[
             "Ask an AI the same question twice, get two different answers. It's not moody. It's a dial.",
             "The model scores every possible next token. The sky is: blue, seventy percent. Clear, twenty. Falling, one percent.",
             "Then it rolls weighted dice. That's sampling, and temperature decides how weighted the dice are.",
             "Temperature zero: always pick the top choice. Predictable, repeatable. Great for code and facts.",
             "Turn it up, and the odds flatten. Long shots get picked more often. More creative, more surprising.",
             "Crank it too high, and you get word soup.",
             "There's a second knob, called top P: only roll among the likeliest tokens that add up to, say, ninety-five percent. It cuts off the weird tail.",
             "Coding? Keep it low. Brainstorming? Turn it up. Day thirteen: why AI lies to your face.",
         ]),
    dict(day=13, slug="hallucinations", level=2, fmt="E", title="WHY AI LIES WITH A STRAIGHT FACE",
         hot=["confidence.", "made", "up.", "fined.", "sounds", "right,", "hallucination.", "RAG,", "source."],
         facts="Mata v. Avianca (S.D.N.Y., June 2023): lawyers sanctioned $5,000 for citing cases ChatGPT invented. "
               "RAG = retrieval-augmented generation (Lewis et al. 2020).",
         beats=[
             "AI will invent a book, a quote, or a court case, and say it with total confidence.",
             "In 2023, lawyers in New York handed a judge a brief full of court cases that ChatGPT had made up. They were fined.",
             "Why? It's a next-token guesser. It's trained to produce text that sounds right, not text that's been checked.",
             "Ask about something it barely saw in training, and it rarely says I don't know. It writes the most plausible-looking answer. A citation-shaped thing.",
             "That's a hallucination. Not a bug in the code. A side effect of how the whole thing works.",
             "Fix one: give it the source. Paste the document, or use a tool that searches first and answers from what it found. That's called RAG, retrieval augmented generation.",
             "Fix two: ask for sources, then actually click them. Fix three: for facts that matter, never trust one answer.",
             "Day fourteen: what uncensored AI really means.",
         ]),
    dict(day=14, slug="uncensored", level=2, fmt="E", title="WHAT \"UNCENSORED\" AI REALLY MEANS",
         hot=["uncensored.", "refuse", "single", "direction", "arrow.", "Abliteration", "heretic", "smarter,", "you."],
         facts="Arditi et al. 2024, 'Refusal in Language Models Is Mediated by a Single Direction'. Abliteration = orthogonalise "
               "weights against that direction. Heretic automates it; our model's name includes 'heretic'. Our test: no "
               "better at real work (voxstyle director 0/4), and an asked-for profane line came out clean.",
         beats=[
             "Some AI models online are labelled uncensored. I downloaded one. Here's what's actually going on inside.",
             "Normal models are trained to refuse some requests. That refusal is learned, like everything else.",
             "In 2024, researchers found something wild. In many models, refusing is controlled mostly by a single direction in the model's internal signals. One arrow.",
             "Abliteration finds that arrow, then edits the weights so the model can't point that way anymore. No retraining needed.",
             "Tools like Heretic do it automatically. The model I ran literally has heretic in its name.",
             "But here's what people miss. It removes the refusals, not the limits. It learns nothing new. It isn't smarter, and the edit can make it a little worse.",
             "My test? It was no better at real work. I even asked it for a profane line. It wasn't profane.",
             "Uncensored means no guardrails. So the guardrail is you. Day fifteen: local versus paid AI.",
         ]),
    dict(day=15, slug="local-vs-paid", level=2, fmt="T", title="I LET A FREE AI MAKE MY VIDEO",
         hot=["ninety-nine", "percent", "zero", "frames", "short", "jobs:", "privacy,", "reasoning,", "routing:"],
         facts="Measured 2026-11-27: local 9.2B wrote film.py for 7 min (427 s, 11,946 tokens); attempt 1 = 99% of lines identical "
               "to the reference film; 4 attempts, 0 frames rendered; brief ~25k tokens. MoneyPrinterTurbo script/terms worked.",
         beats=[
             "I tried replacing a paid AI with a free one on my own PC. It copied ninety-nine percent of its homework.",
             "The job: write the code for one explainer video. About five hundred lines, from a twenty-five thousand token brief.",
             "The local nine billion model wrote for seven minutes. The result was ninety-nine percent identical to the example I gave it. A dragon story, in a video about software.",
             "Four attempts. Zero frames rendered.",
             "Small models are great at short jobs: titles, summaries, keywords, private notes. Long, complex work is where the big paid models earn their price.",
             "Local wins on privacy, offline use, and no bill per message. Paid wins on reasoning, long context, and following complicated instructions.",
             "The hacker mindset isn't loyalty to one side. It's routing: the big brain in the cloud for hard thinking, local models for the bulk and the private stuff.",
             "Day sixteen: models that think before they speak.",
         ]),
    dict(day=16, slug="fast-brain-slow-brain", level=3, fmt="E", title="FAST BRAIN, SLOW BRAIN",
         hot=["ten", "cents,", "five", "cents.", "System", "1,", "2,", "thinking", "tokens:", "o1", "R1"],
         facts="Bat-and-ball: Frederick 2005 CRT, popularised by Kahneman, Thinking, Fast and Slow (2011). OpenAI o1 (Sep 2024), "
               "DeepSeek-R1 (Jan 2025): RL on verifiable tasks. Our local model lists the 'thinking' capability (ollama show).",
         beats=[
             "A bat and a ball cost a dollar ten. The bat costs a dollar more than the ball. How much is the ball? If you said ten cents, your fast brain just fooled you.",
             "It's five cents. Daniel Kahneman made these two modes famous. System 1: fast and instinctive. System 2: slow and deliberate.",
             "A classic LLM is pure System 1. One token after another. No pause, no checking.",
             "Reasoning models change that. Before answering, they write thinking tokens: try a path, check it, backtrack, try again.",
             "OpenAI's o1 and DeepSeek's R1 made this mainstream. Trained with reinforcement learning on problems with checkable answers, like math and code, they learned that thinking longer gets more right.",
             "The cost: more tokens and more time. A model can think for thousands of tokens before giving you one line.",
             "Use thinking for math, code, and planning. For a quick rewrite, System 1 is plenty.",
             "Day seventeen: how a giant model teaches a tiny one.",
         ]),
    dict(day=17, slug="distillation", level=3, fmt="E", title="HOW A GIANT AI TEACHES A TINY ONE",
         hot=["family", "tree.", "student:", "teacher:", "distillation.", "copy", "style", "skill.", "accent", "brain."],
         facts="Our model: 'DeepSeek-V4-Pro-Qwen3.5-9B' (name = DeepSeek teacher, Qwen3.5 9B student). Hinton et al. 2015, "
               "distillation with soft targets. DeepSeek released R1-Distill-Qwen-7B (Jan 2025).",
         beats=[
             "The model I ran is called DeepSeek V4 Pro, Qwen 3.5, 9B. That name is a family tree.",
             "Qwen 3.5 9B is the student: a small model that fits on a gaming PC. DeepSeek, in front, is the teacher, from a lab known for giant models.",
             "This is distillation. The teacher answers a mountain of questions, and the student is trained to copy those answers, sometimes even the teacher's confidence on every token.",
             "It's how small models got good so fast. DeepSeek itself released distilled students, like R1 Distill Qwen 7B.",
             "But students copy style faster than skill. They learn to sound like the teacher long before they think like it.",
             "Which explains my test. The nine billion student copied my example almost word for word. Exactly like a kid copying homework.",
             "Distillation is how frontier power trickles down to your laptop. Just don't confuse the accent with the brain.",
             "Day eighteen: how a giant model runs like a small one.",
         ]),
    dict(day=18, slug="mixture-of-experts", level=3, fmt="H", title="671 BILLION, BUT ONLY 37 AT A TIME",
         hot=["six", "thirty-seven", "experts.", "experts", "router", "idle", "memory.", "brain"],
         facts="DeepSeek-V3 technical report (Dec 2024): 671B total, 37B activated per token. MoE models: Mixtral, DeepSeek-V3, "
               "Qwen3 MoE, Llama 4.",
         beats=[
             "DeepSeek V3 has six hundred seventy-one billion parameters. But for each token, it only uses thirty-seven billion. How?",
             "Mixture of experts. Instead of one giant feed-forward block, each layer has many smaller ones, called experts.",
             "A tiny router looks at each token and sends it to just a few experts. Like a switchboard operator patching your call through.",
             "Every other expert sits idle for that token. So you get the knowledge of a huge model, with the compute of a much smaller one.",
             "And the experts aren't neat specialists, like the math one or the French one. They split the work in ways humans can barely read.",
             "The catch: every expert still has to sit in memory. Cheap to run per token, heavy to host.",
             "That's why so many frontier open models are mixtures of experts. More brain, per unit of compute.",
             "Day nineteen: when AI stops talking and starts doing.",
         ]),
    dict(day=19, slug="agents", level=3, fmt="T", title="HOW AI AGENTS ACTUALLY WORK",
         hot=["loop.", "tools,", "tool", "call.", "result", "Think,", "act,", "observe.", "MCP,", "USB-C,"],
         facts="Agent loop: tool definitions -> model emits tool call -> runtime executes -> result appended -> repeat. "
               "MCP = Model Context Protocol (Anthropic, Nov 2024). This series was produced by Claude Code through tool calls.",
         beats=[
             "An LLM can only write text. So how does an AI agent code, search and click? One simple loop.",
             "Step one: the model gets your goal, plus a list of tools. Run a command. Read a file. Search the web.",
             "Step two: instead of answering, it writes a tool call. Basically: please run this.",
             "Step three: the app runs it, and pastes the result back into the context window.",
             "Then the model reads the result and picks the next step. Think, act, observe. Repeat until done.",
             "This series is proof. An AI agent downloaded the model, checked its checksum, ran the tests, and rendered these videos. One tool call at a time.",
             "And MCP, the Model Context Protocol, is a standard plug that lets any app offer tools to any model. Like USB-C, but for AI.",
             "Day twenty, the finale: what comes after LLMs.",
         ]),
    dict(day=20, slug="world-models", level=3, fmt="E", title="WHAT COMES AFTER LLMs?",
         hot=["baby", "fall", "Jepa.", "meaning", "world", "model.", "zero.", "frontier,", "build"],
         facts="Yann LeCun's JEPA (joint embedding predictive architecture, 2022 position paper); Meta I-JEPA (2023), V-JEPA (2024), "
               "V-JEPA 2 (2025) trained on video. Open question, stated as such.",
         beats=[
             "A baby learns that things fall, without reading a single word. An LLM has read almost everything, and has never seen anything fall.",
             "That's the big critique from AI pioneer Yann LeCun: predicting the next word might not be enough for real intelligence.",
             "His alternative is called Jepa. Instead of predicting every next word or pixel, it predicts the meaning of what happens next.",
             "Meta's V-Jepa models learn from video, building intuition for how the world moves. A world model.",
             "Will world models or bigger LLMs win? Nobody knows yet. That's the frontier, and now you can actually follow it.",
             "Twenty days ago you were at zero. Now you know tokens, weights, attention, GPUs, quantization, sampling, abliteration, reasoning, distillation, experts and agents.",
             "You're not at zero anymore. Go build something. Token by token.",
         ]),
]

# narration word -> caption display (TTS reads the left, viewers read the right)
CAPTION_FIX = {
    "S-T-R,": "STR,", "A-W,": "AW,", "Four ninety-six.": "496.", "Six seventy-five.": "675.", "Fifteen seven seventeen.": "15717.",
    "seventy-three thousand seven hundred.": "73,700.", "nine point two billion": "9.2 billion", "two hundred sixty-two thousand.": "262,144.",
    "four thousand and ninety-six": "4,096", "six thousand one hundred forty-four": "6,144", "six hundred seventy-one billion": "671 billion",
    "thirty-seven billion.": "37 billion.", "fifteen trillion": "15 trillion", "ollama dot com.": "ollama.com.",
    "qwen3, colon, 8b.": "qwen3:8b.", "Q4 K M,": "Q4_K_M,", "Q2 K?": "Q2_K?", "Jepa.": "JEPA.", "V-Jepa": "V-JEPA",
    "a dollar ten.": "$1.10.", "a dollar more": "$1 more", "ten cents,": "10 cents,", "five cents.": "5 cents.",
    "seventy percent.": "70%.", "twenty.": "20%.", "one percent.": "1%.", "ninety-five percent.": "95%.",
    "ninety-nine percent": "99%", "One hundred percent": "100%", "seventeen gigabytes.": "17 GB.", "seventeen gigabyte": "17 GB",
    "eighteen gigabytes.": "18 GB.", "nine gigabytes,": "9 GB,", "five point four.": "5.4 GB.", "six point six gigabytes.": "6.6 GB.",
    "three point seven.": "3.7 GB.", "three point one four one five nine.": "3.14159.", "three point one four.": "3.14.",
    "twenty-five thousand token": "25,000-token", "forty thousand token": "40,000-token", "Day two:": "DAY 2:",
}


def write():
    for e in EPISODES:
        d = os.path.join(HERE, "eps", f"d{e['day']:02d}-{e['slug']}")
        os.makedirs(d, exist_ok=True)
        s = {"title": e["title"], "series": SERIES, "day": e["day"], "level": e["level"], "format": FORMATS[e["fmt"]],
             "fmt": e["fmt"], "voice": VOICE, "rate": RATE, "facts": e["facts"], "hot": e["hot"],
             "beats": [{"id": i + 1, "narration": n} for i, n in enumerate(e["beats"])]}
        json.dump(s, open(os.path.join(d, "script.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        words = sum(len(n.split()) for n in e["beats"])
        print(f"d{e['day']:02d} {FORMATS[e['fmt']]:15s} L{e['level']} {words:3d} words  {e['title']}")


if __name__ == "__main__":
    write()
