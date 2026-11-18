"""8x8 J1-J2 J2 = 0.5 bands from the pooled samples of 2026-11-18: c8l4_pp_sp1112 (unfiltered, 12 Nov state) + c8l4_pp_sp1112gf
(bad chains discarded; same state and W(t)); the two sets agree within statistics (rms z 0.5-1.1 per time), so they are pooled.
    python3 run_j1j2_05_8_pooled.py   -> out/j1j2_05_8p_signals.csv, poles, lines, figure (same protocol as j1j2_05_8)"""
import os, sys, protocol_bands as pb   # out/psd_rank2_boot.jl is already in place
c = dict(pb.SYS["j1j2_05_8"]); c["res"] = os.path.join(pb.CR, "incoming_20261118/j1j2-projected/8x8_J20.5/pooled_sp1112_gf_20261118")
c["title"] = c["title"].replace("w10", "w10, pooled 18 Nov"); pb.SYS["j1j2_05_8p"] = c
pb.signals("j1j2_05_8p"); pb.fits("j1j2_05_8p"); pb.plot("j1j2_05_8p")
