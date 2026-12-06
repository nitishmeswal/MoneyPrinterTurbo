"""Local GPU illustration generator for Panchtantra.

FLUX.1-schnell (Apache-2.0), transformer quantised to GGUF Q6_K so it fits a 12 GB card.
Three stages, each a separate process so only one big model sits in memory at a time:

  encode   T5-XXL + CLIP-L turn every scene prompt into embeddings (cached on D:)
  paint    the FLUX transformer paints N candidates per scene from the cached embeddings
  pick     CLIP ViT-L/14 scores each candidate against its scene description, penalises
           text / watermarks / extra limbs, and copies the best one to the final folder

Run with the D: environment:  D:\\panchtantra-env\\Scripts\\python.exe panchtantra\\engine\\imagegen.py <stage> <job.json>
"""

from __future__ import annotations

import gc
import json
import os
import shutil
import sys
import time

os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
import torch  # noqa: E402

MODELS =r"D:\panchtantra-models"
RAW = os.environ.get("PANCH_RAW", r"D:\panchtantra-raw")
EMB = os.path.join(RAW, "emb")
CAND = os.path.join(RAW, "cand")
FINAL = os.path.join(RAW, "img")
for d in (EMB, CAND, FINAL):
    os.makedirs(d, exist_ok=True)

DEV = "cuda"
DT = torch.bfloat16

STYLE = ("hand-painted vintage Indian children's picture-book illustration, gouache and soft watercolour on warm "
         "textured paper, gentle rounded friendly characters with expressive kind eyes, warm earthy palette of "
         "ochre, leaf green, terracotta, mustard and sky blue, lush Indian countryside with banyan, mango and neem trees, "
         "soft golden light, nostalgic 1980s storybook charm, clean uncluttered composition, each character appears only "
         "once with correct simple anatomy, one head and the right number of legs, full-bleed painting edge to edge with "
         "no border, no text, no letters, no words, no signature, no watermark")

SIZES = {"portrait": (896, 1600), "landscape": (1600, 896)}

TRANSFORMER_CFG = {
    "_class_name": "FluxTransformer2DModel", "attention_head_dim": 128, "guidance_embeds": False, "in_channels": 64,
    "joint_attention_dim": 4096, "num_attention_heads": 24, "num_layers": 19, "num_single_layers": 38,
    "patch_size": 1, "pooled_projection_dim": 768, "axes_dims_rope": [16, 56, 56],
}
VAE_CFG = {
    "_class_name": "AutoencoderKL", "act_fn": "silu", "block_out_channels": [128, 256, 512, 512],
    "down_block_types": ["DownEncoderBlock2D"] * 4, "up_block_types": ["UpDecoderBlock2D"] * 4,
    "force_upcast": True, "in_channels": 3, "out_channels": 3, "latent_channels": 16, "layers_per_block": 2,
    "mid_block_add_attention": True, "norm_num_groups": 32, "sample_size": 1024, "scaling_factor": 0.3611,
    "shift_factor": 0.1159, "use_post_quant_conv": False, "use_quant_conv": False,
}
SCHED_CFG = {
    "_class_name": "FlowMatchEulerDiscreteScheduler", "base_image_seq_len": 256, "base_shift": 0.5,
    "max_image_seq_len": 4096, "max_shift": 1.15, "num_train_timesteps": 1000, "shift": 1.0,
    "use_dynamic_shifting": False,
}


def _cfg_dir():
    """A local diffusers-format config folder so nothing is fetched from the gated official repo."""
    root = os.path.join(MODELS, "flux-config")
    for sub, cfg, name in (("transformer", TRANSFORMER_CFG, "config.json"), ("vae", VAE_CFG, "config.json"),
                           ("scheduler", SCHED_CFG, "scheduler_config.json")):
        os.makedirs(os.path.join(root, sub), exist_ok=True)
        with open(os.path.join(root, sub, name), "w") as f:
            json.dump(cfg, f)
    return root


def _jload(name):
    p = os.path.join(RAW, name)
    return json.load(open(p)) if os.path.exists(p) else {}


def _key(job_id, scene_id):
    return f"{job_id}__{scene_id}"


