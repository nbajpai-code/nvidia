"""LLM GPU VRAM sizing (H100/H200/B200) & NVIDIA certification track study planner."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Dict, List

GPU_VRAM_GB: Dict[str, float] = {
    "A100-80GB": 80.0,
    "H100-80GB": 80.0,
    "H200-141GB": 141.0,
    "B200-192GB": 192.0,
}

PRECISION_BYTES: Dict[str, float] = {
    "FP32": 4.0,
    "BF16": 2.0,
    "FP16": 2.0,
    "FP8": 1.0,
    "INT4": 0.5,
}

CERT_TRACKS: Dict[str, Dict[str, object]] = {
    "NCA-GENL": {
        "title": "NVIDIA Certified Associate: Generative AI LLMs",
        "duration_minutes": 60,
        "questions": 50,
        "domains": ["Core ML & AI", "Neural Networks & Transformers", "LLM Prompting & RAG", "NVIDIA AI Ecosystem"],
    },
    "NCP-AII": {
        "title": "NVIDIA Certified Professional: AI Infrastructure",
        "duration_minutes": 90,
        "questions": 65,
        "domains": ["DGX & GPU Architecture", "InfiniBand & Spectrum-X", "Cluster Deployment & BCM", "Storage & Monitoring"],
    },
    "NCP-AIN": {
        "title": "NVIDIA Certified Professional: AI Networking",
        "duration_minutes": 90,
        "questions": 65,
        "domains": ["InfiniBand Architecture", "RDMA & RoCEv2", "NCCL & SHARP Collectives", "Fabric Telemetry & UFM"],
    },
}


@dataclass(frozen=True)
class VramEstimate:
    """Estimated VRAM footprint and minimum GPU count for LLM inference or training."""

    params_billions: float
    precision: str
    mode: str
    weights_gb: float
    kv_or_optimizer_gb: float
    overhead_gb: float
    total_vram_gb: float
    gpu_model: str
    min_gpus_required: int

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def estimate_llm_vram(
    params_billions: float,
    precision: str = "BF16",
    mode: str = "inference",
    gpu_model: str = "H100-80GB",
    batch_size: int = 1,
    context_length: int = 4096,
) -> VramEstimate:
    """Estimate GPU VRAM requirement for LLM inference or AdamW mixed-precision training."""
    prec = precision.strip().upper()
    if prec not in PRECISION_BYTES:
        raise ValueError(f"Unsupported precision '{precision}'. Choose from {sorted(PRECISION_BYTES)}.")
    if gpu_model not in GPU_VRAM_GB:
        raise ValueError(f"Unsupported gpu_model '{gpu_model}'. Choose from {sorted(GPU_VRAM_GB)}.")
    if params_billions <= 0 or batch_size <= 0 or context_length <= 0:
        raise ValueError("params_billions, batch_size, and context_length must be positive.")

    b_per_param = PRECISION_BYTES[prec]
    weights_gb = params_billions * b_per_param

    mode_norm = mode.strip().lower()
    if mode_norm == "inference":
        # Approximate KV-cache scaling (~0.0005 GB per B-params per 1k tokens per batch item)
        extra_gb = params_billions * (context_length / 1024.0) * batch_size * 0.004 * (b_per_param / 2.0)
        overhead_gb = max(1.5, 0.12 * weights_gb)
    elif mode_norm == "training":
        # AdamW mixed-precision: FP32 master weights (4B) + grads (2B) + m/v states (8B) = ~14B/param + activations
        extra_gb = params_billions * 14.0
        overhead_gb = max(4.0, 0.15 * (weights_gb + extra_gb))
    else:
        raise ValueError("mode must be 'inference' or 'training'.")

    total_gb = round(weights_gb + extra_gb + overhead_gb, 2)
    usable_vram = GPU_VRAM_GB[gpu_model] * 0.90  # Reserve 10% headroom
    min_gpus = max(1, math.ceil(total_gb / usable_vram))

    return VramEstimate(
        params_billions=params_billions,
        precision=prec,
        mode=mode_norm,
        weights_gb=round(weights_gb, 2),
        kv_or_optimizer_gb=round(extra_gb, 2),
        overhead_gb=round(overhead_gb, 2),
        total_vram_gb=total_gb,
        gpu_model=gpu_model,
        min_gpus_required=min_gpus,
    )


def list_cert_tracks() -> List[Dict[str, object]]:
    """Return structured NVIDIA certification exam metadata."""
    return [{"code": code, **meta} for code, meta in sorted(CERT_TRACKS.items())]
