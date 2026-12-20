"""Transfer-manifest rows -> ComfyUI model folder and name; rows per arm (lock G4 file table, G5)."""
ROWS = {
    1: ("diffusion_models", "Krea-2-Turbo-Q4_K_M-4.93bpw.gguf"),
    3: ("text_encoders", "qwen3vl_4b_fp8_scaled.safetensors"),
    4: ("vae", "qwen_image_vae.safetensors"),
    5: ("diffusion_models", "moss_image_sft_int8_convrot.safetensors"),
    6: ("text_encoders", "qwen3.5_9b_w4a8_gptq.safetensors"),
    7: ("vae", "flux2-vae_small.safetensors"),
    8: ("diffusion_models", "qwen-image-2.1-turbo-Q4_K_M.gguf"),
    10: ("text_encoders", "qwen3vl_8b_int8_convrot.safetensors"),
    11: ("vae", "qwen_image_2.1_vae_bf16.safetensors"),
    12: ("text_encoders", "qwen3.5_9b_qwen_image_2.1_pe_t2i_w4a8.safetensors"),
    13: ("diffusion_models", "z_image_turbo_bf16.safetensors"),
    14: ("text_encoders", "qwen_3_4b.safetensors"),
    15: ("vae", "ae.safetensors"),
}
ORDER = ["Z", "K-GG", "M", "Q-GG", "Q-PE"]   # lock G7
ARM_ROWS = {"Z": [13, 14, 15], "K-GG": [1, 3, 4], "M": [5, 6, 7], "Q-GG": [8, 10, 11], "Q-PE": [8, 10, 11, 12]}


def name(row):
    return ROWS[row][1]
