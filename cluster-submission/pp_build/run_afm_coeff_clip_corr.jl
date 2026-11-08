using Dates
using ITensors
using ITensorMPS
using JLD2
using LinearAlgebra
using PauliOperators
using Printf
using Random

const PAULI_TO_SPIN = Dict('X' => "Sx", 'Y' => "Sy", 'Z' => "Sz")

function normalize_pauli_symbol(value::AbstractString; default::Char='X')
    token = uppercase(strip(value))
    isempty(token) && return default
    if token in ("X", "X1", "X1T", "X1(T)", "X(T)")
        return 'X'
    elseif token in ("Z", "Z1", "Z1T", "Z1(T)", "Z(T)")
        return 'Z'
    elseif token in ("Y", "Y1", "Y1T", "Y1(T)", "Y(T)")
        return 'Y'
    end
    error("Unsupported Pauli operator `$value`; use X, Y, or Z.")
end

function pauli_evolution_prefix(pauli::Char)
    haskey(PAULI_TO_SPIN, pauli) || error("Unsupported Pauli operator `$pauli`.")
    return "$(lowercase(string(pauli)))t_evolution"
end

function pauli_for_observable(observable::AbstractString)
    obs = lowercase(strip(observable))
    obs == "xtx" && return 'X'
    obs == "ztz" && return 'Z'
    error("OBSERVABLE `$observable` does not imply a Pauli operator.")
end

function env_bool(name::AbstractString, default::Bool)
    value = lowercase(strip(get(ENV, name, default ? "1" : "0")))
    return value in ("1", "true", "yes", "y", "on")
end

function env_int(name::AbstractString, default::Int)
    return parse(Int, get(ENV, name, string(default)))
end

function env_float(name::AbstractString, default::Float64)
    return parse(Float64, get(ENV, name, string(default)))
end

function parse_int_list(value::AbstractString)
    out = Int[]
    for token in split(replace(strip(value), "," => " "))
        isempty(token) && continue
        if occursin(":", token)
            parts = parse.(Int, split(token, ":"))
            length(parts) in (2, 3) || error("Bad integer range token `$token`; use a:b or a:step:b.")
            r = length(parts) == 2 ? (parts[1]:parts[2]) : (parts[1]:parts[2]:parts[3])
            append!(out, collect(r))
        else
            push!(out, parse(Int, token))
        end
    end
    return out
end

function parse_float_list(value::AbstractString)
    out = Float64[]
    for token in split(replace(strip(value), "," => " "))
        isempty(token) && continue
        push!(out, parse(Float64, token))
    end
    return out
end

function label_number(x::Real)
    return replace(@sprintf("%.8g", x), "." => "p", "-" => "m", "+" => "")
end

clip_label(x::Real) = x <= 0 ? "0" : label_number(x)

function chunk_indices(nitems::Int, chunk_id::Int, n_chunks::Int)
    1 <= chunk_id <= n_chunks || error("chunk_id=$chunk_id must be between 1 and n_chunks=$n_chunks")
    lo = fld((chunk_id - 1) * nitems, n_chunks) + 1
    hi = fld(chunk_id * nitems, n_chunks)
    return lo:hi
end

function select_chunk(items, chunk_id::Int, n_chunks::Int)
    isempty(items) && return eltype(items)[]
    return collect(items)[chunk_indices(length(items), chunk_id, n_chunks)]
end

function snake_index(i::Int, j::Int, nx::Int)
    return iseven(j) ? i + j * nx + 1 : (nx - 1 - i) + j * nx + 1
end

function row_major_index(i::Int, j::Int, nx::Int)
    return i + j * nx + 1
end

function site_index(i::Int, j::Int, nx::Int, site_order::AbstractString)
    order = lowercase(strip(site_order))
    order in ("row_major", "row-major", "rowmajor", "rows") && return row_major_index(i, j, nx)
    order in ("snake", "mps", "snake_mps", "itensor") && return snake_index(i, j, nx)
    error("site_order must be `row_major` or `snake`; got `$site_order`.")
end

function snake_coord(site::Int, nx::Int)
    row = (site - 1) ÷ nx
    pos = (site - 1) % nx
    x = iseven(row) ? pos : nx - 1 - pos
    return x, row
end

