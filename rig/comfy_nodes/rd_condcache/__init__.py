"""realdrama: cache text conditioning on disk.

LTX-2.5's Gemma-4 text encoder (14.6 GB) and the DiT (17.8 GB) don't fit in 32 GB RAM together, so every clip paged
the DiT back in from disk. Encode every prompt once (RDSaveCond), then sample with RDLoadCond: the encoder is never loaded
during video generation.
"""
import os

import torch

DIR = r"C:\AI\condcache"


class RDSaveCond:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"conditioning": ("CONDITIONING",), "key": ("STRING", {"default": "x"})}}

    RETURN_TYPES = ()
    FUNCTION = "save"
    OUTPUT_NODE = True
    CATEGORY = "realdrama"

    def save(self, conditioning, key):
        os.makedirs(DIR, exist_ok=True)
        cpu = [[c[0].detach().cpu(), {k: (v.detach().cpu() if torch.is_tensor(v) else v) for k, v in c[1].items()}]
               for c in conditioning]
        torch.save(cpu, os.path.join(DIR, key + ".pt"))
        return {}


class RDLoadCond:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"key": ("STRING", {"default": "x"})}}

    RETURN_TYPES = ("CONDITIONING",)
    FUNCTION = "load"
    CATEGORY = "realdrama"

    @classmethod
    def IS_CHANGED(cls, key):
        p = os.path.join(DIR, key + ".pt")
        return os.path.getmtime(p) if os.path.exists(p) else 0

    def load(self, key):
        return (torch.load(os.path.join(DIR, key + ".pt"), map_location="cpu", weights_only=False),)


NODE_CLASS_MAPPINGS = {"RDSaveCond": RDSaveCond, "RDLoadCond": RDLoadCond}
