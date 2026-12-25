"""Unit tests for nvcert_kit.infiniband."""

import pytest

from nvcert_kit.infiniband import allreduce_bus_bandwidth_gbps, design_fat_tree


def test_design_fat_tree_ndr_256_gpus() -> None:
    design = design_fat_tree(gpu_count=256, generation="NDR", gpus_per_node=8)
    assert design.node_count == 32
    assert design.leaf_switches == 8
    assert design.spine_switches == 4
    assert design.bisection_bandwidth_tbps == 102.4
    assert design.oversubscription_ratio == 1.0


def test_design_fat_tree_xdr_1024_gpus() -> None:
    design = design_fat_tree(gpu_count=1024, generation="XDR", gpus_per_node=8)
    assert design.switch_radix == 144
    assert design.bisection_bandwidth_tbps == 819.2
    assert design.total_switches > design.leaf_switches


def test_allreduce_bus_bandwidth_calculation() -> None:
    # 1 GB message in 0.05s across 8 ranks -> algbw=20 GB/s -> busbw=20 * 14/8 = 35.0 GB/s
    bw = allreduce_bus_bandwidth_gbps(1_000_000_000, 0.05, 8)
    assert bw == 35.0


def test_invalid_inputs_raise() -> None:
    with pytest.raises(ValueError):
        design_fat_tree(64, generation="QDR")
    with pytest.raises(ValueError):
        allreduce_bus_bandwidth_gbps(1000, 0.1, 1)