function site_coord(site::Int, nx::Int, site_order::AbstractString)
    order = lowercase(strip(site_order))
    order in ("snake", "mps", "snake_mps", "itensor") && return snake_coord(site, nx)
    if order in ("row_major", "row-major", "rowmajor", "rows")
        return (site - 1) % nx, (site - 1) ÷ nx
    end
    error("site_order must be `row_major` or `snake`; got `$site_order`.")
end

function neel_state(nx::Int, ny::Int; site_order::AbstractString="snake")
    states = Vector{String}(undef, nx * ny)
    for site in eachindex(states)
        x, y = site_coord(site, nx, site_order)
        states[site] = iseven(x + y) ? "Up" : "Dn"
    end
    return states
end

function pauli_xx_yy_zz_square(
    nx::Int,
    ny::Int;
    periodic::Bool=true,
    coeff::ComplexF64=1.0 + 0.0im,
    site_order::AbstractString="snake",
)
    nsites = nx * ny
    H = PauliSum(nsites, ComplexF64)
    for y in 0:(ny - 1), x in 0:(nx - 1)
        s = site_index(x, y, nx, site_order)
        if x < nx - 1 || periodic
            r = site_index(periodic ? mod(x + 1, nx) : x + 1, y, nx, site_order)
            H[PauliBasis(Pauli(nsites, X=[s, r]))] = coeff
            H[PauliBasis(Pauli(nsites, Y=[s, r]))] = coeff
            H[PauliBasis(Pauli(nsites, Z=[s, r]))] = coeff
        end
        if y < ny - 1 || periodic
            u = site_index(x, periodic ? mod(y + 1, ny) : y + 1, nx, site_order)
            H[PauliBasis(Pauli(nsites, X=[s, u]))] = coeff
            H[PauliBasis(Pauli(nsites, Y=[s, u]))] = coeff
            H[PauliBasis(Pauli(nsites, Z=[s, u]))] = coeff
        end
    end
    return H
end

function make_sweeps(maxdims; cutoff=1e-10, noise=1e-8)
    sweeps = Sweeps(length(maxdims))
    maxdim!(sweeps, maxdims...)
    cutoff!(sweeps, cutoff)
    if noise > 0
        noises = [i <= 2 ? noise / 10.0^(i - 1) : 0.0 for i in eachindex(maxdims)]
        noise!(sweeps, noises...)
    end
    return sweeps
end

function parse_maxdims(value::AbstractString, final_maxdim::Int)
    s = strip(value)
    if isempty(s)
        return unique(vcat([8, 16, 32, 64, 128], final_maxdim))
    end
    return parse_int_list(s)
end

function mpo_bond_dims(H::MPO)
    return [isnothing(linkind(H, b)) ? 1 : dim(linkind(H, b)) for b in 1:(length(H) - 1)]
end

function pauli_sum_to_mpo_spin(ps::PauliSum{N,T}, sites;
    tol=1e-14,
    compress=false,
    splitblocks=true,
    compress_cutoff=nothing,
    maxdim=nothing,
    mindim=1,
    return_info=false,
) where {N,T}
    length(sites) == N || throw(DimensionMismatch("PauliSum has N=$N but sites has $(length(sites)) site indices."))
    os = OpSum()
    kept_terms = 0
    for (pb, c0) in ps
        abs(c0) < tol && continue
        kept_terms += 1
        s = string(pb)
        term = Any[c0]
        n_nonid = 0
        for i in 1:N
            ch = s[i]
            ch == 'I' && continue
            push!(term, PAULI_TO_SPIN[ch])
            push!(term, i)
            n_nonid += 1
        end
        term[1] = c0 * 2^n_nonid
        if n_nonid == 0
            push!(term, "Id")
            push!(term, 1)
        end
        add!(os, term...)
    end
    kept_terms == 0 && add!(os, 0.0, "Id", 1)

    kwargs = if compress
        if compress_cutoff !== nothing && maxdim !== nothing
            (; splitblocks=splitblocks, cutoff=compress_cutoff, maxdim=maxdim, mindim=mindim)
        elseif compress_cutoff !== nothing
            (; splitblocks=splitblocks, cutoff=compress_cutoff, mindim=mindim)
        elseif maxdim !== nothing
            (; splitblocks=splitblocks, maxdim=maxdim, mindim=mindim)
        else
            (; splitblocks=splitblocks)
        end
    else
        (; splitblocks=splitblocks)
    end

    H = MPO(os, sites; kwargs...)
    if return_info
        return H, (
            n_input_terms=length(ps),
            n_kept_terms=kept_terms,
            bond_dims=mpo_bond_dims(H),
            maxlinkdim=maxlinkdim(H),
            construction_truncated=compress && (compress_cutoff !== nothing || maxdim !== nothing),
            construction_cutoff=compress ? compress_cutoff : nothing,
            construction_maxdim=compress ? maxdim : nothing,
            splitblocks=splitblocks,
        )
    end
    return H
