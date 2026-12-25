"""Zero-dependency CLI for nvcert-kit."""

from __future__ import annotations

import argparse
import json
from typing import List, Optional

from nvcert_kit.__version__ import __version__
from nvcert_kit.gpu_planner import estimate_llm_vram, list_cert_tracks
from nvcert_kit.infiniband import allreduce_bus_bandwidth_gbps, design_fat_tree


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="nvcert-cli", description="NVIDIA InfiniBand, GPU VRAM & Cert CLI")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    ft = sub.add_parser("fat-tree", help="Design a 2-tier rail-optimized InfiniBand fat-tree")
    ft.add_argument("--gpus", type=int, required=True)
    ft.add_argument("--gen", default="NDR", choices=["HDR", "NDR", "XDR"])
    ft.add_argument("--gpus-per-node", type=int, default=8)
    ft.add_argument("--oversubscription", type=float, default=1.0)

    vram = sub.add_parser("vram", help="Estimate GPU VRAM & minimum GPU count for an LLM")
    vram.add_argument("--params-b", type=float, required=True, help="Model size in billions of parameters")
    vram.add_argument("--precision", default="BF16", choices=["FP32", "BF16", "FP16", "FP8", "INT4"])
    vram.add_argument("--mode", default="inference", choices=["inference", "training"])
    vram.add_argument("--gpu", default="H100-80GB", choices=["A100-80GB", "H100-80GB", "H200-141GB", "B200-192GB"])

    nccl = sub.add_parser("nccl-busbw", help="Compute NCCL Ring-AllReduce bus bandwidth (GB/s)")
    nccl.add_argument("--bytes", type=int, required=True)
    nccl.add_argument("--seconds", type=float, required=True)
    nccl.add_argument("--ranks", type=int, required=True)

    sub.add_parser("certs", help="List supported NVIDIA certification tracks")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "fat-tree":
        out = design_fat_tree(args.gpus, generation=args.gen, gpus_per_node=args.gpus_per_node, oversubscription=args.oversubscription)
        print(json.dumps(out.to_dict(), indent=2))
    elif args.command == "vram":
        out = estimate_llm_vram(args.params_b, precision=args.precision, mode=args.mode, gpu_model=args.gpu)
        print(json.dumps(out.to_dict(), indent=2))
    elif args.command == "nccl-busbw":
        bw = allreduce_bus_bandwidth_gbps(args.bytes, args.seconds, args.ranks)
        print(json.dumps({"bus_bandwidth_gb_per_s": bw}, indent=2))
    elif args.command == "certs":
        print(json.dumps(list_cert_tracks(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
