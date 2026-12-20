"""Write workflows/<arm>.json (API format) and seed_paths.json. Z.json is a byte copy of the image-gen lock's A7.json.
Graphs are the named templates (templates/, read 2026-12-18) flattened, with these choices (pre-reg fill-in F2):
  * P1 goes straight to the text encoder in Z, K-GG, M and Q-GG. Krea's and MOSS's templates also switch on a prompt
    rewriter by default; the lock's "prompt P1" and the G8 bases have no rewriter time, so it's off here.
  * Q-PE wires the enhancer as the template does, and its sampling seed changes with the run seed (the template feeds
    it the subgraph seed). With a fixed seed ComfyUI would cache the rewrite and time nothing.
  * SaveImage instead of SaveImageAdvanced (PNG either way), as in the image-gen lock.
"""
import json, os
from models import name
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "workflows")
P1 = json.load(open(os.path.join(OUT, "Z.json")))["pos"]["inputs"]["text"]


def n(cls, **i):
    return {"class_type": cls, "inputs": i}


def tpl(t):
    return json.load(open(os.path.join(HERE, "templates", t + ".json")))["definitions"]["subgraphs"][0]["nodes"]


def tail(g, vae_row):
    g["vae"] = n("VAELoader", vae_name=name(vae_row))
    g["decode"] = n("VAEDecode", samples=["sampler", 0], vae=["vae", 0])
    g["save"] = n("SaveImage", images=["decode", 0], filename_prefix="x")
    return g


krea = tail({
    "unet": n("UnetLoaderGGUF", unet_name=name(1)),
    "clip": n("CLIPLoader", clip_name=name(3), type="krea2", device="default"),
    "pos": n("CLIPTextEncode", text=P1, clip=["clip", 0]),
    "neg": n("ConditioningZeroOut", conditioning=["pos", 0]),
    "latent": n("EmptyLatentImage", width=1024, height=1024, batch_size=1),
    "sampler": n("KSampler", model=["unet", 0], seed=0, steps=8, cfg=1.0, sampler_name="euler", scheduler="simple",
                 positive=["pos", 0], negative=["neg", 0], latent_image=["latent", 0], denoise=1.0)}, 4)
moss = tail({
    "unet": n("UNETLoader", unet_name=name(5), weight_dtype="default"),
    "clip": n("CLIPLoader", clip_name=name(6), type="moss_image", device="default"),
    "pos": n("CLIPTextEncode", text=P1, clip=["clip", 0]),
    "neg": n("CLIPTextEncode", text="nsfw, worst quality, bad anatomy, watermark, jpeg artifact", clip=["clip", 0]),
    "latent": n("EmptyFlux2LatentImage", width=1024, height=1024, batch_size=1),
    "sampler": n("KSampler", model=["unet", 0], seed=0, steps=25, cfg=2.5, sampler_name="er_sde", scheduler="simple",
                 positive=["pos", 0], negative=["neg", 0], latent_image=["latent", 0], denoise=1.0)}, 7)


def qwen(pe):
    Q = {x["id"]: x for x in tpl("image_qwen_image_2_1_turbo_t2i")}
    g = tail({
        "unet": n("UnetLoaderGGUF", unet_name=name(8)),
        "cache": n("QwenImage21Cache", model=["unet", 0], device="auto", dtype="default"),
        "clip": n("CLIPLoader", clip_name=name(10), type="qwen_image", device="default"),
        "enc": n("TextEncodeQwenImage21", clip=["clip", 0], prompt=P1, negative_prompt="", resolution=1024),
        "latent": n("EmptyLatentImage", width=1024, height=1024, batch_size=1),
        "guider": n("CFGGuider", model=["cache", 0], positive=["enc", 0], negative=["enc", 1], cfg=1.0),
        "ksel": n("KSamplerSelect", sampler_name="euler"),
        "sigmas": n("ManualSigmas", sigmas=Q[484]["widgets_values"][0]),
        "noise": n("RandomNoise", noise_seed=0),
        "sampler": n("SamplerCustomAdvanced", noise=["noise", 0], guider=["guider", 0], sampler=["ksel", 0],
                     sigmas=["sigmas", 0], latent_image=["latent", 0])}, 11)
    if pe:
        g["pe_clip"] = n("CLIPLoader", clip_name=name(12), type="stable_diffusion", device="default")
        g["pe"] = n("TextGenerateV2", clip=["pe_clip", 0], prompt=P1, max_length=4096, sampling_mode="on",
                    **{"sampling_mode.temperature": 1.0, "sampling_mode.top_k": 20, "sampling_mode.top_p": 0.95,
                       "sampling_mode.min_p": 0.0, "sampling_mode.repetition_penalty": 1.0,
                       "sampling_mode.presence_penalty": 1.5, "sampling_mode.seed": 0},
                    thinking=False, use_default_template=True, mtp="auto", system_prompt=Q[475]["widgets_values"][0])
        g["pe_text"] = n("PreviewAny", source=["pe", 0])
        g["enc"]["inputs"]["prompt"] = ["pe_text", 0]
    return g


for arm, g in {"K-GG": krea, "M": moss, "Q-GG": qwen(False), "Q-PE": qwen(True)}.items():
    json.dump(g, open(os.path.join(OUT, arm + ".json"), "w"), indent=1)
S = ["sampler", "seed"]; N = ["noise", "noise_seed"]
json.dump({"Z": [S], "K-GG": [S], "M": [S], "Q-GG": [N], "Q-PE": [N, ["pe", "sampling_mode.seed"]]},
          open(os.path.join(OUT, "seed_paths.json"), "w"), indent=1)
