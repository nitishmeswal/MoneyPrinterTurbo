# LTX-2.5 (Lightricks, Aug 2026): one model makes the video AND the audio (dialogue, lip-sync, sfx, ambience) in a single pass.
# Official repo Lightricks/LTX-2.5 is gated (HF login); comfyicu/LTX-2.5 is an ungated mirror with identical file names.
# License: LTX-2.x Community License (free incl. commercial under $10M annual revenue). Resumable: rerun to continue.
$M = 'C:\AI\ComfyUI\models'
$R = 'comfyicu/LTX-2.5'
$files = @(
  @($R, 'vae/ltx-2.5-audio-vae-bf16.safetensors', "$M\vae"),
  @($R, 'model_patches/ltx-2.5-duration-head-bf16.safetensors', "$M\model_patches"),
  @($R, 'latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors', "$M\latent_upscale_models"),
  @($R, 'vae/ltx-2.5-video-vae-bf16.safetensors', "$M\vae"),
  @($R, 'text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors', "$M\text_encoders"),
  @($R, 'diffusion_models/ltx-2.5-22b-distilled-transformer-nvfp4.safetensors', "$M\diffusion_models")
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
