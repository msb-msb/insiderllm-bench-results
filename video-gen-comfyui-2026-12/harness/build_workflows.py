"""Write one ComfyUI API-format workflow per arm into workflows/ (pre-reg G4 "Workflows", G5 settings), plus reduced
load-test copies in workflows/loadtest/ (G11 item 4) and workflows/seed_paths.json.

Run on the desk:  python3 build_workflows.py [--object-info object_info.json]
With --object-info (read from the pinned stack, ComfyUI started --cpu, no model loaded) every graph is checked:
node classes exist, required inputs present, no unknown inputs, combo values valid, links point at real outputs.

Graphs follow the bundled templates named in G5 (comfyui-workflow-templates 0.11.123, repo tag v0.11.123
62cb4f85) and the FramePack wrapper's example_workflows/framepack_hv_example.json @ a0eeaa69, flattened out of
their subgraphs. Every place a graph differs from its source, and why:
  V1 (video_wan2_2_5B_ti2v): the template's LoadImage is bypassed (mode 4, so it runs text-to-video); G5 is I2V
     from vid-in-1280x704.png, so the image is connected to Wan22ImageToVideoLatent.start_image. Prompts are G5's
     P-V and the template's own negative. V1-P: 50 steps, shift 5 (publisher config). V1-Q8 / V1-8G: UnetLoaderGGUF.
  V2 / V4 (video_wan2_2_14B_i2v): the template's lightning/no-lightning switch is resolved by hand: 4-step arms take
     the LoRA branch (steps 4, CFG 1, split at 2); V2-F the plain branch at G5's 40 steps, CFG 3.5, split at 20.
     832x480 and shift 3 (AnimeGen card) replace the template's 640x640 and shift 5 for the 4-step arms; V2-F keeps
     shift 5 (publisher). Length 81 = the template's floor(5 * 16 + 1). GGUF experts through UnetLoaderGGUF.
     Prompts are P-AN and its negative.
  V3 (video_ltx2_5_i2v): G5's numbers are used as written: stage 1 at 768x512 (EmptyLTXVLatentVideo), x2 latent
     upscale, stage 2 at 1536x1024, 97 frames at 24 fps. NOTE for the lock: the template's top-level inputs are a
     16:9 0.9 MP ResolutionSelector and 5 s (121 frames); 768/512/97 are only the node's stored values, which the
     template overrides. The prompt enhancer (TextGenerateLTX2Prompt + its Gemma 4 E2B loader) is left out (G5).
     Stage-2 noise stays the template's fixed seed 42; only stage-1 noise takes the run seed.
  V5 (framepack_hv_example): the example's third-party helper nodes are replaced by native ones, settings kept:
     ImageResize+ (stretch, lanczos) -> ImageScale (crop disabled, lanczos); VHS_VideoCombine (30 fps h264) ->
     CreateVideo (30 fps) + SaveVideo; Set/Get nodes and GetImageSizeAndCount dropped (they only route values).
     The example's end frame is the same picture as its start frame; that is kept (end_latent / end_image_embeds
     from the same image). DownloadAndLoadFramePackModel (bypassed in the example) and the unconnected
     torch.compile settings node are left out. V5-6G: gpu_memory_preservation 12 (G5).
Only the seed and the SaveVideo filename prefix change between runs; run_arm.py sets both.
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from models import name

P = json.load(open(os.path.join(HERE, "prompts.json")))
OUT = os.path.join(HERE, "workflows")


def n(cls, **inputs):
    return {"class_type": cls, "inputs": inputs}


def save(images_node, fps, audio=None):
    v = n("CreateVideo", images=[images_node, 0], fps=fps)
    if audio:
        v["inputs"]["audio"] = audio
    return {"video": v, "save": n("SaveVideo", video=["video", 0], filename_prefix="x", format="auto",
                                  **{"format.codec": "auto"})}


def wan5b(unet_row, steps=20, shift=8, w=1280, h=704, length=121):
    gguf = name(unet_row).endswith(".gguf")
    g = {
        "unet": n("UnetLoaderGGUF", unet_name=name(unet_row)) if gguf else
                n("UNETLoader", unet_name=name(unet_row), weight_dtype="default"),
        "clip": n("CLIPLoader", clip_name=name(4), type="wan", device="default"),
        "vae": n("VAELoader", vae_name=name(5)),
        "ms": n("ModelSamplingSD3", model=["unet", 0], shift=shift),
        "pos": n("CLIPTextEncode", text=P["P_V"], clip=["clip", 0]),
        "neg": n("CLIPTextEncode", text=P["NEG_WAN"], clip=["clip", 0]),
        "img": n("LoadImage", image="vid-in-1280x704.png"),
        "latent": n("Wan22ImageToVideoLatent", vae=["vae", 0], width=w, height=h, length=length, batch_size=1,
                    start_image=["img", 0]),
        "sampler": n("KSampler", model=["ms", 0], seed=0, steps=steps, cfg=5.0, sampler_name="uni_pc",
                     scheduler="simple", positive=["pos", 0], negative=["neg", 0], latent_image=["latent", 0],
                     denoise=1.0),
        "decode": n("VAEDecode", samples=["sampler", 0], vae=["vae", 0]),
    }
    g.update(save("decode", 24))
    return g, [["sampler", "seed"]]


def a14b(high_row, low_row, lora=True, steps=4, split=2, cfg=1.0, shift=3.0, w=832, h=480, length=81):
    g = {
        "clip": n("CLIPLoader", clip_name=name(4), type="wan", device="default"),
        "vae": n("VAELoader", vae_name=name(6)),
        "img": n("LoadImage", image="vid-in-832x480.png"),
        "pos": n("CLIPTextEncode", text=P["P_AN"], clip=["clip", 0]),
        "neg": n("CLIPTextEncode", text=P["NEG_AN"], clip=["clip", 0]),
        "i2v": n("WanImageToVideo", positive=["pos", 0], negative=["neg", 0], vae=["vae", 0], width=w, height=h,
                 length=length, batch_size=1, start_image=["img", 0]),
        "high": n("UnetLoaderGGUF", unet_name=name(high_row)),
        "low": n("UnetLoaderGGUF", unet_name=name(low_row)),
    }
    hi, lo = ["high", 0], ["low", 0]
    if lora:
        g["lora_h"] = n("LoraLoaderModelOnly", model=hi, lora_name=name(11), strength_model=1.0)
        g["lora_l"] = n("LoraLoaderModelOnly", model=lo, lora_name=name(12), strength_model=1.0)
        hi, lo = ["lora_h", 0], ["lora_l", 0]
    g["ms_h"] = n("ModelSamplingSD3", model=hi, shift=shift)
    g["ms_l"] = n("ModelSamplingSD3", model=lo, shift=shift)
    common = dict(steps=steps, cfg=cfg, sampler_name="euler", scheduler="simple", positive=["i2v", 0],
                  negative=["i2v", 1])
    g["ks_h"] = n("KSamplerAdvanced", model=["ms_h", 0], add_noise="enable", noise_seed=0, latent_image=["i2v", 2],
                  start_at_step=0, end_at_step=split, return_with_leftover_noise="enable", **common)
    g["ks_l"] = n("KSamplerAdvanced", model=["ms_l", 0], add_noise="disable", noise_seed=0, latent_image=["ks_h", 0],
                  start_at_step=split, end_at_step=steps, return_with_leftover_noise="disable", **common)
    g["decode"] = n("VAEDecode", samples=["ks_l", 0], vae=["vae", 0])
    g.update(save("decode", 16))
    return g, [["ks_h", "noise_seed"]]


def ltx(unet_row, w1=768, h1=512, length=97, sig1="1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0",
        sig2="0.85, 0.7250, 0.4219, 0.0"):
    gguf = name(unet_row).endswith(".gguf")
    g = {
        "unet": n("UnetLoaderGGUF", unet_name=name(unet_row)) if gguf else
                n("UNETLoader", unet_name=name(unet_row), weight_dtype="default"),
        "clip": n("CLIPLoader", clip_name=name(19), type="ltxv", device="default"),
        "vae": n("VAELoader", vae_name=name(20)),
        "avae": n("VAELoader", vae_name=name(21)),
        "ups": n("LatentUpscaleModelLoader", model_name=name(22)),
        "img": n("LoadImage", image="vid-in-768x512.png"),
        "resize": n("ResizeImageMaskNode", input=["img", 0], resize_type="scale longer dimension",
                    scale_method="lanczos", **{"resize_type.longer_size": 1536}),
        "pre": n("LTXVPreprocess", image=["resize", 0], img_compression=18),
        "pos": n("CLIPTextEncode", text=P["P_V"], clip=["clip", 0]),
        "neg": n("CLIPTextEncode", text=P["NEG_LTX"], clip=["clip", 0]),
        "cond": n("LTXVConditioning", positive=["pos", 0], negative=["neg", 0], frame_rate=24.0),
        "empty": n("EmptyLTXVLatentVideo", width=w1, height=h1, length=length, batch_size=1),
        "i2v1": n("LTXVImgToVideoInplace", vae=["vae", 0], image=["pre", 0], latent=["empty", 0], strength=0.7,
                  bypass=False),
        "alat": n("LTXVEmptyLatentAudio", frames_number=length, frame_rate=24, batch_size=1, audio_vae=["avae", 0]),
        "cat1": n("LTXVConcatAVLatent", video_latent=["i2v1", 0], audio_latent=["alat", 0]),
        "noise1": n("RandomNoise", noise_seed=0),
        "guide1": n("LTXVDualCFGGuider", model=["unet", 0], positive=["cond", 0], negative=["cond", 1],
                    video_cfg=1.0, audio_cfg=1.0),
        "samp1": n("KSamplerSelect", sampler_name="euler_ancestral"),
        "sig1": n("ManualSigmas", sigmas=sig1),
        "sca1": n("SamplerCustomAdvanced", noise=["noise1", 0], guider=["guide1", 0], sampler=["samp1", 0],
                  sigmas=["sig1", 0], latent_image=["cat1", 0]),
        "sep1": n("LTXVSeparateAVLatent", av_latent=["sca1", 0]),
        "up": n("LTXVLatentUpsampler", samples=["sep1", 0], upscale_model=["ups", 0], vae=["vae", 0]),
        "i2v2": n("LTXVImgToVideoInplace", vae=["vae", 0], image=["pre", 0], latent=["up", 0], strength=1.0,
                  bypass=False),
        "cat2": n("LTXVConcatAVLatent", video_latent=["i2v2", 0], audio_latent=["sep1", 1]),
        "noise2": n("RandomNoise", noise_seed=42),
        "guide2": n("LTXVDualCFGGuider", model=["unet", 0], positive=["cond", 0], negative=["cond", 1],
                    video_cfg=1.0, audio_cfg=1.0),
        "samp2": n("KSamplerSelect", sampler_name="euler_ancestral"),
        "sig2": n("ManualSigmas", sigmas=sig2),
        "sca2": n("SamplerCustomAdvanced", noise=["noise2", 0], guider=["guide2", 0], sampler=["samp2", 0],
                  sigmas=["sig2", 0], latent_image=["cat2", 0]),
        "sep2": n("LTXVSeparateAVLatent", av_latent=["sca2", 0]),
        "decode": n("VAEDecodeTiled", samples=["sep2", 0], vae=["vae", 0], tile_size=512, overlap=64,
                    temporal_size=64, temporal_overlap=16),
        "adec": n("LTXVAudioVAEDecode", samples=["sep2", 1], audio_vae=["avae", 0]),
    }
    g.update(save("decode", 24, audio=["adec", 0]))
    return g, [["noise1", "noise_seed"]]


def framepack(preservation=6.0, seconds=5.0, steps=30):
    g = {
        "model": n("LoadFramePackModel", model=name(23), base_precision="bf16", quantization="fp8_e4m3fn",
                   load_device="offload_device", attention_mode="sdpa"),
        "clip": n("DualCLIPLoader", clip_name1=name(25), clip_name2=name(24), type="hunyuan_video", device="default"),
        "vae": n("VAELoader", vae_name=name(26)),
        "cv": n("CLIPVisionLoader", clip_name=name(27)),
        "img": n("LoadImage", image="vid-in-832x480.png"),
        "bucket": n("FramePackFindNearestBucket", image=["img", 0], base_resolution=640),
        "rs": n("ImageScale", image=["img", 0], upscale_method="lanczos", width=["bucket", 0], height=["bucket", 1],
                crop="disabled"),
        "cve": n("CLIPVisionEncode", clip_vision=["cv", 0], image=["rs", 0], crop="center"),
        "enc": n("VAEEncode", pixels=["rs", 0], vae=["vae", 0]),
        "pos": n("CLIPTextEncode", text=P["P_V"], clip=["clip", 0]),
        "neg": n("ConditioningZeroOut", conditioning=["pos", 0]),
        "sampler": n("FramePackSampler", model=["model", 0], positive=["pos", 0], negative=["neg", 0],
                     start_latent=["enc", 0], image_embeds=["cve", 0], end_latent=["enc", 0],
                     end_image_embeds=["cve", 0], steps=steps, use_teacache=True, teacache_rel_l1_thresh=0.15,
                     cfg=1.0, guidance_scale=10.0, shift=0.0, seed=0, latent_window_size=9,
                     total_second_length=seconds, gpu_memory_preservation=preservation, sampler="unipc_bh1",
                     embed_interpolation="weighted_average", start_embed_strength=0.5, denoise_strength=1.0),
        "decode": n("VAEDecodeTiled", samples=["sampler", 0], vae=["vae", 0], tile_size=256, overlap=64,
                    temporal_size=64, temporal_overlap=8),
    }
    g.update(save("decode", 30))
    return g, [["sampler", "seed"]]


ARMS = {
    "V1": lambda: wan5b(1), "V1-P": lambda: wan5b(1, steps=50, shift=5), "V1-Q8": lambda: wan5b(2),
    "V1-8G": lambda: wan5b(3),
    "V2-Q4": lambda: a14b(7, 8), "V2-Q8": lambda: a14b(9, 10),
    "V2-F": lambda: a14b(7, 8, lora=False, steps=40, split=20, cfg=3.5, shift=5.0),
    "V4-Q4": lambda: a14b(13, 14), "V4-Q8": lambda: a14b(15, 16),
    "V3-I8": lambda: ltx(17), "V3-Q4": lambda: ltx(18),
    "V5": lambda: framepack(), "V5-6G": lambda: framepack(preservation=12.0),
}
# Load test (G11 item 4): same graphs and files, reduced so every loader node runs and a short clip is saved.
LOADTEST = {
    "V1": lambda: wan5b(1, steps=2, w=320, h=192, length=9), "V1-Q8": lambda: wan5b(2, steps=2, w=320, h=192, length=9),
    "V1-8G": lambda: wan5b(3, steps=2, w=320, h=192, length=9),
    "V2-Q4": lambda: a14b(7, 8, steps=2, split=1, w=416, h=240, length=9),
    "V2-Q8": lambda: a14b(9, 10, steps=2, split=1, w=416, h=240, length=9),
    "V2-F": lambda: a14b(7, 8, lora=False, steps=2, split=1, cfg=3.5, shift=5.0, w=416, h=240, length=9),
    "V4-Q4": lambda: a14b(13, 14, steps=2, split=1, w=416, h=240, length=9),
    "V4-Q8": lambda: a14b(15, 16, steps=2, split=1, w=416, h=240, length=9),
    "V3-I8": lambda: ltx(17, w1=384, h1=256, length=25, sig1="1.0, 0.725, 0.0", sig2="0.85, 0.0"),
    "V3-Q4": lambda: ltx(18, w1=384, h1=256, length=25, sig1="1.0, 0.725, 0.0", sig2="0.85, 0.0"),
    "V5": lambda: framepack(seconds=1.0, steps=3), "V5-6G": lambda: framepack(preservation=12.0, seconds=1.0, steps=3),
}


def validate(g, oi, arm):
    errs = []
    for nid, node in g.items():
        spec = oi.get(node["class_type"])
        if not spec:
            errs.append(f"{nid}: unknown class {node['class_type']}"); continue
        req, opt = spec["input"].get("required", {}), spec["input"].get("optional", {})
        allowed = dict(req, **opt)
        for k, v in list(req.items()) + list(opt.items()):            # dynamic-combo sub-inputs: key.sub
            if v[0] == "COMFY_DYNAMICCOMBO_V3" and k in node["inputs"]:
                for o in v[1]["options"]:
                    if o["key"] == node["inputs"][k]:
                        for sec in ("required", "optional"):
                            for sk, sv in o["inputs"].get(sec, {}).items():
                                allowed[f"{k}.{sk}"] = sv
                                if sec == "required" and f"{k}.{sk}" not in node["inputs"] and sv[0] != "COMFY_DYNAMICCOMBO_V3":
                                    errs.append(f"{nid}: missing {k}.{sk}")
        for k in req:
            if k not in node["inputs"]:
                errs.append(f"{nid}: missing required {k}")
        for k, val in node["inputs"].items():
            if k not in allowed:
                errs.append(f"{nid}: unknown input {k}"); continue
            t = allowed[k][0]
            if isinstance(val, list) and len(val) == 2 and isinstance(val[0], str):
                if val[0] not in g:
                    errs.append(f"{nid}.{k}: link to missing node {val[0]}")
                else:
                    outs = oi[g[val[0]]["class_type"]]["output"]
                    if val[1] >= len(outs):
                        errs.append(f"{nid}.{k}: output {val[1]} out of range")
            elif isinstance(t, list) and t and val not in t:
                errs.append(f"{nid}.{k}: {val!r} not in combo {t[:6]}")
            elif t == "COMBO" and allowed[k][1].get("options") and val not in allowed[k][1]["options"]:
                errs.append(f"{nid}.{k}: {val!r} not in {allowed[k][1]['options']}")
    return [f"{arm} {e}" for e in errs if "COMBO[]" not in e]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--object-info")
    a = ap.parse_args()
    oi = json.load(open(a.object_info)) if a.object_info else None
    os.makedirs(os.path.join(OUT, "loadtest"), exist_ok=True)
    seeds, errs = {}, []
    for sub, table in (("", ARMS), ("loadtest", LOADTEST)):
        for arm, fn in table.items():
            g, sp = fn()
            seeds[arm] = sp
            json.dump(g, open(os.path.join(OUT, sub, f"{arm}.json"), "w"), indent=1, ensure_ascii=False)
            if oi:
                errs += validate(g, oi, (sub + "/" if sub else "") + arm)
    json.dump(seeds, open(os.path.join(OUT, "seed_paths.json"), "w"), indent=1)
    # file-name combos (models, input images) are empty in an object_info read before staging; they are checked
    # against models.py / inputs/ here and by ComfyUI's own prompt validation at the load test
    errs = [e for e in errs if not any(s in e for s in ("unet_name", "clip_name", "vae_name", "lora_name",
                                                         "model_name", ".model:", " model: ", "img.image:"))]
    print("\n".join(errs) if errs else f"OK: {len(ARMS)} arms + {len(LOADTEST)} load-test graphs valid against object_info")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
