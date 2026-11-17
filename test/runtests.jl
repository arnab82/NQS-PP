# PauliNQS test suite: `julia --project -e 'using Pkg; Pkg.test()'` (or test/run_tests.sh).
# Every check compares two independent computations (or exact results) on 4×4 clusters. Each test file is a script that
# prints PASS/FAIL lines; it runs in its own process with the package environment, and a step fails on a nonzero exit,
# on any FAIL line, or when no PASS line is printed.
# PAULINQS_FULL_TESTS=1 adds the slower checks (Jastrow, spin parity, persistent chains, projected dynamics, VB-QMC unit
# tests, lattice Trotter / exact PP).
using Test

const ROOT = dirname(@__DIR__)
const NT = get(ENV, "NTHREADS", "4")
jl(f) = `$(Base.julia_cmd()) --project=$ROOT -t $NT $(joinpath(ROOT, f))`
sh(f) = `bash $(joinpath(ROOT, f))`

const QUICK = [
    ("fast projected kernels",      jl("test/test_fast_kernels.jl")),
    ("SR = minSR",                  jl("test/test_sr_minsr.jl")),
    ("save/load = live propagation", sh("test/test_save_load.sh")),
    ("fast = generic contraction",  sh("test/test_fast_contraction.sh")),
    ("lattices",                    jl("test/test_lattices.jl")),
    ("pair-product kernels",        jl("test/test_pairproduct_kernels.jl")),
    ("pair-product contraction",    jl("test/test_pp_contraction_4x4.jl")),
    ("PP-QMC fast kernel",          jl("test/qmc/test_fast_kernel_4x4.jl")),
]
const FULL = [
    ("Jastrow projected",           jl("test/test_jastrow_projected.jl")),
    ("spin parity",                 jl("test/test_spin_parity.jl")),
    ("persistent chains",           jl("test/test_persistent_chains.jl")),
    ("projected dynamics",          jl("test/test_projected_dynamics.jl")),
    ("VB-QMC 4x4",                  jl("test/qmc/test_vb_4x4.jl")),
    ("PP-QMC 4x4",                  jl("test/qmc/test_pp_qmc_4x4.jl")),
    ("lattice Trotter",             jl("test/test_lattice_trotter.jl")),
    ("lattice exact PP",            jl("test/test_lattice_pp_exact.jl")),
]

function check(name, cmd)
    out = IOBuffer(); ok = success(pipeline(ignorestatus(cmd); stdout = out, stderr = out))
    s = String(take!(out)); lines = filter(l -> !occursin("WARNING", l), split(s, '\n'))
    passed = any(l -> occursin(r"pass"i, l), lines); failed = any(l -> occursin("FAIL", l), lines)
    good = ok && passed && !failed
    good || println("---- $name: exit ok = $ok, PASS line = $passed, FAIL line = $failed\n", join(last(lines, 30), '\n'))
    good
end

@testset "PauliNQS" begin
    @testset "loads" begin
        @test success(`$(Base.julia_cmd()) --project=$ROOT -e "using PauliNQS; using PauliNQS.PSDProny"`)
    end
    for (name, cmd) in QUICK
        @testset "$name" begin @test check(name, cmd) end
    end
    if get(ENV, "PAULINQS_FULL_TESTS", "0") == "1"
        for (name, cmd) in FULL
            @testset "$name" begin @test check(name, cmd) end
        end
    end
end
