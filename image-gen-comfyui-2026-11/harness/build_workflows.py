"""Write one ComfyUI API-format workflow per arm into ../workflows/ (lock G4 "Workflows", G5 settings).

Run once on the desk; the JSON it writes is what's committed and what run_arm.py posts. Only the seed and the
SaveImage filename prefix change between runs, and run_arm.py sets both (SEED_PATH / PREFIX_PATH below).

Graphs follow the bundled templates named in G5 (comfyui-workflow-templates-json 0.1.137), flattened out of their
subgraphs, with the lock's settings where the two differ:
  * A9 Qwen-Image-2.1: lock 40 steps (card); the template has 25. The template's prompt enhancer (TextGenerate) is
    left out, as G5 says. Its QwenImage21Cache node is left out too: the template sets it to device "auto", dtype
    "default", which the node's own description calls the model's default, so leaving it out changes nothing.
  * A11 SeedVR2: lock 2x; the template's ResizeImageMaskNode has 4x.
  * A6 FLUX 3 Klein: the template's Qwen3.5 9B prompt upsampler is left out, as G5 says.
  * A8 Anima: lock er_sde (card); the template has euler. The negative prompt is the template's own (the lock's
    negative prompt is for SD 1.5/SDXL only and the card gives none for ComfyUI).
  * A3 SDXL + Union: the union ControlNet is set to its canny type with the native SetUnionControlNetType node.
  * A4 FLUX.1 dev: the template has no FluxGuidance node (3.5 is the model's default); the lock's guidance 3.5 is
    set explicitly with FluxGuidance.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from models import name

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "prompts.json")))
OUT = os.path.join(HERE, "workflows")


def n(cls, **inputs):
    return {"class_type": cls, "inputs": inputs}


def sd(ckpt_row, vae_row, w, steps, cfg, prompt, control=False):
    g = {
        "ckpt": n("CheckpointLoaderSimple", ckpt_name=name(ckpt_row)),
        "pos": n("CLIPTextEncode", text=prompt, clip=["ckpt", 1]),
        "neg": n("CLIPTextEncode", text=P["NEG"], clip=["ckpt", 1]),
        "latent": n("EmptyLatentImage", width=w, height=w, batch_size=1),
        "sampler": n("KSampler", model=["ckpt", 0], seed=0, steps=steps, cfg=cfg, sampler_name="dpmpp_2m",
                     scheduler="karras", positive=["pos", 0], negative=["neg", 0], latent_image=["latent", 0],
                     denoise=1.0),
        "decode": n("VAEDecode", samples=["sampler", 0], vae=["ckpt", 2]),
        "save": n("SaveImage", images=["decode", 0], filename_prefix="x"),
    }
    if vae_row:
        g["vae"] = n("VAELoader", vae_name=name(vae_row))
        g["decode"]["inputs"]["vae"] = ["vae", 0]
    if control:
        g["cn"] = n("ControlNetLoader", control_net_name=name(4))
        g["cn_type"] = n("SetUnionControlNetType", control_net=["cn", 0], type="canny/lineart/anime_lineart/mlsd")
        g["cn_img"] = n("LoadImage", image="cn-canny-1024.png")
        g["cn_apply"] = n("ControlNetApplyAdvanced", positive=["pos", 0], negative=["neg", 0],
                          control_net=["cn_type", 0], image=["cn_img", 0], strength=0.7, start_percent=0.0,
                          end_percent=1.0, vae=["ckpt", 2])
        g["sampler"]["inputs"]["positive"] = ["cn_apply", 0]
        g["sampler"]["inputs"]["negative"] = ["cn_apply", 1]
    return g


def flux1(unet, t5_row, gguf=False):
    return {
        "unet": n("UnetLoaderGGUF", unet_name=unet) if gguf else n("UNETLoader", unet_name=unet, weight_dtype="default"),
        "clip": n("DualCLIPLoader", clip_name1=name(7), clip_name2=name(t5_row), type="flux"),
        "vae": n("VAELoader", vae_name=name(6)),
        "pos": n("CLIPTextEncode", text=P["P1"], clip=["clip", 0]),
        "guid": n("FluxGuidance", conditioning=["pos", 0], guidance=3.5),
        "neg": n("ConditioningZeroOut", conditioning=["pos", 0]),
        "latent": n("EmptySD3LatentImage", width=1024, height=1024, batch_size=1),
        "sampler": n("KSampler", model=["unet", 0], seed=0, steps=20, cfg=1.0, sampler_name="euler",
                     scheduler="simple", positive=["guid", 0], negative=["neg", 0], latent_image=["latent", 0],
                     denoise=1.0),
        "decode": n("VAEDecode", samples=["sampler", 0], vae=["vae", 0]),
        "save": n("SaveImage", images=["decode", 0], filename_prefix="x"),
    }


def flux2_klein(unet_row, te_row):
    return {
        "unet": n("UNETLoader", unet_name=name(unet_row), weight_dtype="default"),
        "clip": n("CLIPLoader", clip_name=name(te_row), type="flux2"),
        "vae": n("VAELoader", vae_name=name(15)),
        "pos": n("CLIPTextEncode", text=P["P1"], clip=["clip", 0]),
        "neg": n("ConditioningZeroOut", conditioning=["pos", 0]),
        "guider": n("CFGGuider", model=["unet", 0], positive=["pos", 0], negative=["neg", 0], cfg=1.0),
        "ksel": n("KSamplerSelect", sampler_name="euler"),
        "sched": n("Flux2Scheduler", steps=4, width=1024, height=1024),
        "noise": n("RandomNoise", noise_seed=0),
        "latent": n("EmptyFlux2LatentImage", width=1024, height=1024, batch_size=1),
        "sampler": n("SamplerCustomAdvanced", noise=["noise", 0], guider=["guider", 0], sampler=["ksel", 0],
                     sigmas=["sched", 0], latent_image=["latent", 0]),
        "decode": n("VAEDecode", samples=["sampler", 0], vae=["vae", 0]),
        "save": n("SaveImage", images=["decode", 0], filename_prefix="x"),
    }


def flux3(unet_row, te_row):
    return {
        "unet": n("UNETLoader", unet_name=name(unet_row), weight_dtype="default"),
        "clip": n("CLIPLoader", clip_name=name(te_row), type="flux3"),
        "vae": n("VAELoader", vae_name=name(15)),
        "pos": n("CLIPTextEncode", text=P["P1"], clip=["clip", 0]),
        "neg": n("CLIPTextEncode", text="", clip=["clip", 0]),
        "latent": n("EmptyFlux2LatentImage", width=1024, height=1024, batch_size=1),
        "sampler": n("KSampler", model=["unet", 0], seed=0, steps=15, cfg=1.0, sampler_name="er_sde",
                     scheduler="simple", positive=["pos", 0], negative=["neg", 0], latent_image=["latent", 0],
                     denoise=1.0),
        "decode": n("VAEDecode", samples=["sampler", 0], vae=["vae", 0]),
        "save": n("SaveImage", images=["decode", 0], filename_prefix="x"),
    }


def zimage(control=False):
    g = {
        "unet": n("UNETLoader", unet_name=name(23), weight_dtype="default"),
        "clip": n("CLIPLoader", clip_name=name(14), type="lumina2"),
        "vae": n("VAELoader", vae_name=name(6)),
        "pos": n("CLIPTextEncode", text=P["P1"], clip=["clip", 0]),
        "neg": n("ConditioningZeroOut", conditioning=["pos", 0]),
        "msamp": n("ModelSamplingAuraFlow", model=["unet", 0], shift=3.0),
        "latent": n("EmptySD3LatentImage", width=1024, height=1024, batch_size=1),
        "sampler": n("KSampler", model=["msamp", 0], seed=0, steps=8, cfg=1.0, sampler_name="res_multistep",
                     scheduler="simple", positive=["pos", 0], negative=["neg", 0], latent_image=["latent", 0],
                     denoise=1.0),
        "decode": n("VAEDecode", samples=["sampler", 0], vae=["vae", 0]),
        "save": n("SaveImage", images=["decode", 0], filename_prefix="x"),
    }
    if control:
        g["patch"] = n("ModelPatchLoader", name=name(24))
        g["cn_img"] = n("LoadImage", image="cn-canny-1024.png")
        g["cn"] = n("QwenImageDiffsynthControlnet", model=["msamp", 0], model_patch=["patch", 0], vae=["vae", 0],
                    image=["cn_img", 0], strength=0.75)
        g["sampler"]["inputs"]["model"] = ["cn", 0]
    return g


def anima():
    return {
        "unet": n("UNETLoader", unet_name=name(25), weight_dtype="default"),
        "clip": n("CLIPLoader", clip_name=name(26), type="stable_diffusion"),
        "vae": n("VAELoader", vae_name=name(27)),
        "pos": n("CLIPTextEncode", text=P["P2"], clip=["clip", 0]),
        "neg": n("CLIPTextEncode", text=P["NEG_ANIMA_TEMPLATE"], clip=["clip", 0]),
        "latent": n("EmptyLatentImage", width=1024, height=1024, batch_size=1),
        "sampler": n("KSampler", model=["unet", 0], seed=0, steps=30, cfg=4.0, sampler_name="er_sde",
                     scheduler="simple", positive=["pos", 0], negative=["neg", 0], latent_image=["latent", 0],
                     denoise=1.0),
        "decode": n("VAEDecode", samples=["sampler", 0], vae=["vae", 0]),
        "save": n("SaveImage", images=["decode", 0], filename_prefix="x"),
    }


def qwen(gguf):
    return {
        "unet": n("UnetLoaderGGUF", unet_name=name(29)) if gguf else n("UNETLoader", unet_name=name(28), weight_dtype="default"),
        "clip": n("CLIPLoader", clip_name=name(30), type="qwen_image"),
        "vae": n("VAELoader", vae_name=name(31)),
        "enc": n("TextEncodeQwenImage21", clip=["clip", 0], prompt=P["P1"], negative_prompt="", resolution=1024),
        "latent": n("EmptyLatentImage", width=1024, height=1024, batch_size=1),
        "sampler": n("KSampler", model=["unet", 0], seed=0, steps=40, cfg=1.0, sampler_name="euler",
                     scheduler="simple", positive=["enc", 0], negative=["enc", 1], latent_image=["latent", 0],
                     denoise=1.0),
        "decode": n("VAEDecode", samples=["sampler", 0], vae=["vae", 0]),
        "save": n("SaveImage", images=["decode", 0], filename_prefix="x"),
    }


def esrgan():
    return {
        "img": n("LoadImage", image="up-in-1024.png"),
        "up": n("UpscaleModelLoader", model_name=name(32)),
        "run": n("ImageUpscaleWithModel", upscale_model=["up", 0], image=["img", 0]),
        "save": n("SaveImage", images=["run", 0], filename_prefix="x"),
    }


def seedvr2():
    return {
        "img": n("LoadImage", image="up-in-1024.png"),
        "join": n("JoinImageWithAlpha", image=["img", 0], alpha=["img", 1]),
        "resize": n("ResizeImageMaskNode", input=["join", 0], **{"resize_type": "scale by multiplier",
                    "resize_type.multiplier": 2.0}, scale_method="lanczos"),
        "pre": n("SeedVR2Preprocess", resized_images=["resize", 0]),
        "vae": n("VAELoader", vae_name=name(34)),
        "unet": n("UNETLoader", unet_name=name(33), weight_dtype="default"),
        "enc": n("VAEEncodeTiled", pixels=["pre", 0], vae=["vae", 0], tile_size=512, overlap=128, temporal_size=4096,
                 temporal_overlap=8),
        "cond": n("SeedVR2Conditioning", model=["unet", 0], vae_conditioning=["enc", 0]),
        "sampler": n("KSampler", model=["unet", 0], seed=0, steps=1, cfg=1.0, sampler_name="euler", scheduler="simple",
                     positive=["cond", 0], negative=["cond", 1], latent_image=["enc", 0], denoise=1.0),
        "dec": n("VAEDecodeTiled", samples=["sampler", 0], vae=["vae", 0], tile_size=512, overlap=128,
                 temporal_size=4096, temporal_overlap=8),
        "post": n("SeedVR2PostProcessing", images=["dec", 0], original_resized_images=["resize", 0],
                  color_correction_method="none"),
        "save": n("SaveImage", images=["post", 0], filename_prefix="x"),
    }


def flux2_dev():
    return {
        "unet": n("UnetLoaderGGUF", unet_name=name(35)),
        "clip": n("CLIPLoader", clip_name=name(36), type="flux2"),
        "vae": n("VAELoader", vae_name=name(37)),
        "pos": n("CLIPTextEncode", text=P["P1"], clip=["clip", 0]),
        "guid": n("FluxGuidance", conditioning=["pos", 0], guidance=4.0),
        "guider": n("BasicGuider", model=["unet", 0], conditioning=["guid", 0]),
        "ksel": n("KSamplerSelect", sampler_name="euler"),
        "sched": n("Flux2Scheduler", steps=50, width=1024, height=1024),
        "noise": n("RandomNoise", noise_seed=0),
        "latent": n("EmptyFlux2LatentImage", width=1024, height=1024, batch_size=1),
        "sampler": n("SamplerCustomAdvanced", noise=["noise", 0], guider=["guider", 0], sampler=["ksel", 0],
                     sigmas=["sched", 0], latent_image=["latent", 0]),
        "decode": n("VAEDecode", samples=["sampler", 0], vae=["vae", 0]),
        "save": n("SaveImage", images=["decode", 0], filename_prefix="x"),
    }


ARMS = {
    "A1": sd(1, 2, 512, 25, 7.0, P["P1"]),
    "A2": sd(3, None, 1024, 30, 5.0, P["P1"]),
    "A3": sd(3, None, 1024, 30, 5.0, P["P3"], control=True),
    "A4a": flux1(name(5), 8),
    "A4b": flux1(name(10), 9),
    "A4c": flux1(name(11), 9, gguf=True),
    "A4d": flux1(name(12), 9, gguf=True),
    "A5": flux2_klein(13, 14),
    "A5b": flux2_klein(16, 17),
    "A6-INT8": flux3(18, 20),
    "A6-BF16": flux3(19, 21),
    "A7": zimage(),
    "A7b": zimage(control=True),
    "A8": anima(),
    "A9-BF16": qwen(gguf=False),
    "A9-GGUF": qwen(gguf=True),
    "A11-ESRGAN": esrgan(),
    "A11-SeedVR2": seedvr2(),
    "A12": flux2_dev(),
}
A7b_prompt = P["P3"]
ARMS["A7b"]["pos"]["inputs"]["text"] = A7b_prompt

# Where run_arm.py writes the seed: (node id, input name). ESRGAN has no seed (see README, amendment note).
SEED_PATH = {a: ("noise", "noise_seed") if "noise" in g else ("sampler", "seed") for a, g in ARMS.items() if a != "A11-ESRGAN"}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for arm, g in ARMS.items():
        json.dump(g, open(os.path.join(OUT, f"{arm}.json"), "w"), indent=1)
    json.dump(SEED_PATH, open(os.path.join(OUT, "seed_paths.json"), "w"), indent=1)
    print(len(ARMS), "workflows written to", OUT)