def load_job(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


COMPOSE = {"portrait": "tall vertical composition, main characters large in the middle of the frame",
           "landscape": "wide cinematic composition, main characters clearly visible in the middle third"}


def full_prompt(scene):
    return f"{scene['prompt']}. {COMPOSE[scene['shape']]}, {STYLE}"


def emb_path(scene):
    """Embeddings are keyed by the prompt text, so editing a prompt automatically re-encodes it."""
    import zlib
    h = zlib.crc32(full_prompt(scene).encode()) & 0xFFFFFFFF
    return os.path.join(EMB, f"{_key(scene['job'], scene['id'])}_{h:08x}.pt")


# ------------------------------------------------------------------ stage 1: text encoders
def encode(job):
    from safetensors.torch import load_file
    from transformers import CLIPTextConfig, CLIPTextModel, CLIPTokenizer, T5Config, T5EncoderModel, T5TokenizerFast

    todo = [s for s in job["scenes"] if not os.path.exists(emb_path(s))]
    print(f"encode: {len(todo)} new prompts", flush=True)
    if not todo:
        return
    clip_dir = os.path.join(MODELS, "clip-vit-large-patch14")
    tok1 = CLIPTokenizer.from_pretrained(clip_dir)
    te1 = CLIPTextModel(CLIPTextConfig.from_pretrained(clip_dir))
    sd = load_file(os.path.join(MODELS, "clip_l.safetensors"))
    sd = {k: v for k, v in sd.items() if k.startswith("text_model.")}
    if not any(k.startswith("text_model.") for k in te1.state_dict()):     # newer transformers drop the prefix
        sd = {k[len("text_model."):]: v for k, v in sd.items()}
    missing, _ = te1.load_state_dict(sd, strict=False)
    assert not [m for m in missing if "position_ids" not in m], missing
    te1 = te1.to(DEV, DT).eval()

    t5_dir = os.path.join(MODELS, "t5-v1_1-xxl")
    tok2 = T5TokenizerFast.from_pretrained(t5_dir)
    with torch.device("meta"):
        te2 = T5EncoderModel(T5Config.from_pretrained(t5_dir))
    sd = load_file(os.path.join(MODELS, "t5xxl_fp16.safetensors"))
    if "encoder.embed_tokens.weight" not in sd:
        sd["encoder.embed_tokens.weight"] = sd["shared.weight"]
    te2.load_state_dict({k: v.to(DT) for k, v in sd.items()}, strict=False, assign=True)
    del sd
    te2 = te2.to(DEV).eval()

    with torch.inference_mode():
        for i, s in enumerate(todo):
            p = full_prompt(s)
            ids = tok1(p, padding="max_length", max_length=77, truncation=True, return_tensors="pt").input_ids.to(DEV)
            pooled = te1(ids, output_hidden_states=False).pooler_output.to(DT)
            ids2 = tok2(p, padding="max_length", max_length=256, truncation=True, return_tensors="pt").input_ids.to(DEV)
            emb = te2(ids2)[0].to(DT)
            torch.save({"prompt_embeds": emb.cpu(), "pooled": pooled.cpu()}, emb_path(s))
            if i % 25 == 0:
                print(f"  encoded {i + 1}/{len(todo)}", flush=True)


# ------------------------------------------------------------------ stage 2: transformer
def paint(job, n_cand=2, steps=4):
    from diffusers import (AutoencoderKL, FlowMatchEulerDiscreteScheduler, FluxPipeline, FluxTransformer2DModel,
                           GGUFQuantizationConfig)

    cfg = _cfg_dir()
    work = []
    for s in job["scenes"]:
        for k in range(n_cand):
            out = os.path.join(CAND, _key(s["job"], s["id"]) + f"__{k}.png")
            if not os.path.exists(out):
                work.append((s, k, out))
    print(f"paint: {len(work)} images to make", flush=True)
    if not work:
        return
    tr = FluxTransformer2DModel.from_single_file(
        os.path.join(MODELS, os.environ.get("PANCH_FLUX", "flux1-schnell-Q4_K_S.gguf")), config=cfg, subfolder="transformer",
        quantization_config=GGUFQuantizationConfig(compute_dtype=DT), torch_dtype=DT)
    vae = AutoencoderKL.from_single_file(os.path.join(MODELS, "ae.safetensors"), config=cfg, subfolder="vae",
                                         torch_dtype=DT)
    sch = FlowMatchEulerDiscreteScheduler.from_config(SCHED_CFG)
    pipe = FluxPipeline(scheduler=sch, vae=vae, text_encoder=None, tokenizer=None, text_encoder_2=None,
                        tokenizer_2=None, transformer=tr).to(DEV)
    pipe.vae.enable_tiling()
    pipe.set_progress_bar_config(disable=True)
    t0 = time.time()
    for i, (s, k, out) in enumerate(work):
        ep = emb_path(s)
        if not os.path.exists(ep):
            ep = os.path.join(EMB, _key(s["job"], s["id"]) + ".pt")       # older cache layout
        e = torch.load(ep)
        w, h = SIZES[s["shape"]]
        seed = int(s.get("seed", 0)) * 7919 + k * 104729 + _jload("rerolls.json").get(_key(s["job"], s["id"]), 0) * 15485863
        g = torch.Generator(DEV).manual_seed(seed)
        with torch.inference_mode():
            img = pipe(prompt_embeds=e["prompt_embeds"].to(DEV), pooled_prompt_embeds=e["pooled"].to(DEV),
                       width=w, height=h, num_inference_steps=steps, guidance_scale=0.0, generator=g,
                       max_sequence_length=256).images[0]
        img.save(out)
        del img, e
        if i % 2 == 1:
            gc.collect()
            torch.cuda.empty_cache()          # keep VRAM from fragmenting until Windows pages it to system RAM
        if i % 10 == 0 or i == len(work) - 1:
            el = time.time() - t0
            print(f"  {i + 1}/{len(work)}  {el / (i + 1):.1f}s per image  ~{el / (i + 1) * (len(work) - i - 1) / 60:.0f} min left",
                  flush=True)


# ------------------------------------------------------------------ stage 3: pick the best candidate
NEG = ["text, letters, words, caption, watermark, signature, logo",
       "a deformed animal with extra legs, extra heads, broken anatomy, melted limbs",
       "an animal with two heads or two mouths, a creature fused with another creature",
       "a blurry, smudged, messy, glitchy picture",
       "a picture frame or border around a painting, a book page with white margins",
       "a person with a distorted face, extra fingers, twisted hands"]


def _feat(x):
    """transformers 5 returns an output object from get_*_features; older versions return the tensor."""
    if torch.is_tensor(x):
        return x
    return x.pooler_output if getattr(x, "pooler_output", None) is not None else x[0]


def pick(job, n_cand=2):
    from PIL import Image
    from transformers import CLIPModel, CLIPProcessor

    clip_dir = os.path.join(MODELS, "clip-vit-large-patch14")
    model = CLIPModel.from_pretrained(clip_dir, torch_dtype=torch.float16).to(DEV).eval()
    proc = CLIPProcessor.from_pretrained(clip_dir)
    with torch.inference_mode():
        neg = _feat(model.get_text_features(**proc(text=NEG, return_tensors="pt", padding=True).to(DEV)))
        neg = neg / neg.norm(dim=-1, keepdim=True)
    report = {}
    for s in job["scenes"]:
        key = _key(s["job"], s["id"])
        dst = os.path.join(FINAL, key + ".png")
        cands = [os.path.join(CAND, f"{key}__{k}.png") for k in range(n_cand)]
        cands = [c for c in cands if os.path.exists(c)]
        if not cands:
            continue
        imgs = [Image.open(c).convert("RGB") for c in cands]
        with torch.inference_mode():
            desc = s.get("check") or s["prompt"]
            t = _feat(model.get_text_features(**proc(text=[desc], return_tensors="pt", padding=True, truncation=True,
                                                      max_length=77).to(DEV)))
            t = t / t.norm(dim=-1, keepdim=True)
            v = _feat(model.get_image_features(**proc(images=imgs, return_tensors="pt").to(DEV, torch.float16)))
            v = v / v.norm(dim=-1, keepdim=True)
            good = (v @ t.T).squeeze(1)
            bad = (v @ neg.T).max(dim=1).values
            score = good - 0.75 * bad
        best = int(score.argmax())
        ov = _jload("overrides.json").get(key)
        if isinstance(ov, int) and ov < len(cands):
            best = ov
        shutil.copyfile(cands[best], dst)
        report[key] = dict(best=best, scores=[round(float(x), 4) for x in score], fit=round(float(good[best]), 4),
                           bad=round(float(bad[best]), 4))
    with open(os.path.join(RAW, f"pick-{job['name']}.json"), "w") as f:
        json.dump(report, f, indent=1)
    print(f"pick: {len(report)} scenes chosen", flush=True)


def reroll(keys):
    """Throw away both candidates of these scenes and bump their seed; the next paint redraws them."""
    rr = _jload("rerolls.json")
    ov = _jload("overrides.json")
    for k in keys:
        rr[k] = rr.get(k, 0) + 1
        ov.pop(k, None)
        for f in os.listdir(CAND):
            if f.startswith(k + "__"):
                os.remove(os.path.join(CAND, f))
        fin = os.path.join(FINAL, k + ".png")
        if os.path.exists(fin):
            os.remove(fin)
    json.dump(rr, open(os.path.join(RAW, "rerolls.json"), "w"), indent=1)
    json.dump(ov, open(os.path.join(RAW, "overrides.json"), "w"), indent=1)
    print("rerolled", len(keys))


def choose(pairs):
    """pairs like s01__sc02=1 : force a candidate."""
    ov = _jload("overrides.json")
    for p in pairs:
        k, v = p.split("=")
        ov[k] = int(v)
        src = os.path.join(CAND, f"{k}__{int(v)}.png")
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(FINAL, k + ".png"))
    json.dump(ov, open(os.path.join(RAW, "overrides.json"), "w"), indent=1)
    print("chose", len(pairs))


if __name__ == "__main__":
    stage, path = sys.argv[1], sys.argv[2]
    if stage == "reroll":
        reroll(sys.argv[2:])
        sys.exit(0)
    if stage == "choose":
        choose(sys.argv[2:])
        sys.exit(0)
    job = load_job(path)
    n = int(job.get("candidates", 2))
    if stage == "encode":
        encode(job)
    elif stage == "paint":
        paint(job, n_cand=n)
    elif stage == "pick":
        pick(job, n_cand=n)
    gc.collect()
