"""gpumesh: ComfyUI nodes a GPU-mesh host needs for rented jobs.

MeshLoadCond loads a pre-encoded text prompt (conditioning) that the renter encoded on their own PC and the
GPU Scope agent dropped into this ComfyUI's input folder. The host then never loads the 14 GB LTX-2.5 text
encoder: it needs less download, less RAM, and starts sampling sooner.

Safety: the file comes from someone else's PC, so it is loaded with torch.load(weights_only=True), which
only rebuilds tensors, lists, dicts and plain values and refuses anything that could run code. Only .pt
files directly inside the input folder can be read.
"""
import os

import folder_paths
import torch


class MeshLoadCond:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"file": ("STRING", {"default": ""})}}

    RETURN_TYPES = ("CONDITIONING",)
    FUNCTION = "load"
    CATEGORY = "gpumesh"

    @staticmethod
    def _path(file):
        base = os.path.abspath(folder_paths.get_input_directory())
        p = os.path.abspath(os.path.join(base, os.path.basename(str(file))))
        if os.path.dirname(p) != base or not p.endswith(".pt"):
            raise ValueError(f"MeshLoadCond only reads .pt files in the input folder, not {file!r}")
        return p

    @classmethod
    def IS_CHANGED(cls, file):
        try:
            p = cls._path(file)
            return os.path.getmtime(p) if os.path.exists(p) else 0
        except ValueError:
            return 0

    def load(self, file):
        cond = torch.load(self._path(file), map_location="cpu", weights_only=True)
        if not isinstance(cond, list) or not cond or not torch.is_tensor(cond[0][0]):
            raise ValueError("not a conditioning file")
        return (cond,)


NODE_CLASS_MAPPINGS = {"MeshLoadCond": MeshLoadCond}
NODE_DISPLAY_NAME_MAPPINGS = {"MeshLoadCond": "Load encoded prompt (GPU mesh)"}
