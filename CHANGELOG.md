# Changelog

All notable changes to **nvidia** (`nvcert-kit`) are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-25

### Added
- **InfiniBand NDR/XDR Fat-Tree Fabric Designer (`nvcert_kit/infiniband.py`, #2):** Two-tier rail-optimized leaf/spine switch & cable BOM calculator with bisection bandwidth and NCCL Ring-AllReduce bus bandwidth estimator.
- **GPU VRAM Sizing & Certification Planner (`nvcert_kit/gpu_planner.py`, `nvcert_kit/cli.py`, #3):** LLM inference and AdamW training VRAM sizing across `A100-80GB`, `H100-80GB`, `H200-141GB`, and `B200-192GB`, NVIDIA certification track catalog (`NCA-GENL`, `NCP-AII`, `NCP-AIN`), and `nvcert-cli`.
- **Documentation, CI & Release Packaging (`README.md`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`):** Added top-level `README.md`, `LICENSE`, `SECURITY.md`, Ruff/Bandit/pytest CI, and automated wheel/sdist/`SHA256SUMS.txt` GitHub Releases.