end

function build_or_load_reference_state(nx::Int, ny::Int, psi_file::AbstractString;
    periodic=true,
    opt_maxdim=200,
    dmrg_maxdims=parse_maxdims("", opt_maxdim),
    dmrg_cutoff=1e-10,
    dmrg_noise=1e-8,
    seed=11,
    reuse=true,
    outputlevel=1,
    site_order="snake",
)
    if reuse && isfile(psi_file)
        data = JLD2.load(psi_file)
        @printf("Loaded optimized chi=%d MPS from %s\n", opt_maxdim, psi_file)
        return data["sites"], data["psi"], get(data, "energy", NaN)
    end

    nsites = nx * ny
    sites = siteinds("S=1/2", nsites; conserve_qns=false)
    H_pauli = pauli_xx_yy_zz_square(nx, ny; periodic=periodic, site_order=site_order)
    H_mpo = pauli_sum_to_mpo_spin(H_pauli, sites; compress=false)

    Random.seed!(seed)
    psi0 = random_mps(sites, neel_state(nx, ny; site_order=site_order); linkdims=min(8, opt_maxdim))
    sweeps = make_sweeps(dmrg_maxdims; cutoff=dmrg_cutoff, noise=dmrg_noise)
    @printf("Running periodic %dx%d AFM DMRG | opt_maxdim=%d | sweeps=%s\n", nx, ny, opt_maxdim, string(dmrg_maxdims))
    flush(stdout)
    energy, psi = dmrg(H_mpo, psi0, sweeps; outputlevel=outputlevel)
    orthogonalize!(psi, 1)
    normalize!(psi)

    metadata = Dict(
        "nx" => nx,
        "ny" => ny,
        "periodic" => periodic,
        "opt_maxdim" => opt_maxdim,
        "dmrg_maxdims" => collect(dmrg_maxdims),
        "dmrg_cutoff" => dmrg_cutoff,
        "dmrg_noise" => dmrg_noise,
        "energy" => real(energy),
        "site_order" => site_order,
        "hamiltonian" => "sum_<ij> XX+YY+ZZ, Pauli normalization",
    )
    mkpath(dirname(psi_file))
    @save psi_file sites psi energy metadata
    @printf("Saved optimized MPS to %s | energy %.12f | maxlinkdim %d\n", psi_file, real(energy), maxlinkdim(psi))
    flush(stdout)
    return sites, psi, real(energy)
end

function truncated_mps(psi::MPS, chi::Int; cutoff=1e-14)
    phi = copy(psi)
    ITensorMPS.truncate!(phi; maxdim=chi, cutoff=cutoff)
    orthogonalize!(phi, 1)
    normalize!(phi)
    return phi
end

function pauli_basis_from_string(s::AbstractString)
    Xs = Int[]
    Ys = Int[]
    Zs = Int[]
    for (i, c) in enumerate(s)
        if c == 'X'
            push!(Xs, i)
        elseif c == 'Y'
            push!(Ys, i)
        elseif c == 'Z'
            push!(Zs, i)
        elseif c == 'I'
            nothing
        else
            error("Unexpected Pauli character '$c' in `$s`.")
        end
    end
    return PauliBasis(Pauli(length(s), X=Xs, Y=Ys, Z=Zs))
end

function remap_pauli_string_to_mps_order(
    s::AbstractString,
    nx::Int,
    ny::Int,
    pauli_site_order::AbstractString,
    mps_site_order::AbstractString,
)
    lowercase(strip(pauli_site_order)) == lowercase(strip(mps_site_order)) && return String(s)
    raw = collect(String(s))
    length(raw) == nx * ny || error("Pauli string length $(length(raw)) != nx*ny=$(nx * ny).")
    mapped = fill('I', nx * ny)
    for y in 0:(ny - 1), x in 0:(nx - 1)
        pauli_site = site_index(x, y, nx, pauli_site_order)
        mps_site = site_index(x, y, nx, mps_site_order)
        mapped[mps_site] = raw[pauli_site]
    end
    return String(mapped)
end

function is_pauli_string_token(s::AbstractString)
    token = strip(s)
    return !isempty(token) && all(c -> c in ('I', 'X', 'Y', 'Z'), token)
