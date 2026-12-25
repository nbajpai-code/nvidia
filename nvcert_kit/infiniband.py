"""InfiniBand NDR/XDR rail-optimized fat-tree topology & NCCL AllReduce bandwidth calculator."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Dict

IB_SPECS: Dict[str, Dict[str, float]] = {
    "HDR": {"port_gbps": 200.0, "switch_radix": 40.0},
    "NDR": {"port_gbps": 400.0, "switch_radix": 64.0},
    "XDR": {"port_gbps": 800.0, "switch_radix": 144.0},
}


@dataclass(frozen=True)
class FabricDesign:
    """Two-tier non-blocking rail-optimized InfiniBand fat-tree design."""

    generation: str
    gpu_count: int
    gpus_per_node: int
    node_count: int
    switch_radix: int
    leaf_switches: int
    spine_switches: int
    total_switches: int
    total_cables: int
    bisection_bandwidth_tbps: float
    oversubscription_ratio: float

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def design_fat_tree(
    gpu_count: int,
    generation: str = "NDR",
    gpus_per_node: int = 8,
    oversubscription: float = 1.0,
) -> FabricDesign:
    """Compute a 2-tier rail-optimized fat-tree switch & cable BOM for a GPU cluster."""
    gen = generation.strip().upper()
    if gen not in IB_SPECS:
        raise ValueError(f"Unsupported InfiniBand generation '{generation}'. Choose from {sorted(IB_SPECS)}.")
    if gpu_count <= 0 or gpus_per_node <= 0:
        raise ValueError("gpu_count and gpus_per_node must be positive.")
    if oversubscription < 1.0:
        raise ValueError("oversubscription must be >= 1.0.")

    spec = IB_SPECS[gen]
    radix = int(spec["switch_radix"])
    port_gbps = float(spec["port_gbps"])
    node_count = math.ceil(gpu_count / gpus_per_node)
    total_host_ports = node_count * gpus_per_node

    # Split leaf radix into downlinks and uplinks respecting oversubscription ratio
    uplinks_per_leaf = max(1, int(radix / (1.0 + oversubscription)))
    downlinks_per_leaf = radix - uplinks_per_leaf
    max_two_tier_ports = (radix // 2) * radix
    if total_host_ports > max_two_tier_ports and oversubscription == 1.0:
        raise ValueError(
            f"{total_host_ports} host ports exceed 2-tier non-blocking {gen} limit ({max_two_tier_ports}); "
            "use a 3-tier fat-tree or increase oversubscription."
        )

    leaf_switches = math.ceil(total_host_ports / downlinks_per_leaf)
    total_uplinks = leaf_switches * uplinks_per_leaf
    spine_switches = math.ceil(total_uplinks / radix) if leaf_switches > 1 else 0
    total_switches = leaf_switches + spine_switches
    total_cables = total_host_ports + (total_uplinks if spine_switches > 0 else 0)

    # Full-duplex bisection bandwidth in Tbps
    bisection_tbps = round((total_host_ports * port_gbps / oversubscription) / 1000.0, 2)
    actual_ratio = round(downlinks_per_leaf / uplinks_per_leaf, 2)

    return FabricDesign(
        generation=gen,
        gpu_count=gpu_count,
        gpus_per_node=gpus_per_node,
        node_count=node_count,
        switch_radix=radix,
        leaf_switches=leaf_switches,
        spine_switches=spine_switches,
        total_switches=total_switches,
        total_cables=total_cables,
        bisection_bandwidth_tbps=bisection_tbps,
        oversubscription_ratio=actual_ratio,
    )


def allreduce_bus_bandwidth_gbps(
    message_bytes: int,
    elapsed_seconds: float,
    world_size: int,
) -> float:
    """Compute NCCL Ring-AllReduce bus bandwidth in GB/s: algbw * 2*(n-1)/n."""
    if message_bytes <= 0 or elapsed_seconds <= 0 or world_size < 2:
        raise ValueError("message_bytes > 0, elapsed_seconds > 0, and world_size >= 2 required.")
    alg_bw_gbs = (message_bytes / 1e9) / elapsed_seconds
    bus_bw_gbs = alg_bw_gbs * (2.0 * (world_size - 1) / world_size)
    return round(bus_bw_gbs, 3)
