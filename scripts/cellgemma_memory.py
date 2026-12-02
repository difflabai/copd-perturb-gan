"""Use CellGemma's exact pretrained per-layer token table without keeping it all on the GPU."""

import json
from pathlib import Path

import torch
from safetensors import safe_open
from transformers import AutoModelForCausalLM, BitsAndBytesConfig


class HostEmbedding(torch.nn.Module):
    def __init__(self, weights, scale):
        super().__init__()
        self.weights = weights
        self.scale = scale

    def forward(self, input_ids):
        # Gather only the requested rows and perform the original scaling in the compute dtype.
        rows = torch.nn.functional.embedding(input_ids.cpu(), self.weights).to(
            device=input_ids.device, dtype=torch.bfloat16
        )
        return rows * self.scale


def load_model(snapshot, device):
    key = "model.embed_tokens_per_layer.weight"
    with (Path(snapshot) / "model.safetensors.index.json").open() as f:
        shard = json.load(f)["weight_map"][key]
    with safe_open(str(Path(snapshot) / shard), framework="pt", device="cpu") as f:
        weight = f.get_tensor(key)
    # The explicit child map avoids moving the six-gigabyte token lookup table during model loading.
    children = [
        "model.embed_tokens",
        "model.layers",
        "model.norm",
        "model.rotary_emb",
        "model.per_layer_model_projection",
        "model.per_layer_projection_norm",
        "lm_head",
    ]
    mapping = {k: device for k in children}
    mapping["model.embed_tokens_per_layer"] = "cpu"
    model = AutoModelForCausalLM.from_pretrained(
        snapshot,
        device_map=mapping,
        dtype=torch.bfloat16,
        quantization_config=BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            llm_int8_enable_fp32_cpu_offload=True,
        ),
    ).eval()
    scale = model.model.embed_tokens_per_layer.scalar_embed_scale
    model.model.embed_tokens_per_layer = HostEmbedding(weight, scale)
    return model