end

function parse_complex_coeff_token(s::AbstractString)
    token = replace(strip(s), " " => "")
    occursin("im", token) || (token = replace(token, "i" => "im"))
    return parse(ComplexF64, token)
end

function add_paulisum_term!(
    Dict_W::Dict{Float64,PauliSum},
    nsites_ref::Base.RefValue{Int},
    t::Float64,
    pstr_raw::AbstractString,
    coeff::ComplexF64;
    nx::Int,
    ny::Int,
    pauli_site_order::AbstractString,
    mps_site_order::AbstractString,
)
    nsites_ref[] == 0 && (nsites_ref[] = length(pstr_raw))
    length(pstr_raw) == nsites_ref[] || error("Inconsistent Pauli string length at t=$t.")
    pstr = remap_pauli_string_to_mps_order(
        pstr_raw,
        nx,
        ny,
        pauli_site_order,
        mps_site_order,
    )

    W = get!(Dict_W, t) do
        PauliSum(nx * ny, ComplexF64)
    end
    pb = pauli_basis_from_string(pstr)
    W[pb] = (haskey(W, pb) ? W[pb] : 0.0 + 0.0im) + coeff
    return nothing
end

function discover_times(path::AbstractString; time_min=-Inf, time_max=Inf)
    times = Set{Float64}()
    open(path, "r") do io
        for raw in eachline(io)
            line = strip(raw)
            (isempty(line) || startswith(line, "#")) && continue
            comma = findfirst(==(','), line)
            comma === nothing && continue
            t = try
                parse(Float64, strip(line[1:prevind(line, comma)]))
            catch
                continue
            end
            if t >= time_min - 1e-12 && t <= time_max + 1e-12
                push!(times, t)
            end
        end
    end
    return sort(collect(times))
end

function load_selected_paulisums(
    path::AbstractString,
    selected_times;
    nx::Int,
    ny::Int,
    pauli_site_order::AbstractString="row_major",
    mps_site_order::AbstractString="row_major",
)
    selected = Set(Float64.(selected_times))
    Dict_W = Dict{Float64,PauliSum}()
    nsites_ref = Ref{Int}(0)

    open(path, "r") do io
        for raw in eachline(io)
            line = strip(raw)
            (isempty(line) || startswith(line, "#")) && continue
            parts = strip.(split(line, ','))
            length(parts) >= 2 || continue
            t = try
                parse(Float64, parts[1])
            catch
                continue
            end
            t in selected || continue

            fields = filter(x -> !isempty(x), parts[2:end])
            isempty(fields) && continue

            if length(fields) >= 3 && is_pauli_string_token(fields[1]) && !is_pauli_string_token(fields[2])
                re = parse(Float64, fields[2])
                im = parse(Float64, fields[3])
                add_paulisum_term!(
                    Dict_W,
                    nsites_ref,
                    t,
                    fields[1],
                    ComplexF64(re, im);
                    nx=nx,
                    ny=ny,
                    pauli_site_order=pauli_site_order,
                    mps_site_order=mps_site_order,
                )
                continue
            end

            pstrs = String[]
            coeffs = ComplexF64[]
            for field in fields
                if is_pauli_string_token(field)
                    push!(pstrs, String(field))
                else
                    push!(coeffs, parse_complex_coeff_token(field))
                end
            end
            length(pstrs) == length(coeffs) ||
                error("t=$t: $(length(pstrs)) Pauli strings vs $(length(coeffs)) coefficients")

            for (pstr_raw, coeff) in zip(pstrs, coeffs)
                add_paulisum_term!(
                    Dict_W,
                    nsites_ref,
                    t,
                    pstr_raw,
                    coeff;
                    nx=nx,
                    ny=ny,
                    pauli_site_order=pauli_site_order,
                    mps_site_order=mps_site_order,
                )
            end
        end
    end

    missing = setdiff(selected, Set(keys(Dict_W)))
    isempty(missing) || error("No Pauli terms loaded for selected times: $(sort(collect(missing)))")
    return Dict_W, nsites_ref[]
end

function coeff_norm(W::PauliSum)
    return sqrt(sum(abs2(c) for (_, c) in W))
end

function clip_paulisum(W::PauliSum{N,T}, threshold::Real) where {N,T}
    threshold <= 0 && return deepcopy(W)
    clipped = PauliSum(N, ComplexF64)
    for (pb, c) in W
        abs(c) >= threshold && (clipped[pb] = ComplexF64(c))
    end
    return clipped
