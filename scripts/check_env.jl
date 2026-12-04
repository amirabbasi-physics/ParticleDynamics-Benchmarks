#!/usr/bin/env julia
"""
Environment & CUDA.jl toolchain pre-flight check for ParticleDynamics benchmarks.

Verifies that ParticleDynamics >= v1.2.0, CUDA.jl >= v6.5.1, and LLVM.jl >= v10.8
are active before running GPU timings so stale Manifest.toml resolutions
(e.g. CUDA.jl 6.4.2 / LLVM.jl 10.1.0, which cause 22-35% regressions on high-order
spectral kernels) are caught immediately.

Usage:
    julia --project=/path/to/ParticleDynamics scripts/check_env.jl
"""
using Pkg
using CUDA
using ParticleDynamics

const MIN_PD   = v"1.2.0"
const MIN_CUDA = v"6.5.1"
const MIN_LLVM = v"10.8.0"

pd_ver   = pkgversion(ParticleDynamics)
cuda_ver = pkgversion(CUDA)

# Inspect indirect GPU toolchain dependencies cleanly via Pkg.dependencies()
deps = Pkg.dependencies()
llvm_ver = nothing
for (_, info) in deps
    if info.name == "LLVM" && info.version !== nothing
        llvm_ver = info.version
        break
    end
end

println("=== ParticleDynamics Benchmark Environment Check ===")
println("  Julia:            ", VERSION)
println("  ParticleDynamics: v", pd_ver)
println("  CUDA.jl:          v", cuda_ver)
println("  LLVM.jl:          ", llvm_ver === nothing ? "unknown" : "v$(llvm_ver)")
println("  GPU functional:   ", CUDA.functional())

ok = true
if pd_ver < MIN_PD
    @error "ParticleDynamics v$(pd_ver) < required v$(MIN_PD). Update to tag v1.2.0 or newer."
    ok = false
end
if cuda_ver < MIN_CUDA
    @error "CUDA.jl v$(cuda_ver) < recommended v$(MIN_CUDA). Stale CUDA.jl 6.4.x / LLVM 10.1 builds can regress high-order spectral kernels by 22–35%. Remove stale Manifest.toml and run Pkg.resolve(); Pkg.instantiate()."
    ok = false
end
if llvm_ver !== nothing && llvm_ver < MIN_LLVM
    @error "LLVM.jl v$(llvm_ver) < recommended v$(MIN_LLVM). Remove stale Manifest.toml and re-resolve on Linux to pull CUDA.jl >= 6.5.1 / LLVM.jl >= 10.8."
    ok = false
end
if !CUDA.functional()
    @error "CUDA is not functional on this host."
    ok = false
else
    println("  Device:           ", CUDA.name(CUDA.device()))
    println()
    CUDA.versioninfo()
end

if !ok
    error("Environment check failed — see errors above before running benchmarks.")
end
println("\n[PASS] Environment matches the verified ParticleDynamics v1.2.0 + CUDA.jl >= 6.5.1 benchmark stack.")
