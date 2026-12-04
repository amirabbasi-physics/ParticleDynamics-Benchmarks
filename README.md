# ParticleDynamics v1.2.0 — GPU Speed & Accuracy Benchmarks

[![Engine Repo](https://img.shields.io/badge/Engine-ParticleDynamics%20v1.2.0-0072B2)](https://github.com/amirabbasi-physics/ParticleDynamics.jl)
[![LJPME Study](https://img.shields.io/badge/Deep--Dive-3--Page%20LJPME%20PDF-0B3C5D)](https://github.com/amirabbasi-physics/ljpme-benchmarks/blob/main/report/report.pdf)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Parameter-matched GPU benchmarks of **[ParticleDynamics v1.2.0](https://github.com/amirabbasi-physics/ParticleDynamics.jl)** (pure Julia + CUDA, MIT-licensed) against three established molecular dynamics stacks on a single **NVIDIA GeForce RTX 3090 (24 GiB)**:

1. **OpenMM 8.4 (Stock CUDA)** — mixed precision, deterministic forces
2. **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** — NVIDIA's C++/CUDA-accelerated OpenMM plugin (`nv-openmm-plugin`)
3. **GROMACS 2026.2 GPU** — mixed precision (`-nb gpu -pme gpu -update gpu` for truncated LJ; CPU-PME fallback for LJPME)

All **ParticleDynamics** runs enforce **deterministic 64-bit fixed-point force accumulation (`:fixed64`)**, **`:df64` rigid constraints (`SETTLE` & `ConstraintClusters`)**, and default **charge- and dipole-conserving $B_2 * g$ spectral windows (`P = 5` at `tol = 5e-4`, `P = 6` at `tol = 1e-4`)** with zero GPU-SKU hardcoding. All throughput metrics are reported in **`steps/s`** (higher is faster).

---

## Summary Table

| Established Package | Benchmark Suite (NVIDIA RTX 3090) | ParticleDynamics v1.2.0 Speedup | Accuracy & Stability Condition |
| :--- | :--- | :---: | :--- |
| **OpenMM 8.4 (Stock CUDA)** | 5 biomolecular & `100k`-water systems (`PME 0.90 nm`, `4 fs` HMR) | **2.28× – 2.80×** (`NVT`/`NPT-MC`)<br>**2.74× – 3.05×** (`NPT-CR`)<br>**2.39× – 2.74×** (`M=2` RESPA) | **15 / 15 faster**; identical `4 fs` HMR + rigid water/H-bond constraints, deterministic forces |
| **OpenMM 8.4 (Stock CUDA)** | Full lattice dispersion `LJPME 0.70 nm` (5 biomolecular & `100k`-water systems) | **2.73× – 3.83×** (`NVT`/`NPT-MC`)<br>**3.18× – 4.09×** (`NPT-CR`)<br>**3.01× – 4.17×** (`M=2` RESPA) | **15 / 15 faster**; full periodic $1/r^6$ dispersion + electrostatics |
| **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** | Full lattice dispersion `LJPME 0.70 nm` (5 biomolecular & `100k`-water systems) | **1.11× – 1.23×** (`NVT M=1`, 5/5)<br>**1.23× – 1.47×** (`NPT-MC`, 5/5)<br>**1.29× – 1.52×** (`NPT-CR`, 5/5) | **15 / 15 clean sweep** across `DHFR`, `TYK2`, `BACE`, `ApoA1`, `Water 100k` (`1.22×–1.40×` NVT with `M=2` RESPA) |
| **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** | Truncated-LJ `PME 0.90 nm` (NVIDIA's Fig. 2 suite, `4 fs` HMR) | **1.02× – 1.07×** (`NPT-CR`, 5/5)<br>**0.95× – 1.01×** (`NPT-MC`)<br>**0.90× – 0.98×** (`NVT M=1`) | **5 / 5 NPT-CR wins** using default dipole-conserving $B_2 * g$ (`P=5`) + `:df64` constraints (`1.63×–2.30×` tighter force accuracy than `cuPotential`); `0.95×–1.04×` NVT with `M=2` RESPA |
| **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** | General fluids (`Argon 10k/100k`, `30k` SPC/E, `31.8k` `5M NaCl`) | **1.33× – 1.55×** (`Argon`, 4/4)<br>**1.08× – 1.25×** (`1.00 nm`, 6/6)<br>**1.01× – 1.07×** (`0.90 nm` `NPT-CR`) | **#1 single-frame force accuracy (`6 / 6`)** vs. exact `128³ Float64` Ewald reference (`1.63×–2.39×` tighter error) |
| **OpenMM 8.4 + NVIDIA cuPotential 0.3.5** | Long-range $1/r^6$ dispersion accuracy & inhomogeneous boxes (Carlson *et al.* SI S6) | **1.02×** bulk `1.0 nm` (**2.11×** `1.5 nm`) at default `tol=1e-4` | **198×** tighter error at iso-tol (`5e-4`); **973×** tighter at default `tol=1e-4`; `cuPotential 0.3.5` fails at bulk $r_c\ge 1.75\text{ nm}$ & crashes (`CUDA __trap()`) on all droplets & slabs |
| **GROMACS 2026.2 GPU** | General fluids & electrolytes (`Argon 10k/100k`, `30k` SPC/E, `31.8k` `5M NaCl`) | **1.70× – 1.79×** (`30k` water & `5M NaCl` `0.9 nm`)<br>**1.58× – 1.64×** (`1.0 nm`)<br>**1.22× – 2.16×** (`Argon`) | **12 / 12 clean sweep** at `1.72×–3.07×` tighter force accuracy (`#1` vs. exact `128³ Float64` Ewald) |
| **GROMACS 2026.2 GPU** | Long-range $1/r^6$ LJPME (bulk, vacuum droplet, planar slab — Carlson *et al.* SI S6) | **3.56× – 21.1×** bulk & **21.6× – 75.9×** droplet (iso-grid)<br>**29.5× / 351×** (`DispersionESP`)<br>**12.6× – 13.5×** slab $\gamma_{lv}$ | Exact error parity on iso-grid `DispersionPME`; **973× – 3,775×** tighter error (`0` repulsive flips at `tol=1e-5`) on `DispersionESP`; recovers $\gamma_\infty = 61.88\text{ mN/m}$ directly |

> **Transparency — Where Other Packages Lead:**
> - On a small `4,096`-water bulk box with **truncated force-switch LJ** ($r_c = 1.0\text{ nm}$, no long-range dispersion), GROMACS 2026.2 GPU is **25.3% faster** than iso-grid ParticleDynamics (`10,622` vs. `8,476 steps/s`), while ParticleDynamics reaches `92.5%` (iso-grid) to `1.20×` (`tol=5e-4`, `10,410` vs. `8,648 steps/s`) on the `10³ nm` water droplet.
> - On **truncated-LJ `PME 0.90 nm`** under `NVT M=1` and `NPT-MC`, `OpenMM + cuPotential 0.3.5` (using a `P = 4` non-dipole-conserving prolate window) leads ParticleDynamics v1.2.0 (using its default charge- and dipole-conserving `B_2 * g` `P = 5` window + `:df64` constraints) by `2%–10%` on biomolecular NVT (`0.90×–0.98×`) and `1%–9%` on `0.90 nm` bulk water/NaCl (`0.91×–0.99×`) at `1.63×` looser force accuracy. ParticleDynamics wins `5 / 5` biomolecular `NPT-CR`, `15 / 15` `LJPME 0.70 nm`, `6 / 6` `1.00 nm` water/NaCl, `4 / 4` Argon, and `6 / 6` exact Ewald force accuracy.

---

## 1. Biomolecular & `100k`-Water Benchmarks (`OpenMM 8.4` & `NVIDIA cuPotential 0.3.5`)

Exact protocol from the public `NVIDIA/cuPotential` benchmark suite (`dt = 4 fs` with `1.5 amu` hydrogen mass repartitioning, rigid TIP3P SETTLE, `HBonds` constraint clusters, barostat frequency `25`, medians of 3 repeats on RTX 3090). Raw data: [`data/biomolecular_rtx3090.csv`](data/biomolecular_rtx3090.csv).

![Biomolecular and 100k-Water Benchmarks](figures/fig1_biomolecular_benchmarks.png)

### Key Throughput Table (`steps/s` on RTX 3090; higher is faster)

| System (Atoms) | Protocol | Ensemble | Stock OpenMM 8.4 | OpenMM + cuPotential 0.3.5 | **ParticleDynamics v1.2.0 (`M=1`)** | **PD `M=2` RESPA** | **PD (`M=1`) vs. OpenMM / cuPotential** |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **DHFR** (23,558) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 3,630 / 2,966 | 9,219 / 8,346 | **8,733 / 7,970 / 8,475** | **9,123** | **2.41–2.86×** / **0.95–1.02×** |
| **TYK2** (48,940) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 2,196 / 1,804 | 5,502 / 4,800 | **5,016 / 4,613 / 4,942** | **5,247** | **2.28–2.74×** / **0.91–1.03×** |
| **BACE** (69,983) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 1,620 / 1,326 | 4,143 / 3,677 | **3,744 / 3,479 / 3,734** | **3,937** | **2.31–2.82×** / **0.90–1.02×** |
| **ApoA1** (92,224) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 1,119 / 938 | 2,878 / 2,607 | **2,818 / 2,632 / 2,762** | **2,990** | **2.52–2.94×** / **0.98–1.06×** |
| **Water 100k** (100,002) | `PME 0.90 nm` | NVT / NPT-MC / NPT-CR | 1,189 / 997 | 3,219 / 2,837 | **3,065 / 2,779 / 3,042** | **3,263** | **2.58–3.05×** / **0.95–1.07×** |
| **DHFR** (23,558) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 3,012 / 2,465 | 7,519 / 6,034 | **8,848 / 7,999 / 8,395** | **9,557** | **2.94–3.41×** / **1.18–1.39×** |
| **TYK2** (48,940) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 1,839 / 1,532 | 4,253 / 3,193 | **5,028 / 4,696 / 4,869** | **5,528** | **2.73–3.18×** / **1.18–1.52×** |
| **BACE** (69,983) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 1,232 / 1,026 | 3,385 / 2,850 | **3,744 / 3,503 / 3,682** | **4,121** | **3.04–3.59×** / **1.11–1.29×** |
| **ApoA1** (92,224) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 896 / 768 | 2,313 / 1,953 | **2,718 / 2,547 / 2,645** | **3,017** | **3.03–3.44×** / **1.18–1.35×** |
| **Water 100k** (100,002) | `LJPME 0.70 nm` | NVT / NPT-MC / NPT-CR | 861 / 760 | 2,567 / 2,043 | **3,158 / 2,907 / 3,111** | **3,596** | **3.67–4.09×** / **1.23–1.52×** |

---

## 2. General-Purpose Liquids, 5M Electrolytes & #1 Force Accuracy

Head-to-head comparison against **GROMACS 2026.2 GPU** and **OpenMM 8.4 + cuPotential 0.3.5** across pure LJ Argon (`10k`, `100k`), `30k` rigid SPC/E water, and `31.8k` concentrated `5M NaCl`, paired with exact `128³ Float64` Ewald force-accuracy verification. Raw data: [`data/general_fluids_rtx3090.csv`](data/general_fluids_rtx3090.csv) and [`data/force_accuracy_parity.csv`](data/force_accuracy_parity.csv).

![General Fluids and Exact Ewald Force Accuracy](figures/fig2_fluids_and_accuracy.png)

- **12 / 12 clean sweep over GROMACS 2026.2 GPU:** `1.70×–1.79×` faster on `30k` SPC/E water and `31.8k` `5M NaCl` (`0.90 nm` PME), `1.58×–1.64×` at `1.00 nm`, and `1.22×–2.16×` across `10k`/`100k` Argon.
- **#1 single-frame force accuracy on 6 / 6 systems** against a converged `128³ Float64` Ewald ground truth: `1.63×–2.39×` lower relative RMS force error than `OpenMM + cuPotential` and `1.72×–3.07×` lower than `GROMACS 2026.2 GPU` on every system.
- **Zero GPU-SKU hardcoding:** Launch planners dynamically query CUDA device attributes (`MULTIPROCESSOR_COUNT`, opt-in shared memory, register file). Verified on an **NVIDIA RTX A5000** (`64` SMs, `768 GB/s`) at `77%–84%` of **RTX 3090** (`82` SMs, `936 GB/s`) using paired same-build runs, matching the `78%–82%` hardware ratio ([`data/cross_gpu_scaling.csv`](data/cross_gpu_scaling.csv)).

---

## 3. Long-Range $1/r^6$ Dispersion Accuracy & Interfacial Thermodynamics (Carlson *et al.* JPCL 2024, SI Section S6)

Full reproduction of **Carlson, Schullian, Becker, and Netz** (*J. Phys. Chem. Lett.* **2024**, *15*, 6325–6333, SI Section S6 / Fig. S5) evaluating long-range $1/r^6$ dispersion accuracy (two-Argon vacuum scan), 4,096-water bulk and vacuum-droplet NVT step rates (`steps/s`), and 2,700-water liquid–vapor surface tension $\gamma_{lv}$.

> For all engine run scripts, raw CSVs (`54k+` rows), verified `cuPotential 0.3.5` crash logs, the **3-page scientific report PDF**, and the **2-page `DispersionESP` Settings Guide PDF**, see the dedicated reproducibility repository: **[amirabbasi-physics/ljpme-benchmarks](https://github.com/amirabbasi-physics/ljpme-benchmarks)** ([direct 3-page PDF](https://github.com/amirabbasi-physics/ljpme-benchmarks/blob/main/report/report.pdf)).

![Long-Range Dispersion Speed-Accuracy Pareto Frontier](figures/fig3_ljpme_pareto_frontier.png)

![Pure SPC/E Water Liquid-Vapor Surface Tension](figures/fig4_surface_tension_validation.png)

- **Resolving the Section S6 accuracy–speed trade-off:** ParticleDynamics `DispersionESP` cuts two-Argon long-range force error by **973×** at default `tol = 1e-4` (`5.60e-6 kJ/(mol·nm)`, `2` flips) and **3,775×** with **0 repulsive sign flips** at `tol = 1e-5` (`1.44e-6`) compared to both GROMACS `fs = 0.12 nm` and OpenMM + `cuPotential` Prolate (`5.44e-3`), while sustaining `4,947–8,384 steps/s` across homogeneous bulk and `10³ nm` vacuum droplet geometries (**29.5×** bulk / **351×** droplet faster than GROMACS `fs = 0.06 nm` at **101×** lower error).
- **Thermodynamic recovery at 12.6×–13.5× slab speed:** Directly reproduces Carlson *et al.*'s infinite-cutoff SPC/E water surface tension $\gamma_\infty = 61.88\text{ mN/m}$ (`60.91 ± 0.45` to `62.12 ± 0.81 mN/m`; exact Fig. S5c `DispersionPME` `61.88 ± 0.37 mN/m`) at `6,997–7,459 steps/s` versus `554 steps/s` for GROMACS Fig. S5c LJPME, while `OpenMM + cuPotential 0.3.5` crashes (`CUDA __trap()`) on all droplet and slab boxes.

---

## Reproducing These Benchmarks (CUDA.jl & Environment Guide)

> [!IMPORTANT]
> **Avoid stale `CUDA.jl` / `LLVM.jl` environments!**
> Running with an older pinned `Manifest.toml` resolving **`CUDA.jl 6.4.2` / `LLVM.jl 10.1.0`** causes a **22%–35% throughput regression** on high-order spectral kernels (`DispersionESP` `P=6, 7`) compared to a clean **`CUDA.jl 6.5.1` / `LLVM.jl 10.8.2`** environment on the same GPU and Julia binary.
> **Never copy a `Manifest.toml` across operating systems (e.g., macOS → Linux) or reuse an old Julia environment without re-resolving `CUDA.jl`.**

### Verified Reference Software Stack (Used for All `v1.2.0` Results)
- **GPU & Driver:** NVIDIA GeForce RTX 3090 (24 GiB, `sm_86`), NVIDIA Driver `580.173.02` (CUDA `13.0` / `13.5` forward-compatible)
- **Julia:** `1.13.4` (`x86_64-linux-gnu`)
- **ParticleDynamics:** `v1.2.0` (commit `f7027c7`)
- **CUDA.jl stack:** `CUDA.jl v6.5.1`, `LLVM.jl v10.8.2`
- **Competitor builds:** `GROMACS 2026.2` (CUDA GPU + 10 OpenMP threads), `OpenMM 8.4.0` (`CUDA` mixed precision), `NVIDIA cuPotential` (`nv-openmm-plugin 0.3.5`)

### Step-by-Step Clean Setup on Any Linux NVIDIA GPU
```bash
# 1. Clone ParticleDynamics at exact tag v1.2.0
git clone --branch v1.2.0 --depth 1 https://github.com/amirabbasi-physics/ParticleDynamics.jl.git
cd ParticleDynamics.jl

# 2. Ensure a fresh Linux CUDA resolution (never reuse a macOS or outdated Manifest.toml)
rm -f Manifest.toml
julia --project=. -e 'using Pkg; Pkg.resolve(); Pkg.instantiate()'

# 3. Verify ParticleDynamics >= 1.2.0, CUDA.jl >= 6.5.1, and GPU visibility BEFORE timing
julia --project=. /path/to/ParticleDynamics-Benchmarks/scripts/check_env.jl
```

### Benchmarking Best Practices
1. **Confirm an idle single-tenant GPU:** Run `nvidia-smi` and verify `0%` GPU utilization and no competing processes before timing.
2. **Warm up JIT & CUDA graphs before timing:** Execute at least `300–500` warmup steps via `step_many!` (plus `CUDA.synchronize()`) before starting wall-clock timers so Julia JIT compilation, PTX caching, `MeshTune`, and K-step CUDA graph capture are excluded from steady-state step rates.
3. **Match accuracy & thermostat protocols:** Compare `CSVR` ($\tau_T=0.2\text{–}0.5\text{ ps}$) against GROMACS `V-rescale`, `BAOAB` / `BAOABFast` ($\gamma = 1\text{ ps}^{-1}$) against OpenMM `LangevinMiddle`, and lock GROMACS grids (`-notunepme`) when running iso-grid comparisons.
4. **Regenerate showcase figures from the archived CSVs:**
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
│   ├── biomolecular_rtx3090.csv          # Unified v1.2.0 vs. OpenMM 8.4 & cuPotential 0.3.5 (5 systems)
│   ├── general_fluids_rtx3090.csv        # Unified v1.2.0 vs. GROMACS 2026.2 GPU & cuPotential 0.3.5
│   ├── force_accuracy_parity.csv         # 6-system exact 128³ Float64 Ewald force-accuracy table
│   ├── section_s6_ljpme_summary.csv      # Carlson et al. SI Section S6 Panels A, B, C summary (steps/s)
│   ├── cross_gpu_scaling.csv             # RTX A5000 vs. RTX 3090 scaling verification
│   ├── raw_v120_biomolecular_rtx3090.csv # Raw 40-case v1.2.0 (CUDA.jl 6.5.1) timing log (steps/s)
│   └── raw_v120_general_rtx3090.csv      # Raw 28-case v1.2.0 (CUDA.jl 6.5.1) timing log (steps/s)
├── figures/
│   ├── fig1_biomolecular_benchmarks.png
│   ├── fig2_fluids_and_accuracy.png
│   ├── fig3_ljpme_pareto_frontier.png
│   └── fig4_surface_tension_validation.png
└── scripts/
    ├── check_env.jl                      # Pre-flight ParticleDynamics >= 1.2.0 + CUDA.jl >= 6.5.1 verifier
    └── make_showcase_figures.py          # Regenerates fig1 & fig2 from data/*.csv
```

## Related Repositories
- **Engine source code & documentation:** [amirabbasi-physics/ParticleDynamics.jl](https://github.com/amirabbasi-physics/ParticleDynamics.jl) (`v1.2.0`, MIT License)
- **Carlson *et al.* Section S6 LJPME deep-dive (engine scripts, raw CSVs, 3-page report PDF & 2-page settings guide PDF):** [amirabbasi-physics/ljpme-benchmarks](https://github.com/amirabbasi-physics/ljpme-benchmarks)
