"""Unit tests for nvcert_kit.gpu_planner and CLI."""

import json

import pytest

from nvcert_kit.cli import main
from nvcert_kit.gpu_planner import estimate_llm_vram, list_cert_tracks


def test_estimate_llm_vram_70b_inference_and_training() -> None:
    inf_h100 = estimate_llm_vram(70.0, precision="BF16", mode="inference", gpu_model="H100-80GB")
    assert inf_h100.weights_gb == 140.0
    assert inf_h100.min_gpus_required >= 2

    inf_b200_fp8 = estimate_llm_vram(70.0, precision="FP8", mode="inference", gpu_model="B200-192GB")
    assert inf_b200_fp8.min_gpus_required == 1

    train_70b = estimate_llm_vram(70.0, precision="BF16", mode="training", gpu_model="H100-80GB")
    assert train_70b.min_gpus_required > inf_h100.min_gpus_required


def test_list_cert_tracks() -> None:
    tracks = list_cert_tracks()
    codes = {t["code"] for t in tracks}
    assert {"NCA-GENL", "NCP-AII", "NCP-AIN"}.issubset(codes)


def test_cli_vram_and_fat_tree(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["vram", "--params-b", "8", "--precision", "FP8", "--gpu", "H100-80GB"]) == 0
    vram_out = json.loads(capsys.readouterr().out)
    assert vram_out["min_gpus_required"] == 1

    assert main(["fat-tree", "--gpus", "64", "--gen", "NDR"]) == 0
    ft_out = json.loads(capsys.readouterr().out)
    assert ft_out["leaf_switches"] >= 2
