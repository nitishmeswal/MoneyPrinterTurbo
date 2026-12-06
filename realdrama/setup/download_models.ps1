# Downloads every model the realdrama pipeline needs into ComfyUI's model folders (resumable: rerun to continue).
$M = 'C:\AI\ComfyUI\models'
$files = @(
  @('Comfy-Org/z_image_turbo', 'split_files/diffusion_models/z_image_turbo_bf16.safetensors', "$M\diffusion_models"),
  @('Comfy-Org/z_image_turbo', 'split_files/text_encoders/qwen_3_4b_fp8_mixed.safetensors', "$M\text_encoders"),
  @('Comfy-Org/z_image_turbo', 'split_files/vae/ae.safetensors', "$M\vae"),
  @('Comfy-Org/Wan_2.2_ComfyUI_Repackaged', 'split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors', "$M\text_encoders"),
  @('Comfy-Org/Wan_2.2_ComfyUI_Repackaged', 'split_files/vae/wan_2.1_vae.safetensors', "$M\vae"),
  @('lightx2v/Wan2.2-Distill-Loras', 'wan2.2_i2v_A14b_high_noise_lora_rank64_lightx2v_4step_1022.safetensors', "$M\loras"),
  @('lightx2v/Wan2.2-Distill-Loras', 'wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors', "$M\loras"),
  @('QuantStack/Wan2.2-I2V-A14B-GGUF', 'HighNoise/Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf', "$M\unet"),
  @('QuantStack/Wan2.2-I2V-A14B-GGUF', 'LowNoise/Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf', "$M\unet")
)
foreach ($f in $files) {
  $repo, $path, $dir = $f
  New-Item -ItemType Directory -Force $dir | Out-Null
  $out = Join-Path $dir (Split-Path $path -Leaf)
  $url = "https://huggingface.co/$repo/resolve/main/$path"
  for ($try = 0; $try -lt 5; $try++) {
    & curl.exe -L -s -S --retry 5 -C - -o $out $url
    if ($LASTEXITCODE -eq 0) { break }
    Start-Sleep 5
  }
  "{0}  {1:N2} GB  exit={2}" -f (Split-Path $path -Leaf), ((Get-Item $out).Length / 1GB), $LASTEXITCODE
}
"ALL DONE"
