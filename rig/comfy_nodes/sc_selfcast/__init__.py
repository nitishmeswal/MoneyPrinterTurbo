"""selfcast: helper nodes for lip-syncing LTX-2.5 to a given voice track.

SCFreezeLatent gives a latent an all-zero noise mask of exactly its own shape, so the sampler keeps it as is.
Used on the audio latent of the user's (or cloned) voice: LTXVConcatAVLatent carries the mask into the joint AV latent,
LTX then generates only the video, lip-synced to the frozen audio ("frozen audio latent" image+audio -> video).
"""
import torch


class SCFreezeLatent:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"samples": ("LATENT",)}}

    RETURN_TYPES = ("LATENT",)
    FUNCTION = "freeze"
    CATEGORY = "selfcast"

    def freeze(self, samples):
        out = dict(samples)
        out["noise_mask"] = torch.zeros_like(samples["samples"])
        return (out,)


NODE_CLASS_MAPPINGS = {"SCFreezeLatent": SCFreezeLatent}
