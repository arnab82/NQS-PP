#=
pauli_w_io.jl -- save the Pauli-propagated operator W(t) once (pp_propagate_save.jl) and read it back as flip groups in
the contraction chunks (pp_nqs_fused.jl with W_DIR), so the propagation is not repeated in every sample chunk.

File W_<label>_t<step>.bin (written to .tmp, then renamed: a present file is always complete):
    "PPW1" | N::Int64 | word bytes::Int64 | n::Int64 | t::Float64 | z[1:n]::W | x[1:n]::W | c[1:n]::ComplexF64
(W = PauliOperators.word_type(N); x = flip bits, z = phase bits, the SparsePauliVector convention.)
=#
wfile(dir, label, step) = joinpath(dir, "W_$(label)_t$(step).bin")

function save_w(path, W, N, t)
    n = W.n; WT = eltype(W.x)
    open(path * ".tmp", "w") do io
        write(io, b"PPW1", Int64(N), Int64(sizeof(WT)), Int64(n), Float64(t))
        write(io, view(W.z, 1:n)); write(io, view(W.x, 1:n)); write(io, view(W.c, 1:n))
        flush(io)
    end
    # a full disk can make close() fail silently and leave a short file: never rename one into place
    want = 36 + n * (2 * sizeof(WT) + sizeof(eltype(W.c)))
    filesize(path * ".tmp") == want || error("short write of $path ($(filesize(path * ".tmp")) of $want bytes): disk full?")
    mv(path * ".tmp", path; force = true)
    return n
end

"Header of a saved operator: (N, word bytes, n, t)."
function read_w_header(io)
    String(read(io, 4)) == "PPW1" || error("not a PPW1 operator file")
    return read(io, Int64), read(io, Int64), read(io, Int64), read(io, Float64)
end

"""
    load_w_groups(path, N; block = 2^24) -> (groups::Vector{FlipGroupPP}, n_terms, t)

Streams the saved operator in blocks and builds the flip groups directly (same result as spv_groups_any on the live
SparsePauliVector), so only the groups, not the whole operator, are held in memory.
"""
function load_w_groups(path, N; block::Int = 1 << 24)
    WT = PauliOperators.word_type(N)
    g = Dict{Vector{Int16},FlipGroupPP}(); o = one(WT)
    n = 0; t = 0.0
    open(path, "r") do io
        Nf, wb, n, t = read_w_header(io)
        Nf == N && wb == sizeof(WT) || error("$path: N = $Nf, word bytes $wb; expected N = $N, $(sizeof(WT))")
        h = position(io); oz = h; ox = h + n * sizeof(WT); oc = ox + n * sizeof(WT)
        zb = Vector{WT}(undef, min(block, max(n, 1))); xb = similar(zb); cb = Vector{ComplexF64}(undef, length(zb))
        F = Int16[]; Z = Int16[]
        for s in 0:block:n-1
            m = min(block, n - s)
            seek(io, oz + s * sizeof(WT)); read!(io, view(zb, 1:m))
            seek(io, ox + s * sizeof(WT)); read!(io, view(xb, 1:m))
            seek(io, oc + s * 16);         read!(io, view(cb, 1:m))
            @inbounds for e in 1:m
                x = xb[e]; z = zb[e]; empty!(F); empty!(Z); ny = 0
                for q in 1:N
                    xq = (x >> (q - 1)) & o == o; zq = (z >> (q - 1)) & o == o
                    xq && push!(F, q); zq && push!(Z, q); (xq && zq) && (ny += 1)
                end
                grp = get(g, F, nothing)
                if grp === nothing
                    grp = FlipGroupPP(copy(F), Int16[], Int32[1], ComplexF64[]); g[grp.flips] = grp
                end
                append!(grp.zsites, Z); push!(grp.zoff, Int32(length(grp.zsites) + 1)); push!(grp.ct, cb[e] * (-im)^ny)
            end
        end
    end
    return collect(values(g)), n, t
end

"Part files W_<label>_p<i>of<k>_t<step>.bin of a split propagation (pp_propagate_save.jl NPARTS), all k present, else []."
function w_part_files(dir, label, step)
    pre = "W_" * label * "_p"; suf = "_t$(step).bin"; hits = Tuple{Int,Int,String}[]
    for f in readdir(dir)
        (startswith(f, pre) && endswith(f, suf)) || continue
        m = match(r"^(\d+)of(\d+)$", f[length(pre)+1:end-length(suf)]); m === nothing && continue
        push!(hits, (parse(Int, m[1]), parse(Int, m[2]), joinpath(dir, f)))
    end
    isempty(hits) && return String[]
    k = hits[1][2]; all(h -> h[2] == k, hits) || error("$dir: mixed part counts for $label at step $step")
    sort!(hits); [h[1] for h in hits] == collect(1:k) || error("$dir: parts of $label at step $step incomplete ($(length(hits)) of $k)")
    return [h[3] for h in hits]
end
