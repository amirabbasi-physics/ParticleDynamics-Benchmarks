# ParticleDynamics v1.0.5 — GPU Speed & Accuracy Benchmarks

[![Engine Repo](https://img.shields.io/badge/Engine-ParticleDynamics%20v1.0.5-0072B2)](https://github.com/amirabbasi-physics/ParticleDynamics.jl)
[![LJPME Study](https://img.shields.io/badge/Deep--Dive-3--Page%20LJPME%20PDF-0B3C5D)](https://github.com/amirabbasi-physics/ljpme-section-s6-benchmarks/blob/main/report/report.pdf)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Independent, parameter-matched GPU benchmarks of **[ParticleDynamics v1.0.5](https://github.com/amirabbasi-physics/ParticleDynamics.jl)** (pure Julia + CUDA, MIT-licensed) against three established molecular dynamics stacks on a single **NVIDIA GeForce RTX 3090 (24 GiB)**:

1. **OpenMM 8.4 (Stock CUDA)** — mixed precision, deterministic forces
2. **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** — NVIDIA's C++/CUDA-accelerated OpenMM plugin (`nv-openmm-plugin`)
3. **GROMACS 2026.2 GPU** — mixed precision (`-nb gpu -pme gpu -update gpu` for truncated LJ; CPU-PME fallback for LJPME)

All **ParticleDynamics** runs enforce **deterministic 64-bit fixed-point force accumulation (`:fixed64`)** and **`:df64` SETTLE** constraints with zero GPU-SKU hardcoding.

---

## Executive Summary (At a Glance)

| Established Package | Benchmark Suite (NVIDIA RTX 3090) | ParticleDynamics v1.0.5 Speedup | Accuracy & Stability Condition |
| :--- | :--- | :---: | :--- |
| **OpenMM 8.4 (Stock CUDA)** | 5 official biomolecular & `100k`-water systems (`PME 0.90 nm`, `4 fs` HMR) | **2.51× – 3.05×** (`NVT`/`NPT-MC`)<br>**3.01× – 3.29×** (`NPT-CR`) | Identical `4 fs` HMR + rigid water/H-bond constraints, deterministic forces |
| **OpenMM 8.4 (Stock CUDA)** | Full lattice dispersion `LJPME 0.70 nm` (5 biomolecular & `100k`-water systems) | **2.99× – 3.96×** (`NVT`/`NPT-MC`)<br>**3.51× – 4.21×** (`NPT-CR`)<br>**3.24× – 4.42×** (`M=2` RESPA) | Full periodic $1/r^6$ dispersion + electrostatics |
| **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** | Full lattice dispersion `LJPME 0.70 nm` (5 biomolecular & `100k`-water systems) | **1.16× – 1.30×** (`NVT M=1`)<br>**1.30× – 1.61×** (`NPT-MC`, 5/5)<br>**1.36× – 1.69×** (`NPT-CR`, 5/5) | **15 / 15 clean sweep** across `DHFR`, `TYK2`, `BACE`, `ApoA1`, `Water 100k` (`1.29×–1.49×` NVT with `M=2` RESPA) |
| **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** | Truncated-LJ `PME 0.90 nm` (NVIDIA's Fig. 2 benchmark, `4 fs` HMR) | **1.04× – 1.09×** (`NPT-MC`, 5/5)<br>**1.11× – 1.16×** (`NPT-CR`, 5/5)<br>**0.98× – 1.07×** (`NVT M=1`, 4/5) | **5 / 5 NPT-MC**, **5 / 5 NPT-CR**, **4 / 5 NVT** at `M=1` (**5 / 5 NVT**, `1.01×–1.09×`, with symplectic `M=2` RESPA) |
| **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** | General fluids (`Argon 10k/100k`, `30k` SPC/E, `31.8k` `5M NaCl`) | **1.33× – 1.54×** (`Argon`)<br>**1.04× – 1.39×** (`SPC/E 30k`)<br>**0.97× – 1.08×** (`0.9 nm`) / **1.17× – 1.26×** (`1.0 nm` `5M NaCl`) | **#1 single-frame force accuracy (`6 / 6`)** vs. exact `128³ Float64` Ewald reference |
| **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** | Long-range $1/r^6$ dispersion accuracy & inhomogeneous boxes (Carlson *et al.* SI S6) | **1.19×** bulk `1.0 nm` (**2.38×** `1.5 nm`) at iso-tol; **1.05×** at `tol=1e-4` | **2.34×** tighter error at iso-tol; **170×** tighter at default `tol=1e-4`; `cuPotential 0.3.5` fails at bulk $r_c\ge 1.75\text{ nm}$ & crashes (`CUDA __trap()`) on all droplets & slabs |
| **GROMACS 2026.2 GPU** | General fluids & electrolytes (`Argon 10k/100k`, `30k` SPC/E, `31.8k` `5M NaCl`) | **1.84× – 1.91×** (`30k` water & `5M NaCl` `0.9 nm`)<br>**1.70× – 1.81×** (`1.0 nm`)<br>**1.21× – 2.17×** (`Argon`) | **12 / 12 clean sweep** at tighter force accuracy (`#1` vs. exact `128³ Float64` Ewald) |
| **GROMACS 2026.2 GPU** | Long-range $1/r^6$ LJPME (bulk, vacuum droplet, planar slab — Carlson *et al.* SI S6) | **3.99× – 22.3×** bulk & **22.7× – 58.0×** droplet (iso-grid)<br>**30.3× / 363×** (`DispersionESP`)<br>**11.7× – 16.4×** slab $\gamma_{lv}$ | Exact error parity on iso-grid `DispersionPME`; **170× – 2,446×** tighter error (`0` spurious repulsive flips at `tol=1e-5`) on `DispersionESP`; recovers $\gamma_\infty = 61.88\text{ mN/m}$ directly |

> **Transparency — Where Other Packages Lead:**
> - On a small `4,096`-water bulk box with **truncated force-switch LJ** ($r_c = 1.0\text{ nm}$, no long-range dispersion), GROMACS 2026.2 GPU is **12.8% faster** than iso-grid ParticleDynamics (`1,835.5` vs. `1,627.5 ns/day`), while ParticleDynamics reaches `97.3%` (iso-grid) to `1.13×` (`tol=5e-4`) on the `10³ nm` water droplet.
> - At `M=1` (zero multi-timestepping) NVT on `PME 0.90 nm`, `OpenMM + cuPotential` edges out ParticleDynamics by `1.7%` on `BACE` (`4,143` vs. `4,074 st/s`) and `2.9%` on `5M NaCl` `0.90 nm` (`8,841` vs. `8,596 st/s`); ParticleDynamics wins both on NPT and at `r_c = 1.00 nm` / `LJPME` / `M=2` RESPA.

---

## 1. Biomolecular & `100k`-Water Benchmarks (`OpenMM 8.4` & `NVIDIA cuPotential 0.3.5`)

Exact protocol from the public `NVIDIA/cuPotential` benchmark suite (`dt = 4 fs` with `1.5 amu` hydrogen mass repartitioning, rigid TIP3P SETTLE, `HBonds` constraint clusters, barostat frequency `25`, medians of 3 repeats on RTX 3090). Raw data: [`data/biomolecular_rtx3090.csv`](data/biomolecular_rtx3090.csv).

![Biomolecular and 100k-Water Benchmarks](figures/fig1_biomolecular_benchmarks.png)

### Key Throughput Table (`steps/s` on RTX 3090; higher is faster)

| System (Atoms) | Protocol | Ensemble | Stock OpenMM 8.4 | OpenMM + cuPotential 0.3.5 | **ParticleDynamics v1.0.5 (`M=1`)** | **PD `M=2` RESPA** | **PD (`M=1`) vs. OpenMM / cuPotential** |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **DHFR** (23,558) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 3,630 / 2,966 | 9,219 / 8,346 | **9,880 / 9,036 / 9,508** | **9,938** | **2.72–3.21×** / **1.07–1.14×** |
| **TYK2** (48,940) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 2,196 / 1,804 | 5,502 / 4,800 | **5,565 / 5,130 / 5,424** | **5,665** | **2.53–3.01×** / **1.01–1.13×** |
| **BACE** (69,983) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 1,620 / 1,326 | 4,143 / 3,677 | **4,074 / 3,806 / 4,072** | **4,175** | **2.51–3.07×** / **0.98–1.11×** |
| **ApoA1** (92,224) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 1,119 / 938 | 2,878 / 2,607 | **3,018 / 2,838 / 2,941** | **3,130** | **2.70–3.14×** / **1.05–1.13×** |
| **Water 100k** (100,002) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 1,189 / 997 | 3,219 / 2,837 | **3,261 / 3,015 / 3,281** | **3,443** | **2.74–3.29×** / **1.01–1.16×** |
| **DHFR** (23,558) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 3,012 / 2,465 | 7,519 / 6,034 | **9,772 / 8,946 / 9,387** | **10,287** | **3.24–3.81×** / **1.30–1.56×** |
| **TYK2** (48,940) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 1,839 / 1,532 | 4,253 / 3,193 | **5,495 / 5,139 / 5,381** | **5,951** | **2.99–3.51×** / **1.29–1.69×** |
| **BACE** (69,983) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 1,232 / 1,026 | 3,385 / 2,850 | **3,922 / 3,708 / 3,872** | **4,363** | **3.18–3.77×** / **1.16–1.36×** |
| **ApoA1** (92,224) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 896 / 768 | 2,313 / 1,953 | **2,826 / 2,694 / 2,750** | **3,150** | **3.15–3.58×** / **1.22–1.41×** |
| **Water 100k** (100,002) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 861 / 760 | 2,567 / 2,043 | **3,242 / 3,012 / 3,197** | **3,812** | **3.76–4.21×** / **1.26–1.56×** |

---

## 2. General-Purpose Liquids, 5M Electrolytes & #1 Force Accuracy

Head-to-head comparison against **GROMACS 2026.2 GPU** and **OpenMM 8.4 + cuPotential 0.3.5** across pure LJ Argon (`10k`, `100k`), `30k` rigid SPC/E water, and `31.8k` concentrated `5M NaCl`, paired with exact `128³ Float64` Ewald force-accuracy verification. Raw data: [`data/general_fluids_rtx3090.csv`](data/general_fluids_rtx3090.csv) and [`data/force_accuracy_parity.csv`](data/force_accuracy_parity.csv).

![General Fluids and Exact Ewald Force Accuracy](figures/fig2_fluids_and_accuracy.png)

- **12 / 12 clean sweep over GROMACS 2026.2 GPU:** `1.84×–1.91×` faster on `30k` SPC/E water and `31.8k` `5M NaCl` (`0.90 nm` PME), `1.70×–1.81×` at `1.00 nm`, and `1.21×–2.17×` across `10k`/`100k` Argon.
- **#1 single-frame force accuracy on 6 / 6 systems** against a converged `128³ Float64` Ewald ground truth — lower relative RMS force error than **both** `OpenMM + cuPotential` and `GROMACS 2026.2 GPU` on every system.
- **Zero GPU-SKU hardcoding:** Launch planners dynamically query CUDA device attributes (`MULTIPROCESSOR_COUNT`, opt-in shared memory, register file). Verified out-of-the-box on an **NVIDIA RTX A5000** (`64` SMs, `768 GB/s`) at `77%–84%` of **RTX 3090** (`82` SMs, `936 GB/s`) using paired same-build runs, tracking the exact `78%–82%` hardware ratio ([`data/cross_gpu_scaling.csv`](data/cross_gpu_scaling.csv)).

---

## 3. Long-Range $1/r^6$ Dispersion Accuracy & Interfacial Thermodynamics (Carlson *et al.* JPCL 2024, SI Section S6)

Full reproduction of **Carlson, Schullian, Becker, and Netz** (*J. Phys. Chem. Lett.* **2024**, *15*, 6325–6333, SI Section S6 / Fig. S5) evaluating long-range $1/r^6$ dispersion accuracy (two-Argon vacuum scan), 4,096-water bulk and vacuum-droplet NVT scaling, and 2,700-water liquid–vapor surface tension $\gamma_{lv}$.

> For all 12 run scripts, full raw CSVs (`54k+` rows), verified `cuPotential 0.3.5` crash logs, and the complete **3-page scientific report PDF**, see the dedicated reproducibility repository: **[amirabbasi-physics/ljpme-section-s6-benchmarks](https://github.com/amirabbasi-physics/ljpme-section-s6-benchmarks)** ([direct PDF](https://github.com/amirabbasi-physics/ljpme-section-s6-benchmarks/blob/main/report/report.pdf)).

![Long-Range Dispersion Speed-Accuracy Pareto Frontier](figures/fig3_ljpme_pareto_frontier.png)

![Pure SPC/E Water Liquid-Vapor Surface Tension](figures/fig4_surface_tension_validation.png)

- **Resolving the Section S6 accuracy–speed dilemma:** `ParticleDynamics` `DispersionESP` reduces two-Argon long-range force error by **170×** at default `tol = 1e-4` (`3.20e-5 kJ/(mol·nm)`) and **2,446×** with **0 spurious repulsive sign flips** at `tol = 1e-5` (`2.22e-6`) compared to both GROMACS `fs = 0.12 nm` and OpenMM + `cuPotential` Prolate (`5.44e-3`), while sustaining `999–1,693 ns/day` across homogeneous bulk and `10³ nm` vacuum droplet geometries (**30.3×** bulk / **363×** droplet faster than GROMACS `fs = 0.06 nm` at **17.8×** lower error).
- **Thermodynamic recovery at 11.7×–16.4× slab speed:** Directly reproduces Carlson *et al.*'s infinite-cutoff SPC/E water surface tension $\gamma_\infty = 61.88\text{ mN/m}$ (`61.21 ± 0.65` to `62.92 ± 0.43 mN/m`) at `1,119–1,573 ns/day` versus `95.7 ns/day` for GROMACS Fig. S5c LJPME, while `OpenMM + cuPotential 0.3.5` crashes (`CUDA __trap()`) on all droplet and slab boxes.

---

## Reproducing These Benchmarks (Critical CUDA.jl & Environment Guide)

> [!IMPORTANT]
> **Avoid the stale `CUDA.jl` / `LLVM.jl` performance trap!**
> During our `v1.0.5` validation we observed that running with an older pinned `Manifest.toml` resolving **`CUDA.jl 6.4.2` / `LLVM.jl 10.1.0`** causes a **22%–35% throughput regression** on high-order spectral kernels (`DispersionESP` `P=6, 7`) compared to a clean **`CUDA.jl 6.5.1` / `LLVM.jl 10.8.1`** environment on the exact same GPU and Julia binary.
> **Never copy a `Manifest.toml` across operating systems (e.g., macOS → Linux) or reuse an old Julia environment without re-resolving `CUDA.jl`!**

### Verified Reference Software Stack (Used for All `v1.0.5` Results)
- **GPU & Driver:** NVIDIA GeForce RTX 3090 (24 GiB, `sm_86`), NVIDIA Driver `580.173.02` (CUDA `13.5` forward-compatible)
- **Julia:** `1.12.7` (`x86_64-linux-gnu`)
- **ParticleDynamics:** `v1.0.5` (commit `b60c468`)
- **CUDA.jl stack:** `CUDA.jl v6.5.1`, `CUDACore v6.5.1`, `GPUCompiler v2.25.0`, `LLVM.jl v10.8.1`, `NVPTX_LLVM_Backend_jll v23.1.2+3`, `CUDA_Runtime_jll v0.25.0+3` (`CUDA runtime 13.4.0`, `cuFFT 12.4.0`)
- **Competitor builds:** `GROMACS 2026.2` (CUDA GPU + 10 OpenMP threads), `OpenMM 8.4.0` (`CUDA` mixed precision), `NVIDIA cuPotential` (`nv-openmm-plugin 0.3.5`)

### Step-by-Step Clean Setup on Any Linux NVIDIA GPU
```bash
# 1. Clone ParticleDynamics at exact tag v1.0.5
git clone --branch v1.0.5 --depth 1 https://github.com/amirabbasi-physics/ParticleDynamics.jl.git
cd ParticleDynamics.jl

# 2. Ensure a fresh Linux CUDA resolution (never reuse a macOS or outdated Manifest.toml)
rm -f Manifest.toml
julia --project=. -e 'using Pkg; Pkg.resolve(); Pkg.instantiate()'

# 3. Verify CUDA.jl >= 6.5.1 and GPU visibility BEFORE running any benchmark
julia --project=. /path/to/ParticleDynamics-Benchmarks/scripts/check_env.jl
```

### Benchmarking Best Practices
1. **Confirm idle single-tenant GPU:** Run `nvidia-smi` and verify `0%` GPU utilization and no competing processes before timing.
2. **Warm up JIT & CUDA graphs before timing:** Always execute at least `300–500` warmup steps via `step_many!` (plus `CUDA.synchronize()`) before starting wall-clock timers so Julia JIT compilation, PTX caching, `MeshTune`, and K-step CUDA graph capture are excluded from production throughput.
3. **Match accuracy & thermostat protocols fairly:** Compare `CSVR` ($\tau_T=0.2\text{–}0.5\text{ ps}$) against GROMACS `V-rescale`, `BAOAB` / `BAOABFast` ($\gamma = 1\text{ ps}^{-1}$) against OpenMM `LangevinMiddle`, and lock GROMACS grids (`-notunepme`) when running iso-grid comparisons.
4. **Regenerate all showcase figures from the archived CSVs:**
```bash
python3 scripts/make_showcase_figures.py
```

---

## Repository Structure

```text
ParticleDynamics-Benchmarks/
├── README.md
├── LICENSE
├── data/
│   ├── biomolecular_rtx3090.csv          # Unified v1.0.5 vs. OpenMM 8.4 & cuPotential 0.3.5 (5 systems)
│   ├── general_fluids_rtx3090.csv        # Unified v1.0.5 vs. GROMACS 2026.2 GPU & cuPotential 0.3.5
│   ├── force_accuracy_parity.csv         # 6-system exact 128³ Float64 Ewald force-accuracy table
│   ├── section_s6_ljpme_summary.csv      # Carlson et al. SI Section S6 Panels A, B, C summary
│   ├── cross_gpu_scaling.csv             # RTX A5000 vs. RTX 3090 scaling verification
│   ├── raw_v105_biomolecular_monty.csv   # Raw 40-case v1.0.5 (CUDA.jl 6.5.1) timing log
│   └── raw_v105_general_monty.csv        # Raw 28-case v1.0.5 (CUDA.jl 6.5.1) timing log
├── figures/
│   ├── fig1_biomolecular_benchmarks.png
│   ├── fig2_fluids_and_accuracy.png
│   ├── fig3_ljpme_pareto_frontier.png
│   └── fig4_surface_tension_validation.png
└── scripts/
    ├── check_env.jl                      # Pre-flight ParticleDynamics + CUDA.jl >= 6.5.1 verifier
    └── make_showcase_figures.py          # Regenerates fig1 & fig2 from data/*.csv
```

## Related Repositories
- **Engine source code & documentation:** [amirabbasi-physics/ParticleDynamics.jl](https://github.com/amirabbasi-physics/ParticleDynamics.jl) (`v1.0.5`, MIT License)
- **Carlson *et al.* Section S6 LJPME deep-dive (all 12 engine scripts, raw CSVs, and 3-page PDF report):** [amirabbasi-physics/ljpme-section-s6-benchmarks](https://github.com/amirabbasi-physics/ljpme-section-s6-benchmarks)
