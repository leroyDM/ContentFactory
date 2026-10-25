"""Shared Chatterbox Hindi engine; preserves the listener-approved News synthesis."""
import importlib.metadata
import os
from pathlib import Path
import random
import sys
import time
import hashlib

def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def verify_assets(identity, assets, reference, *, runtime=True):
    assets, reference = Path(assets), Path(reference)
    if identity.get("engine") != "chatterbox-hindi-v1":
        raise ValueError("The approved Chatterbox Hindi engine is required.")
    for name, version in (identity["runtime"].items() if runtime else []):
        if importlib.metadata.version(name) != version:
            raise ValueError(f"Approved News voice runtime changed: {name}")
    for base, entries in ((assets/"Weights", identity["assets"]["files"]),
                          (assets/"Runtime", identity["source_files"])):
        for item in entries:
            path = (base/item["file"]).resolve()
            if not path.is_relative_to(base.resolve()) or digest(path) != item["sha256"]:
                raise ValueError("Approved News voice asset changed: "+item["file"])
    if digest(reference) != identity["reference_sha256"]:
        raise ValueError("Approved synthetic Aman reference changed.")
    return reference

class Voice:
    def __init__(self, identity, assets, reference):
        assets = Path(assets)
        self.identity = identity
        self.reference = verify_assets(identity, assets, reference)
        os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
        sys.path.insert(0, str(assets/"Runtime/chatterbox/src"))
        import numpy as np
        import torch
        import soundfile as sf
        from chatterbox.tts import ChatterboxTTS
        if not torch.cuda.is_available():
            raise RuntimeError("Approved News CUDA voice runtime unavailable.")
        self.np, self.torch, self.sf = np, torch, sf
        torch.set_num_threads(4)
        print("Loading selected male News voice locally...", flush=True)
        self.model = ChatterboxTTS.from_local(assets/"Weights", "cuda")
        self.observed = {}
        original = self.model.t3.inference
        def observed_inference(*args, **kwargs):
            value = original(*args, **kwargs)
            self.observed.update(natural_end=bool((value[:,-1] == self.model.t3.hp.stop_speech_token).all()),
                                 speech_tokens=int(value.shape[-1]))
            return value
        self.model.t3.inference = observed_inference

    def synthesize(self, text, destination):
        np, torch = self.np, self.torch
        seed = self.identity["seed"]
        random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)
        self.observed.clear()
        started = time.monotonic()
        audio = self.model.generate(text.replace("।", "."), audio_prompt_path=str(self.reference),
                                    **self.identity["settings"])
        values = audio.squeeze().detach().float().cpu().numpy()
        if self.observed.get("natural_end") is not True:
            raise ValueError("Incomplete speech rejected: natural end was not reached.")
        rate = int(self.model.sr)
        if values.ndim != 1 or not values.size or not np.isfinite(values).all():
            raise ValueError("Invalid News speech.")
        peak = float(np.max(np.abs(values)))
        if not .4 <= len(values)/rate <= 39 or peak < .005 or peak >= 1:
            raise ValueError("Unexpected duration, silence or clipping in News speech.")
        destination = Path(destination)
        temporary = destination.with_suffix(".tmp.wav")
        self.sf.write(temporary, values, rate, subtype="PCM_16")
        temporary.replace(destination)
        return {"duration":len(values)/rate, "sample_rate":rate, **self.observed,
                "elapsed_seconds":round(time.monotonic()-started,3), "audio_sha256":digest(destination)}

    def close(self):
        # Remove the observer closure before releasing the model; otherwise it
        # keeps GPU tensors alive in a reference cycle during video rendering.
        if hasattr(self, "model"):
            del self.model.t3.inference
            del self.model
            import gc
            gc.collect()
            self.torch.cuda.empty_cache()
