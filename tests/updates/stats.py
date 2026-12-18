import sys,statistics as st
def q(v,p): v=sorted(v); return v[min(len(v)-1,int(p*len(v)))] if v else 0
for f in sys.argv[1:]:
    rows=[l.rstrip('\n').split('\t') for l in open(f)][1:]
    j=[float(r[1]) for r in rows]; fs=[float(r[2]) for r in rows]; io=[float(r[3]) for r in rows if len(r)>3]; iof=[float(r[4]) for r in rows if len(r)>4]; cpu=[float(r[5]) for r in rows if len(r)>5]
    print(f"{f}: n={len(rows)} jitter p50/p99/max={q(j,.5):.1f}/{q(j,.99):.1f}/{max(j):.0f} ms  fsync p50/p99/max={q(fs,.5):.0f}/{q(fs,.99):.0f}/{max(fs):.0f} ms  fsync>500ms={sum(x>500 for x in fs)}  >1s={sum(x>1000 for x in fs)}  PSI io some max={max(io):.0f} full max={max(iof):.0f} mean some={st.mean(io):.1f}  cpu some max={max(cpu):.0f}")
