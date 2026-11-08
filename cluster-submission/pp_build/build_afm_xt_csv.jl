using Dates
using JLD2
using Printf

include(joinpath(@__DIR__, "run_afm_coeff_clip_corr.jl"))

function under_base(base_dir::AbstractString, path::AbstractString)
    return isabspath(path) ? path : joinpath(base_dir, path)
end

function cutoff_label_for_file(x::Real)
    label = @sprintf("%.0e", x)
    return replace(label, "e-0" => "e-", "e+0" => "e", "e+" => "e", "+" => "")
end

# File-name tag combining the coefficient cutoff and the selected evolution
# truncation recipe.
function trunc_label(cutoff::Real, mode::AbstractString, max_weight::Int, alpha::Real)
    base = cutoff_label_for_file(cutoff)
    normalized = normalize_truncation_mode(mode)
    if normalized == "coeff"
        return base
    elseif normalized == "coeff_weight"
        max_weight > 0 || error("PAULI_TRUNCATION_MODE=coeff_weight requires WEIGHT_TRUNCATION > 0.")
        return "$(base)_w$(max_weight)"
    elseif normalized == "weight_damped"
        return "$(base)_wd$(label_number(alpha))"
    end
    error("Unsupported PAULI_TRUNCATION_MODE `$mode`.")
end

function format_coeff_csv(c)
    z = ComplexF64(c)
    if abs(imag(z)) <= 1e-14
        return @sprintf("%.16e", real(z))
    end
    return @sprintf("%.16e%+.16ei", real(z), imag(z))
end

function write_paulisum_csv_row(io, t::Real, W)
    terms = sort(collect(W), by=p -> string(p.first))
    print(io, @sprintf("%.6f", t))
    for (pb, _) in terms
        print(io, ",", string(pb))
    end
    for (_, coeff) in terms
        print(io, ",", format_coeff_csv(coeff))
    end
    print(io, "\n")
    flush(io)
end

function write_count_csv_row(io, step::Int, t::Real, n_terms::Int)
    @printf(io, "%d,%.6f,%d\n", step, t, n_terms)
    flush(io)
end

function truncate_xt_csv_through_step!(path::AbstractString, max_step::Int, dt::Real)
    isfile(path) || return
    tmp = path * ".tmp"
    open(tmp, "w") do out
        open(path, "r") do input
            for line in eachline(input)
                stripped = strip(line)
                isempty(stripped) && continue
                parts = split(stripped, ','; limit=2)
                t = try
                    parse(Float64, parts[1])
                catch
                    continue
                end
                step = round(Int, t / dt)
                if step <= max_step && abs(step * dt - t) <= 100eps(Float64(max(1.0, abs(t))))
                    println(out, line)
                end
            end
        end
    end
    mv(tmp, path; force=true)
end

function truncate_count_csv_through_step!(path::AbstractString, max_step::Int)
    isfile(path) || return
    tmp = path * ".tmp"
    open(tmp, "w") do out
        open(path, "r") do input
            for line in eachline(input)
                stripped = strip(line)
                isempty(stripped) && continue
                if startswith(lowercase(stripped), "step,")
                    println(out, line)
                    continue
                end
                parts = split(stripped, ',')
                step = try
                    parse(Int, parts[1])
                catch
                    continue
                end
                step <= max_step && println(out, line)
            end
        end
    end
    mv(tmp, path; force=true)
end

function save_xt_checkpoint!(
    checkpoint_file::AbstractString,
    W,
    current_step::Int,
    current_time::Float64;
    nsites::Int,
    source_site::Int,
    dt::Float64,
    t_max::Float64,
    truncation_cutoff::Float64,
    truncation_mode::AbstractString,
    max_weight::Int,
    weight_damp_alpha::Float64,
    initial_pauli::Char,
    periodic::Bool,
    order::Int,
    site_order::AbstractString,
    out_csv::AbstractString,
)
    tmp = checkpoint_file * ".tmp"
    @save tmp W current_step current_time nsites source_site dt t_max truncation_cutoff truncation_mode max_weight weight_damp_alpha initial_pauli periodic order site_order out_csv
    mv(tmp, checkpoint_file; force=true)
end

function ordered_hamiltonian_terms(H::PauliSum)
    return sort(collect(H), by=p -> string(p.first))
end

