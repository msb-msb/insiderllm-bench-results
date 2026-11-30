"""File table rows (lock G4 + F1) -> ComfyUI model folder and the name the workflows use.

Row numbers are the lock's. Row 22 is the same bytes as row 15, so it gets no second link. Row 37 is FLUX.2 dev's
VAE, which has the same filename as row 15 but different bytes, so it's linked as flux2-dev-vae.safetensors.
"""
ROWS = {
    1: ("checkpoints", "Realistic_Vision_V6.0_NV_B1_fp16.safetensors"),
    2: ("vae", "vae-ft-mse-840000-ema-pruned.safetensors"),
    3: ("checkpoints", "juggernautXL_ragnarok.safetensors"),
    4: ("controlnet", "xinsir-controlnet-union-sdxl-1.0-promax.safetensors"),
    5: ("diffusion_models", "flux1-dev.safetensors"),
    6: ("vae", "ae.safetensors"),
    7: ("text_encoders", "clip_l.safetensors"),
    8: ("text_encoders", "t5xxl_fp16.safetensors"),
    9: ("text_encoders", "t5xxl_fp8_e4m3fn.safetensors"),
    10: ("diffusion_models", "flux1-dev-fp8-e4m3fn.safetensors"),
    11: ("diffusion_models", "flux1-dev-Q5_K_S.gguf"),
    12: ("diffusion_models", "flux1-dev-Q4_K_S.gguf"),
    13: ("diffusion_models", "flux-2-klein-4b.safetensors"),
    14: ("text_encoders", "qwen_3_4b.safetensors"),
    15: ("vae", "flux2-vae.safetensors"),
    16: ("diffusion_models", "flux-2-klein-9b.safetensors"),
    17: ("text_encoders", "qwen_3_8b.safetensors"),
    18: ("diffusion_models", "flux3-image-klein-int8-convrot.safetensors"),
    19: ("diffusion_models", "flux3-image-klein-bf16.safetensors"),
    20: ("text_encoders", "qwen3vl_4b_int8_convrot.safetensors"),
    21: ("text_encoders", "qwen3vl_4b_bf16.safetensors"),
    22: None,  # = row 15
    23: ("diffusion_models", "z_image_turbo_bf16.safetensors"),
    24: ("model_patches", "Z-Image-Turbo-Fun-Controlnet-Union-2.1-2602-8steps.safetensors"),
    25: ("diffusion_models", "anima-aesthetic-v1.1.safetensors"),
    26: ("text_encoders", "qwen_3_06b_base.safetensors"),
    27: ("vae", "qwen_image_vae.safetensors"),
    28: ("diffusion_models", "qwen_image_2.1_bf16.safetensors"),
    29: ("diffusion_models", "qwen-image-2.1-Q4_K_M.gguf"),
    30: ("text_encoders", "qwen3vl_8b_bf16.safetensors"),
    31: ("vae", "qwen_image_2.1_vae_bf16.safetensors"),
    32: ("upscale_models", "RealESRGAN_x4plus.safetensors"),
    33: ("diffusion_models", "seedvr2_3b_fp16.safetensors"),
    34: ("vae", "seedvr2_ema_vae_fp16.safetensors"),
    35: ("diffusion_models", "flux2-dev-Q4_K_S.gguf"),
    36: ("text_encoders", "mistral_3_small_flux2_fp8.safetensors"),
    37: ("vae", "flux2-dev-vae.safetensors"),
}


def name(row):
    return ROWS[row][1]


# Rows each arm needs (lock G5). The 8 GB variants and reduced budgets use their base arm's rows.
ARM_ROWS = {
    "A1": [1, 2], "A2": [3], "A3": [3, 4],
    "A4a": [5, 6, 7, 8], "A4b": [10, 9, 7, 6], "A4c": [11, 9, 7, 6], "A4d": [12, 9, 7, 6],
    "A5": [13, 14, 15], "A5b": [16, 17, 15],
    "A6-INT8": [18, 20, 22], "A6-BF16": [19, 21, 22],
    "A7": [23, 14, 6], "A7b": [23, 14, 6, 24], "A8": [25, 26, 27],
    "A9-BF16": [28, 30, 31], "A9-GGUF": [29, 30, 31],
    "A11-ESRGAN": [32], "A11-SeedVR2": [33, 34], "A12": [35, 36, 37],
}
