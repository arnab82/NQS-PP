const ROOT=joinpath(@__DIR__,"..")
include(joinpath(ROOT,"code","nqs_core.jl"))
include(joinpath(ROOT,"code","cluster","lattices.jl"))
include(joinpath(ROOT,"code","pairproduct.jl"))
using Test, LinearAlgebra, Random, Printf

function s2mul_test(v,N)
    out=(3N/4).*v
    for x in 0:length(v)-1, i in 1:N-1, j in i+1:N
        bi=(x>>(i-1))&1; bj=(x>>(j-1))&1
        out[x+1]+=0.5*(bi==bj ? 1 : -1)*v[x+1]
        bi!=bj && (out[(x⊻(1<<(i-1))⊻(1<<(j-1)))+1]+=v[x+1])
    end
    out
end

@testset "pair-product fast kernels" begin
    l=bilayer(2,2;J=1.0,Jperp=1.0); pp=PairProduct(l;noise=0.12,seed=19); rng=Xoshiro(20)
    @test maximum(abs(ppf(pp,x,y)-ppf(pp,y,x)) for x in 1:l.N,y in 1:l.N)<1e-14
    pv=zeros(ComplexF64,1<<l.N)
    for x in 0:length(pv)-1
        count_ones(x)==l.N÷2 || continue
        sig=config_of(x,l.N); st=pp_init(pp,sig); isfinite(real(st.logdet)) && (pv[x+1]=exp(st.logdet))
    end
    pv./=norm(pv)
    @test abs(real(dot(pv,s2mul_test(pv,l.N))))<1e-10
    worst_tab=0.0; worst_direct=0.0; worst_update=0.0
    for _ in 1:20
        s=random_sector_config(l.N,rng); ps=pp_init(pp,s)
        isfinite(real(ps.logdet)) || continue
        Q,P,T=pp_tables(pp,ps); ups=findall(>(0),s); dns=findall(<(0),s)
        i=rand(rng,ups); j=rand(rng,dns)
        r,q=pp_ratio(pp,ps,i,j); rt=pp_ratio_tab(pp,ps,Q,P,T,i,j)
        rd=pp_ratio_general(pp,ps,s,(i,j))
        worst_tab=max(worst_tab,abs(r-rt)/max(abs(r),1e-12))
        worst_direct=max(worst_direct,abs(r-rd)/max(abs(r),1e-12))
        pp_apply!(pp,ps,i,j,r,q); s[i],s[j]=s[j],s[i]; fresh=pp_init(pp,s)
        worst_update=max(worst_update,abs(exp(ps.logdet-fresh.logdet)-1))
    end
    @test worst_tab<1e-10
    @test worst_direct<1e-10
    @test worst_update<1e-9

    s=random_sector_config(l.N,rng); ps=pp_init(pp,s)
    while !isfinite(real(ps.logdet)); s=random_sector_config(l.N,rng); ps=pp_init(pp,s); end
    O=zeros(ComplexF64,length(pp.φ)); pp_logderivs!(O,pp,ps)
    p=findfirst(>(1e-8),abs.(O)); h=1e-6; old=pp.φ[p]
    pp.φ[p]=old+h; ap=pp_init(pp,s).logdet
    pp.φ[p]=old-h; am=pp_init(pp,s).logdet
    pp.φ[p]=old
    fd=(ap-am)/(2h)
    @test abs(fd-O[p])<1e-7

    @printf("pair product max errors: table %.1e direct %.1e update %.1e derivative %.1e\n",
            worst_tab,worst_direct,worst_update,abs(fd-O[p]))
end