end

function pauli_op_mps(psi::MPS, sites, j::Int, pauli::Char)
    haskey(PAULI_TO_SPIN, pauli) || error("Unsupported Pauli operator `$pauli`.")
    oppsi = copy(psi)
    oppsi[j] = noprime((2 * op(PAULI_TO_SPIN[pauli], sites[j])) * oppsi[j])
    return oppsi
end

pauli_x_mps(psi::MPS, sites, j::Int) = pauli_op_mps(psi, sites, j, 'X')

function ensure_result_header(path::AbstractString)
    isfile(path) && filesize(path) > 0 && return
    mkpath(dirname(path))
    open(path, "w") do io
        println(io, join([
            "time", "source_site", "site", "observable", "psi_chi", "psi_maxlinkdim",
            "opt_chi", "coeff_clip", "clip_label", "mpo_compress", "mpo_maxdim",
            "mpo_cutoff", "n_terms_before", "n_terms_after", "coeff_norm_before",
            "coeff_norm_after", "discarded_weight", "discarded_weight_sq",
            "mpo_maxlinkdim", "Re", "Im",
        ], ","))
    end
end

function load_done_keys(path::AbstractString)
    done = Set{Tuple{Float64,String,Int,Int,Int,String}}()
    if isfile(path) && filesize(path) > 0
        open(path, "r") do io
            header = split(strip(readline(io)), ',')
            col = Dict(String(name) => idx for (idx, name) in enumerate(header))
            required = ("time", "clip_label", "psi_chi", "mpo_maxdim", "site", "observable")
            all(haskey(col, name) for name in required) || return done
            maxidx = maximum(col[name] for name in required)
            for raw in eachline(io)
                line = strip(raw)
                isempty(line) && continue
                parts = split(line, ',')
                length(parts) >= maxidx || continue
                key = try
                    (
                        parse(Float64, parts[col["time"]]),
                        String(parts[col["clip_label"]]),
                        parse(Int, parts[col["psi_chi"]]),
                        parse(Int, parts[col["mpo_maxdim"]]),
                        parse(Int, parts[col["site"]]),
                        String(parts[col["observable"]]),
                    )
                catch
                    continue  # skip a partially written / corrupt line from a hard kill
                end
                push!(done, key)
            end
        end
    end
    return done
end

function append_result(path::AbstractString; time, source_site, site, observable, psi_chi,
    psi_maxlinkdim, opt_chi, coeff_clip, clip_label, mpo_compress, mpo_maxdim,
    mpo_cutoff, n_terms_before, n_terms_after, coeff_norm_before, coeff_norm_after,
    discarded_weight, discarded_weight_sq, mpo_maxlinkdim, value)
    open(path, "a") do io
        @printf(io, "%.16g,%d,%d,%s,%d,%d,%d,%.16g,%s,%d,%d,%.16g,%d,%d,%.16g,%.16g,%.16g,%.16g,%d,%.16g,%.16g\n",
            time,
            source_site,
            site,
            observable,
            psi_chi,
            psi_maxlinkdim,
            opt_chi,
            coeff_clip,
            clip_label,
            mpo_compress ? 1 : 0,
            mpo_maxdim,
            mpo_cutoff,
            n_terms_before,
            n_terms_after,
            coeff_norm_before,
            coeff_norm_after,
            discarded_weight,
            discarded_weight_sq,
            mpo_maxlinkdim,
            real(value),
            imag(value),
        )
    end
end

function write_metadata(path::AbstractString, pairs)
    open(path, "w") do io
        for (k, v) in pairs
            println(io, string(k), "=", string(v))
        end
    end
end

