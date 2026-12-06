# Qwen-Image-Edit-2511 (Alibaba Qwen, Dec 2025, Apache-2.0): multi-image editing with strong identity keeping.
# Used to put each character's fixed reference face into every Z-Image first frame (faces stop drifting between shots).
# Q5_K_M GGUF (14.3 GB, via ComfyUI-GGUF) + Lightning 4-step LoRA + Qwen2.5-VL 7B fp8 text encoder + Qwen-Image VAE.
# Resumable: rerun to continue.
$M = 'C:\AI\ComfyUI\models'
$files = @(
  @('Comfy-Org/Qwen-Image_ComfyUI', 'split_files/vae/qwen_image_vae.safetensors', "$M\vae"),
  @('lightx2v/Qwen-Image-Edit-2511-Lightning', 'Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors', "$M\loras"),
  @('Comfy-Org/Qwen-Image_ComfyUI', 'split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors', "$M\text_encoders"),
  @('unsloth/Qwen-Image-Edit-2511-GGUF', 'qwen-image-edit-2511-Q5_K_M.gguf', "$M\unet")
)
foreach ($f in $files) {
  $repo, $path, $dir = $f
  New-Item -ItemType Directory -Force $dir | Out-Null
  $out = Join-Path $dir (Split-Path $path -Leaf)
  $url = "https://huggingface.co/$repo/resolve/main/$path"
  for ($try = 0; $try -lt 8; $try++) {
    & curl.exe -L -s -S --retry 5 -C - -o $out $url
    if ($LASTEXITCODE -eq 0) { break }
    Start-Sleep 5
  }
  "{0}  {1:N2} GB  exit={2}" -f (Split-Path $path -Leaf), ((Get-Item $out).Length / 1GB), $LASTEXITCODE
}
"ALL DONE"
