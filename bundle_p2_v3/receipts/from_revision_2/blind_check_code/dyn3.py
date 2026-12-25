import sys; sys.path.insert(0,'code'); import json,dyn
ep=json.load(open('out/epochs.json')); b=ep['2016 split + DECam 2018']; e15=[57114.,-3.118,.932,.10,.10]; a=[e15]+b
for lab,E in [('all 7 epochs',a),('no 2023',a[:-1]),('no HST',a[:5]+a[6:]),('no 2015, no 2018',ep['2016 split'])]:
    p4=dyn.line(E,z=False); p6=dyn.line(E); o=[dyn.orbit(E,M,ntry=14,seed=3) for M in (5e17,1.5e18)]
    print(lab,'| straight 4 par %.1f/%d'%p4[:2],'| straight+parallax %.1f/%d'%p6[:2],'| bound',[('%.1f/%d'%(x[0],2*len(E)-6),{k:round(v,2) for k,v in x[1].items()}) for x in o])
