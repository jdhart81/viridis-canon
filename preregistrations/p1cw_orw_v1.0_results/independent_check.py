
import sys,json,importlib.util,numpy as np,pandas as pd,statsmodels.formula.api as smf
P=sys.argv[1]; sys.path.insert(0,P)
sp=importlib.util.spec_from_file_location("rt",P+"/run_test.py"); rt=importlib.util.module_from_spec(sp); sp.loader.exec_module(rt)
d=pd.read_csv("predictors_blind.csv.gz").merge(pd.read_csv("outcomes.csv"),on="fod_id",validate="1:1").merge(pd.read_csv("wind_blind_or.csv"),on="fod_id",validate="1:1")
r=rt.fit_twoway(rt.add_regions(d),"B",fes=rt.FES_R,crit=3.8); print("P1C frozen test code: beta %.6f max SE %.6f interval %s %s n %d"%(r["beta"],r["se_max"],np.round(r["interval_registered"],5),r["reading_registered"],r["n"]))
u=d[~d.on_hold_B.astype(bool)&~d.cens_B.astype(bool)].copy(); u=rt.add_regions(u)
u["y"]=np.log10(u.fire_size); u["L"]=np.log10(u.Aenc_B)-4.05; u["z"]=(u.W3-u.W3.mean())/u.W3.std(ddof=0); u["lr"]=np.log10(u.rho_B+.001); u["ld"]=np.log10(u.road_dist_m+30)
base="erc_pct+lr+ld+C(fuel_group)+C(cause)+C(month)+C(fire_year)+C(region40)"
for f,t in (("y~L+"+base,"L"),("y~L*z+L:C(cause)+z:C(cause)+"+base,"L:z")):
    m=smf.ols(f,u).fit(cov_type="cluster",cov_kwds={"groups":u.fire_year}); print("statsmodels",t,"est %.6f year-clustered SE %.6f"%(m.params[t],m.bse[t]))
u["acres"]=u.fire_size; print("per tenfold %.1f%%"%(100*(10**r["beta"]-1)), "95%% CI %.1f%% to %.1f%%"%tuple(100*(10**(r["beta"]+k*1.96*r["se_max"])-1) for k in (-1,1)))