function main()
    script_dir = @__DIR__
    pp_mps_dir = get(ENV, "PP_MPS_DIR", joinpath(@__DIR__, "generated"))
    data_dir = get(ENV, "AFM_CLIP_DATA_DIR", pp_mps_dir)

    nx = env_int("NX", 6)
    ny = env_int("NY", 6)
    nsites = nx * ny
    observable = lowercase(strip(get(ENV, "OBSERVABLE", "xtx")))
    observable in ("xtx", "ztz", "expect") || error("OBSERVABLE must be `xtx`, `ztz`, or `expect`.")
    evolved_pauli = if haskey(ENV, "INITIAL_PAULI")
        normalize_pauli_symbol(ENV["INITIAL_PAULI"])
    elseif observable in ("xtx", "ztz")
        pauli_for_observable(observable)
    else
        normalize_pauli_symbol(get(ENV, "PAULI_OPERATOR", "X"))
    end
    pauli_csv_prefix = get(ENV, "PAULI_CSV_PREFIX", pauli_evolution_prefix(evolved_pauli))

    pauli_cutoff_label = get(ENV, "PAULI_CUTOFF_LABEL", "1e-4")
    default_csv_name = "$(pauli_csv_prefix)_$(nx)x$(ny)_N$(nsites)_cut$(pauli_cutoff_label).csv"
    local_csv = joinpath(script_dir, default_csv_name)
    data_csv = joinpath(data_dir, default_csv_name)
    default_csv = isfile(local_csv) ? local_csv : data_csv
    csv_file = get(ENV, "PAULI_CSV", default_csv)
    isfile(csv_file) || error("PAULI_CSV not found: $csv_file")

    source_site = env_int("SOURCE_SITE", 1)
    periodic = env_bool("PERIODIC", true)
    opt_chi = env_int("OPT_MPS_MAXDIM", 1400)
    psi_chis = parse_int_list(get(ENV, "PSI_CHIS", "250 450 600 800"))
    coeff_clips = parse_float_list(get(ENV, "COEFF_CLIPS", "1e-3 5e-4 1e-4 5e-5 1e-5"))
    pauli_site_order = get(ENV, "PAULI_SITE_ORDER", "snake")
    mps_site_order = get(ENV, "MPS_SITE_ORDER", "snake")
    mpo_maxdims = parse_int_list(get(ENV, "MPO_MAXDIMS", "0"))
    mpo_compress = env_bool("MPO_COMPRESS", false)
    mpo_cutoff = env_float("MPO_CUTOFF", 1e-10)
    mpo_splitblocks = env_bool("MPO_SPLITBLOCKS", true)
    right_pauli = observable in ("xtx", "ztz") ? pauli_for_observable(observable) :
        normalize_pauli_symbol(get(ENV, "RIGHT_PAULI", string(evolved_pauli)); default=evolved_pauli)
    if observable in ("xtx", "ztz") && right_pauli != evolved_pauli
        @warn "OBSERVABLE=$observable uses $(right_pauli)j on the ket, but INITIAL_PAULI=$evolved_pauli selected CSV prefix $(pauli_csv_prefix)."
    end
    j_keys = observable == "expect" ? Int[0] : begin
        value = strip(get(ENV, "J_KEYS", "all"))
        lowercase(value) == "all" ? collect(1:nsites) : parse_int_list(value)
    end
    all(j -> j == 0 || 1 <= j <= nsites, j_keys) || error("J_KEYS must be in 1:$nsites, or OBSERVABLE=expect.")

    time_min = haskey(ENV, "TIME_MIN") && !isempty(strip(ENV["TIME_MIN"])) ? parse(Float64, ENV["TIME_MIN"]) : -Inf
    time_max = haskey(ENV, "TIME_MAX") && !isempty(strip(ENV["TIME_MAX"])) ? parse(Float64, ENV["TIME_MAX"]) : 1.0
    chunk_id = env_int("TIME_CHUNK_ID", env_int("SLURM_ARRAY_TASK_ID", 1))
    n_chunks = env_int("TIME_N_CHUNKS", env_int("SLURM_ARRAY_TASK_COUNT", 1))

    outdir = get(ENV, "OUTDIR", joinpath(pp_mps_dir, "AFM-coeff-clip-MPO", "results"))
    run_label = get(ENV, "RUN_LABEL", mpo_compress ? "coeffclip_mpo" : "coeffclip_no_mpo")
    state_dir = get(ENV, "STATE_DIR", pp_mps_dir)
    result_dir = joinpath(outdir, run_label)
    mkpath(result_dir)
    mkpath(state_dir)

    dmrg_cutoff = env_float("DMRG_CUTOFF", 1e-10)
    dmrg_noise = env_float("DMRG_NOISE", 1e-8)
    dmrg_maxdims = parse_maxdims(get(ENV, "DMRG_MAXDIMS", ""), opt_chi)
    outputlevel = env_int("OUTPUTLEVEL", 1)
    reuse_mps = env_bool("REUSE_MPS", true)
    build_missing_mps = env_bool("BUILD_MISSING_MPS", false)
    seed = env_int("SEED", 11)
    mps_truncate_cutoff = env_float("MPS_TRUNCATE_CUTOFF", 1e-14)
    resume = env_bool("RESUME", true)
    dry_run = env_bool("DRY_RUN", false)
    build_mps_only = env_bool("BUILD_MPS_ONLY", false)
    BLAS.set_num_threads(env_int("BLAS_THREADS", 1))

    println("STARTED: ", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"))
    println("CSV: ", csv_file)
    println("OUTDIR: ", outdir)
    @printf("geometry=%dx%d periodic=%s source=%d observable=%s evolved_pauli=%s right_pauli=%s pauli_site_order=%s mps_site_order=%s\n",
        nx, ny, string(periodic), source_site, observable, string(evolved_pauli), string(right_pauli), pauli_site_order, mps_site_order)
    @printf("opt_chi=%d psi_chis=%s coeff_clips=%s mpo_compress=%s mpo_maxdims=%s\n",
        opt_chi, string(psi_chis), string(coeff_clips), string(mpo_compress), string(mpo_maxdims))
    flush(stdout)

    all_times = discover_times(csv_file; time_min=time_min, time_max=time_max)
    isempty(all_times) && error("No times found after TIME_MIN/TIME_MAX filtering.")
    t_keys = select_chunk(all_times, chunk_id, n_chunks)
    isempty(t_keys) && error("TIME_CHUNK_ID=$chunk_id / TIME_N_CHUNKS=$n_chunks selected no times.")
    @printf("Time filter selected %d total slices; chunk %d/%d has %d slices %.6g..%.6g\n",
        length(all_times), chunk_id, n_chunks, length(t_keys), first(t_keys), last(t_keys))
    flush(stdout)

    result_csv = joinpath(result_dir, "afm_coeff_clip_corr_$(run_label)_chunk$(chunk_id)_of_$(n_chunks).csv")
    metadata_file = joinpath(result_dir, "afm_coeff_clip_corr_$(run_label)_chunk$(chunk_id)_of_$(n_chunks)_metadata.txt")
    write_metadata(metadata_file, [
        "csv_file" => csv_file,
        "outdir" => outdir,
        "run_label" => run_label,
        "nx" => nx,
        "ny" => ny,
        "periodic" => periodic,
        "source_site" => source_site,
        "observable" => observable,
        "evolved_pauli" => evolved_pauli,
        "right_pauli" => right_pauli,
        "pauli_csv_prefix" => pauli_csv_prefix,
        "j_keys" => join(j_keys, " "),
        "opt_chi" => opt_chi,
        "psi_chis" => join(psi_chis, " "),
        "coeff_clips" => join(coeff_clips, " "),
        "pauli_site_order" => pauli_site_order,
        "mps_site_order" => mps_site_order,
        "mpo_compress" => mpo_compress,
        "mpo_maxdims" => join(mpo_maxdims, " "),
        "mpo_cutoff" => mpo_cutoff,
        "time_chunk_id" => chunk_id,
        "time_n_chunks" => n_chunks,
        "t_keys" => join(t_keys, " "),
        "build_mps_only" => build_mps_only,
    ])

    if dry_run
        println("DRY_RUN=1, stopping before DMRG and MPO contractions.")
        return
    end

    psi_file = get(ENV, "PSI_FILE",
        joinpath(state_dir, "psi_HXXYYZZ_$(nx)x$(ny)_L$(nsites)_chi$(opt_chi)_pbc$(periodic ? 1 : 0).jld2"))
    if !isfile(psi_file) && !build_missing_mps
        error("Reference MPS not found and BUILD_MISSING_MPS=false: $psi_file")
    end
    sites, psi_opt, energy = build_or_load_reference_state(
        nx,
        ny,
        psi_file;
        periodic=periodic,
        opt_maxdim=opt_chi,
        dmrg_maxdims=dmrg_maxdims,
        dmrg_cutoff=dmrg_cutoff,
        dmrg_noise=dmrg_noise,
        seed=seed,
        reuse=reuse_mps,
        outputlevel=outputlevel,
        site_order=mps_site_order,
    )
    if build_mps_only
        println("BUILD_MPS_ONLY=1, reference MPS is ready at $psi_file. Stopping before truncations and contractions.")
        return
    end

    psi_by_chi = Dict{Int,MPS}()
    for chi in psi_chis
        @printf("Preparing truncated MPS chi=%d from optimized chi=%d state\n", chi, opt_chi)
        psi_by_chi[chi] = truncated_mps(psi_opt, chi; cutoff=mps_truncate_cutoff)
        @printf("  chi=%d actual maxlinkdim=%d\n", chi, maxlinkdim(psi_by_chi[chi]))
    end
    OPpsi_by_chi = if observable in ("xtx", "ztz")
        Dict(chi => Dict(j => pauli_op_mps(psi_by_chi[chi], sites, j, right_pauli) for j in j_keys) for chi in psi_chis)
    else
        Dict{Int,Dict{Int,MPS}}()
    end

    ensure_result_header(result_csv)
    done = resume ? load_done_keys(result_csv) : Set{Tuple{Float64,String,Int,Int,Int,String}}()
    @printf("Loaded %d completed result keys from %s\n", length(done), result_csv)

    Dict_W, nsites_csv = load_selected_paulisums(
        csv_file,
        t_keys;
        nx=nx,
        ny=ny,
        pauli_site_order=pauli_site_order,
        mps_site_order=mps_site_order,
    )
    nsites_csv == nsites || error("CSV has Pauli length $nsites_csv but NX*NY=$nsites.")

    t0 = time()
    for (it, t) in enumerate(t_keys)
        W = Dict_W[t]
        norm_before = coeff_norm(W)
        n_before = length(W)
        @printf("time %d/%d t=%.6g | raw terms=%d | coeff_norm=%.12g\n", it, length(t_keys), t, n_before, norm_before)
        flush(stdout)

        for clip in coeff_clips
            clabel = clip_label(clip)
            Wc = clip_paulisum(W, clip)
            norm_after = coeff_norm(Wc)
            n_after = length(Wc)
            discarded = norm_before - norm_after
            discarded_sq = norm_before^2 - norm_after^2
            @printf("  clip=%s | terms %d -> %d | norm %.12g -> %.12g | discarded %.6e\n",
                clabel, n_before, n_after, norm_before, norm_after, discarded)
            flush(stdout)

            for mpo_maxdim in mpo_maxdims
                maxdim_arg = mpo_compress && mpo_maxdim > 0 ? mpo_maxdim : nothing
                W_mpo, mpo_info = pauli_sum_to_mpo_spin(
                    Wc,
                    sites;
                    compress=mpo_compress,
                    splitblocks=mpo_splitblocks,
                    compress_cutoff=mpo_compress ? mpo_cutoff : nothing,
                    maxdim=maxdim_arg,
                    return_info=true,
                )
                @printf("    MPO compress=%s maxdim=%d actual_maxlinkdim=%d\n",
                    string(mpo_compress), mpo_maxdim, mpo_info.maxlinkdim)
                flush(stdout)

                for chi in psi_chis
                    psi = psi_by_chi[chi]
                    psi_bra = psi'
                    psi_maxlinkdim = maxlinkdim(psi)
                    for j in j_keys
                        key = (Float64(t), String(clabel), Int(chi), Int(mpo_maxdim), Int(j), String(observable))
                        key in done && continue
                        value = if observable == "expect"
                            inner(psi_bra, W_mpo, psi)
                        else
                            inner(psi_bra, W_mpo, OPpsi_by_chi[chi][j])
                        end
                        append_result(
                            result_csv;
                            time=t,
                            source_site=source_site,
                            site=j,
                            observable=observable,
                            psi_chi=chi,
                            psi_maxlinkdim=psi_maxlinkdim,
                            opt_chi=opt_chi,
                            coeff_clip=clip,
                            clip_label=clabel,
                            mpo_compress=mpo_compress,
                            mpo_maxdim=mpo_maxdim,
                            mpo_cutoff=mpo_cutoff,
                            n_terms_before=n_before,
                            n_terms_after=n_after,
                            coeff_norm_before=norm_before,
                            coeff_norm_after=norm_after,
                            discarded_weight=discarded,
                            discarded_weight_sq=discarded_sq,
                            mpo_maxlinkdim=mpo_info.maxlinkdim,
                            value=value,
                        )
                        push!(done, key)
                    end
                end
            end
        end
        delete!(Dict_W, t)
        @printf("finished t=%.6g | elapsed %.2f min\n", t, (time() - t0) / 60)
        flush(stdout)
    end

    println("Saved results CSV: ", result_csv)
    println("COMPLETED: ", Dates.format(now(), "yyyy-mm-dd HH:MM:SS"))
end

if abspath(PROGRAM_FILE) == @__FILE__
    main()
end