function maybe_truncate_paulisum!(W::PauliSum, cutoff::Real)
    cutoff <= 0 && return W
    if hasproperty(PauliOperators, :coeff_clip!)
        PauliOperators.coeff_clip!(W, Float64(cutoff))
    elseif hasproperty(PauliOperators, :truncate!) && hasproperty(PauliOperators, :CoeffTruncation)
        PauliOperators.truncate!(W, getproperty(PauliOperators, :CoeffTruncation)(Float64(cutoff)))
    end
    return W
end

# Weight truncation via PauliOperators (v3-dev): weight_clip!/WeightTruncation.
# Removes Pauli terms with Pauli weight strictly greater than max_weight.
function maybe_weight_truncate!(W::PauliSum, max_weight::Int)
    max_weight <= 0 && return W
    if hasproperty(PauliOperators, :weight_clip!)
        PauliOperators.weight_clip!(W, max_weight)
    elseif hasproperty(PauliOperators, :truncate!) && hasproperty(PauliOperators, :WeightTruncation)
        PauliOperators.truncate!(W, getproperty(PauliOperators, :WeightTruncation)(max_weight))
    else
        error("PauliOperators provides neither weight_clip! nor truncate!+WeightTruncation; update to v3-dev.")
    end
    return W
end

function normalize_truncation_mode(mode::AbstractString)
    token = lowercase(strip(mode))
    token in ("", "auto") && return "auto"
    token in ("coeff", "coefficient", "coeff_truncation", "coefftruncation") && return "coeff"
    token in ("coeff_weight", "weight_coeff", "coeff+weight", "weight+coeff", "weight", "max_weight") && return "coeff_weight"
    token in ("weight_damped", "damped", "weight-damped", "weighted_damped", "wd") && return "weight_damped"
    error("Unsupported PAULI_TRUNCATION_MODE `$mode`; use coeff, coeff_weight, or weight_damped.")
end

function default_truncation_mode(max_weight::Int, alpha::Real)
    alpha > 0 && return "weight_damped"
    max_weight > 0 && return "coeff_weight"
    return "coeff"
end

function paulioperators_symbol(name::Symbol)
    isdefined(PauliOperators, name) || error("Loaded PauliOperators does not define $name. Use arnab82/PauliOperators.jl main.")
    return getproperty(PauliOperators, name)
end

function evolution_truncation_strategy(cutoff::Real, mode::AbstractString, max_weight::Int, alpha::Real)
    normalized = normalize_truncation_mode(mode)
    normalized == "auto" && (normalized = default_truncation_mode(max_weight, alpha))
    if normalized == "coeff"
        return paulioperators_symbol(:CoeffTruncation)(Float64(cutoff)), normalized
    elseif normalized == "coeff_weight"
        max_weight > 0 || error("PAULI_TRUNCATION_MODE=coeff_weight requires WEIGHT_TRUNCATION > 0.")
        return paulioperators_symbol(:CompositeTruncation)(
            paulioperators_symbol(:CoeffTruncation)(Float64(cutoff)),
            paulioperators_symbol(:WeightTruncation)(max_weight),
        ), normalized
    elseif normalized == "weight_damped"
        alpha >= 0 || error("WEIGHT_DAMP_ALPHA must be nonnegative.")
        return paulioperators_symbol(:WeightDampedTruncation)(Float64(alpha), Float64(cutoff)), normalized
    end
    error("Unsupported PAULI_TRUNCATION_MODE `$mode`.")
end

function apply_evolution_truncation!(W::PauliSum, strategy)
    paulioperators_symbol(:truncate!)(W, strategy)
    return W
end

function pauli_evolve_function()
    if hasproperty(PauliOperators, :evolve)
        return getproperty(PauliOperators, :evolve)
    end
    error("Could not find PauliOperators.evolve. Use arnab82/PauliOperators.jl main.")
end

function single_site_paulisum(nsites::Int, site::Int, pauli::Char)
    W = PauliSum(nsites, ComplexF64)
    if pauli == 'X'
        W[PauliBasis(Pauli(nsites, X=[site]))] = 1.0 + 0.0im
    elseif pauli == 'Y'
        W[PauliBasis(Pauli(nsites, Y=[site]))] = 1.0 + 0.0im
    elseif pauli == 'Z'
        W[PauliBasis(Pauli(nsites, Z=[site]))] = 1.0 + 0.0im
    else
        error("Unsupported INITIAL_PAULI=$pauli; use X, Y, or Z.")
    end
    return W
end

x_paulisum(nsites::Int, site::Int) = single_site_paulisum(nsites, site, 'X')

