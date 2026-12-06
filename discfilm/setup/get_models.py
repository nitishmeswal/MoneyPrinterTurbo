"""Download the Wan 2.2 Animate stack into C:\\AI\\ComfyUI\\models (skips files already there)."""
import shutil
from pathlib import Path

from huggingface_hub import hf_hub_download

M = Path(r"C:\AI\ComfyUI\models")
FILES = [
    ("QuantStack/Wan2.2-Animate-14B-GGUF", "Wan2.2-Animate-14B-Q4_K_M.gguf", "unet"),
    ("QuantStack/Wan2.2-Animate-14B-GGUF", "example_workflow/wan animate native.json", None),
    ("Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/clip_vision/clip_vision_h.safetensors", "clip_vision"),
    ("Comfy-Org/Wan_2.2_ComfyUI_Repackaged", "split_files/loras/wan2.2_animate_14B_relight_lora_bf16.safetensors", "loras"),
    ("Kijai/WanVideo_comfy", "Lightx2v/lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors", "loras"),
]

for repo, name, sub in FILES:
    dest_dir = M / sub if sub else Path(__file__).parent
    dest = dest_dir / Path(name).name
    if dest.exists():
        print("have", dest)
        continue
    print("get ", repo, name, flush=True)
    p = hf_hub_download(repo, name, local_dir=str(M / "_dl"))
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(p, dest)
    print("ok  ", dest, flush=True)
shutil.rmtree(M / "_dl", ignore_errors=True)
print("DONE")
