"""File-table row (pre-reg G4 + F1, transfer/manifest.json) -> ComfyUI model folder and the name the workflows use.

Names are the file's own basename, except where two rows would collide or where a basename doesn't say which
model it is (the lightx2v LoRAs ship as high_noise_model / low_noise_model). Rows 11-12 are the same bytes as
Comfy-Org's wan2.2_i2v_lightx2v_4steps_lora_v1_{high,low}_noise, so they get those names (G4 "Same bytes, two names").
"""
ROWS = {
    1: ("diffusion_models", "wan2.2_ti2v_5B_fp16.safetensors"),
    2: ("diffusion_models", "Wan2.2-TI2V-5B-Q8_0.gguf"),
    3: ("diffusion_models", "Wan2.2-TI2V-5B-Q4_K_M.gguf"),
    4: ("text_encoders", "umt5_xxl_fp8_e4m3fn_scaled.safetensors"),
    5: ("vae", "wan2.2_vae.safetensors"),
    6: ("vae", "wan_2.1_vae.safetensors"),
    7: ("diffusion_models", "Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf"),
    8: ("diffusion_models", "Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf"),
    9: ("diffusion_models", "Wan2.2-I2V-A14B-HighNoise-Q8_0.gguf"),
    10: ("diffusion_models", "Wan2.2-I2V-A14B-LowNoise-Q8_0.gguf"),
    11: ("loras", "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors"),
    12: ("loras", "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors"),
    13: ("diffusion_models", "AnimeGen-I2V_high_noise_Q4_K_M.gguf"),
    14: ("diffusion_models", "AnimeGen-I2V_low_noise_Q4_K_M.gguf"),
    15: ("diffusion_models", "AnimeGen-I2V_high_noise_Q8_0.gguf"),
    16: ("diffusion_models", "AnimeGen-I2V_low_noise_Q8_0.gguf"),
    17: ("diffusion_models", "ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors"),
    18: ("diffusion_models", "ltx-2.5-22b-distilled-Q4_K_M.gguf"),
    19: ("text_encoders", "gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors"),
    20: ("vae", "ltx-2.5-video-vae-bf16.safetensors"),
    21: ("vae", "ltx-2.5-audio-vae-bf16.safetensors"),
    22: ("latent_upscale_models", "ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors"),
    23: ("diffusion_models", "FramePackI2V_HY_fp8_e4m3fn.safetensors"),
    24: ("text_encoders", "llava_llama3_fp8_scaled.safetensors"),
    25: ("text_encoders", "clip_l.safetensors"),
    26: ("vae", "hunyuan_video_vae_bf16.safetensors"),
    27: ("clip_vision", "sigclip_vision_patch14_384.safetensors"),
}


def name(row):
    return ROWS[row][1]


# Rows each workflow needs (G5). -L, -8G and -6G variants use their base arm's rows and workflow.
ARM_ROWS = {
    "V1": [1, 4, 5], "V1-P": [1, 4, 5], "V1-Q8": [2, 4, 5], "V1-8G": [3, 4, 5],
    "V2-Q4": [7, 8, 11, 12, 4, 6], "V2-Q8": [9, 10, 11, 12, 4, 6], "V2-F": [7, 8, 4, 6],
    "V4-Q4": [13, 14, 11, 12, 4, 6], "V4-Q8": [15, 16, 11, 12, 4, 6],
    "V3-I8": [17, 19, 20, 21, 22], "V3-Q4": [18, 19, 20, 21, 22],
    "V5": [23, 24, 25, 26, 27], "V5-6G": [23, 24, 25, 26, 27], "V3-Q4-L": [18, 19, 20, 21, 22],
    "V3-Q4-RV": [18, 19, 20, 21, 22], "V3-Q4-L-RV": [18, 19, 20, 21, 22],   # Cell B (D8), N from the ladder
}
# Workflow file per arm, and the ComfyUI launch flags G5 names.
ARM_WORKFLOW = {"V3-Q4-L": "V3-Q4", "V3-Q4-RV": "V3-Q4", "V3-Q4-L-RV": "V3-Q4"}   # every other arm has its own workflows/<arm>.json
ARM_FLAGS = {"V1-8G": ["--reserve-vram", "4"], "V5-6G": ["--reserve-vram", "6"], "V3-Q4-L": ["--disable-dynamic-vram"],
             "V3-Q4-L-RV": ["--disable-dynamic-vram"]}   # Cell B adds --reserve-vram=N per rung (run_scored.sh)