function evolve_one_step_second_order(W, terms, dt::Real, evolve_fn, truncation_strategy)
    for (basis, coeff) in terms
        W = evolve_fn(W, basis, real(coeff) * dt)
        maybe_truncate_paulisum!(W, 1e-12)
        apply_evolution_truncation!(W, truncation_strategy)
    end
    for (basis, coeff) in Iterators.reverse(terms)
        W = evolve_fn(W, basis, real(coeff) * dt)
        maybe_truncate_paulisum!(W, 1e-12)
        apply_evolution_truncation!(W, truncation_strategy)
    end
    return W
end

function default_data_dir()
    if haskey(ENV, "AFM_CLIP_DATA_DIR") && !isempty(strip(ENV["AFM_CLIP_DATA_DIR"]))
        return ENV["AFM_CLIP_DATA_DIR"]
    end
    if haskey(ENV, "PP_MPS_DIR") && !isempty(strip(ENV["PP_MPS_DIR"]))
        return ENV["PP_MPS_DIR"]
    end
    return joinpath(@__DIR__, "generated")
end

function main_xt_csv()
    nx = env_int("NX", 6)
    ny = env_int("NY", 6)
    nsites = length(ARGS) >= 1 ? parse(Int, ARGS[1]) : env_int("L", nx * ny)
    t_max = length(ARGS) >= 2 ? parse(Float64, ARGS[2]) : env_float("T_MAX", 4.0)
    dt = length(ARGS) >= 3 ? parse(Float64, ARGS[3]) : env_float("DT", 0.04)
    truncation_cutoff = length(ARGS) >= 4 ? parse(Float64, ARGS[4]) : env_float("PAULI_CUTOFF", 1e-4)
    source_site = length(ARGS) >= 5 ? parse(Int, ARGS[5]) : env_int("SOURCE_SITE", 1)
    max_weight = length(ARGS) >= 6 ? parse(Int, ARGS[6]) : env_int("WEIGHT_TRUNCATION", 0)
    initial_pauli = length(ARGS) >= 7 ? normalize_pauli_symbol(ARGS[7]) : normalize_pauli_symbol(get(ENV, "INITIAL_PAULI", get(ENV, "PAULI_OPERATOR", "X")))
    mode_arg = length(ARGS) >= 8 ? ARGS[8] : get(ENV, "PAULI_TRUNCATION_MODE", "auto")
    weight_damp_alpha = length(ARGS) >= 9 ? parse(Float64, ARGS[9]) : env_float("WEIGHT_DAMP_ALPHA", 0.0)
    nsites == nx * ny || error("L=$nsites does not match NX*NY=$(nx * ny).")

    periodic = env_bool("PERIODIC", true)
    site_order = get(ENV, "PAULI_SITE_ORDER", get(ENV, "MPS_SITE_ORDER", "snake"))
    order = env_int("TROTTER_ORDER", 2)
    order == 2 || error("build_afm_xt_csv.jl follows the second-order Trotter path; set TROTTER_ORDER=2.")
    checkpoint_every = max(1, env_int("CHECKPOINT_EVERY", 5))
    resume = env_bool("RESUME_XT", true)
    data_dir = default_data_dir()
    truncation_strategy, truncation_mode = evolution_truncation_strategy(truncation_cutoff, mode_arg, max_weight, weight_damp_alpha)
    label = get(ENV, "PAULI_CUTOFF_LABEL", trunc_label(truncation_cutoff, truncation_mode, max_weight, weight_damp_alpha))
    csv_prefix = get(ENV, "PAULI_CSV_PREFIX", pauli_evolution_prefix(initial_pauli))
    out_csv = under_base(data_dir, get(ENV, "OUT_CSV", "$(csv_prefix)_$(nx)x$(ny)_N$(nsites)_cut$(label).csv"))
    count_csv = under_base(data_dir, get(ENV, "COUNT_CSV", "$(csv_prefix)_$(nx)x$(ny)_N$(nsites)_PauliCount_cut$(label).csv"))
    checkpoint_file = under_base(data_dir, get(ENV, "CHECKPOINT_FILE", "$(csv_prefix)_$(nx)x$(ny)_N$(nsites)_cut$(label).checkpoint.jld2"))

    nsteps = round(Int, t_max / dt)
    abs(nsteps * dt - t_max) <= 100eps(Float64(max(1.0, abs(t_max)))) ||
        error("T_MAX=$t_max must be an integer multiple of DT=$dt")
    source_site in 1:nsites || error("SOURCE_SITE=$source_site is outside 1:$nsites")

    mkpath(dirname(out_csv))
    mkpath(dirname(count_csv))
    mkpath(dirname(checkpoint_file))

    @printf("STARTED %dx%d AFM Pauli evolution: %s\n", nx, ny, Dates.format(now(), "yyyy-mm-dd HH:MM:SS"))
    @printf("geometry=%dx%d L=%d source_site=%d initial_pauli=%s periodic=%s site_order=%s\n",
        nx, ny, nsites, source_site, string(initial_pauli), string(periodic), site_order)
    @printf("t_max=%.6f dt=%.6f steps=%d truncation_mode=%s pauli_cutoff=%.3e weight_truncation=%d weight_damp_alpha=%.6g trotter_order=%d\n",
        t_max, dt, nsteps, truncation_mode, truncation_cutoff, max_weight, weight_damp_alpha, order)
    println("OUT_CSV=", out_csv)
    println("COUNT_CSV=", count_csv)
    println("CHECKPOINT_FILE=", checkpoint_file)
    flush(stdout)

    H_pauli = pauli_xx_yy_zz_square(nx, ny; periodic=periodic, site_order=site_order)
    terms = ordered_hamiltonian_terms(H_pauli)
    evolve_fn = pauli_evolve_function()

    W = single_site_paulisum(nsites, source_site, initial_pauli)
    current_step = 0
    append_mode = false

    if resume && isfile(checkpoint_file)
        isfile(out_csv) || error("Checkpoint exists but OUT_CSV is missing: $out_csv. Remove $checkpoint_file or set RESUME_XT=0.")
        data = JLD2.load(checkpoint_file)
        W = data["W"]
        current_step = Int(data["current_step"])
        current_step <= nsteps || error("Checkpoint step $current_step exceeds requested nsteps=$nsteps")
        truncate_xt_csv_through_step!(out_csv, current_step, dt)
        truncate_count_csv_through_step!(count_csv, current_step)
        append_mode = true
        @printf("Resuming from step %d, t=%.6f, terms=%d\n", current_step, current_step * dt, length(W))
        flush(stdout)
    end

    t0 = time()
    open(out_csv, append_mode ? "a" : "w") do xt_io
        open(count_csv, append_mode ? "a" : "w") do count_io
            if !append_mode
                println(count_io, "step,time,n_terms")
                write_paulisum_csv_row(xt_io, 0.0, W)
                write_count_csv_row(count_io, 0, 0.0, length(W))
                save_xt_checkpoint!(
                    checkpoint_file,
                    W,
                    0,
                    0.0;
                    nsites=nsites,
                    source_site=source_site,
                    dt=dt,
                    t_max=t_max,
                    truncation_cutoff=truncation_cutoff,
                    truncation_mode=truncation_mode,
                    max_weight=max_weight,
                    weight_damp_alpha=weight_damp_alpha,
                    initial_pauli=initial_pauli,
                    periodic=periodic,
                    order=order,
                    site_order=site_order,
                    out_csv=out_csv,
                )
            end

            for target_step in (current_step + 1):nsteps
                while current_step < target_step
                    W = evolve_one_step_second_order(W, terms, dt, evolve_fn, truncation_strategy)
                    current_step += 1
                end

                t = current_step * dt
                write_paulisum_csv_row(xt_io, t, W)
                write_count_csv_row(count_io, current_step, t, length(W))

                if current_step == 1 || current_step % checkpoint_every == 0 || current_step == nsteps
                    elapsed_min = (time() - t0) / 60
                    @printf("  wrote step %4d / %4d | t=%.4f | terms=%d | elapsed %.2f min\n",
                        current_step, nsteps, t, length(W), elapsed_min)
                    flush(stdout)
                    save_xt_checkpoint!(
                        checkpoint_file,
                        W,
                        current_step,
                        Float64(t);
                        nsites=nsites,
                        source_site=source_site,
                        dt=dt,
                        t_max=t_max,
                        truncation_cutoff=truncation_cutoff,
                        truncation_mode=truncation_mode,
                        max_weight=max_weight,
                        weight_damp_alpha=weight_damp_alpha,
                        initial_pauli=initial_pauli,
                        periodic=periodic,
                        order=order,
                        site_order=site_order,
                        out_csv=out_csv,
                    )
                end
            end
        end
    end

    println("Saved $(initial_pauli)(t) CSV: ", out_csv)
    println("Saved term counts: ", count_csv)
    @printf("COMPLETED %dx%d AFM Pauli evolution: %s\n", nx, ny, Dates.format(now(), "yyyy-mm-dd HH:MM:SS"))
    flush(stdout)
end

if abspath(PROGRAM_FILE) == @__FILE__
    main_xt_csv()
end
