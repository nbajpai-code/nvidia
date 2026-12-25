# NVIDIA AI Infrastructure, InfiniBand & Certification Guide (`nvcert-kit`)

[![CI](https://github.com/nbajpai-code/nvidia/actions/workflows/ci.yml/badge.svg)](https://github.com/nbajpai-code/nvidia/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/nbajpai-code/nvidia)](https://github.com/nbajpai-code/nvidia/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Curated guides for **NVIDIA Certifications** (`NCA-GENL`, `NCP-AII`, `NCP-AIN`), **InfiniBand NDR/XDR networking**, and the zero-dependency **`nvcert-kit`** CLI for fat-tree fabric sizing, NCCL bus bandwidth analysis, and LLM GPU VRAM planning.

## Contents
- **[NVIDIA Certification Guide](nvidia_certification_guide_2025.md)** — Comprehensive exam tracks, blueprints, and study guides
- **[NVIDIA Certification Reference List](nvidia.md)** — Official resources and NVIDIA DLI paths
- **[InfiniBand Deep Dive](infiniband.md)** — Rail-optimized fabrics, RDMA, and collective networking

## Quick Start (`nvcert-cli`)
```bash
pip install -e .
nvcert-cli fat-tree --gpus 256 --gen NDR
nvcert-cli vram --params-b 70 --precision BF16 --mode inference --gpu H100-80GB
nvcert-cli nccl-busbw --bytes 1000000000 --seconds 0.05 --ranks 8
nvcert-cli certs
```
