import json,sys
import numpy as np, pandas as pd
from scipy import stats
from scipy.special import expit
sys.path.insert(0,'.')
from metalib import *
d=pd.read_csv('analysis/extraction_models.csv')
print('start',flush=True)
d['x']=d.n_correct.astype(float); d['n']=d.n_val.astype(float)
P=d[d.selected_primary==1].copy().reset_index(drop=True)
P['y'],P['v']=logit_es(P.x,P.n)
R={}
def bt(r,i=0):
    return dict(oa=100*expit(r['b'][i]),lo=100*expit(r['ci_lb'][i]),hi=100*expit(r['ci_ub'][i]))
def summ(r):
    o=bt(r); o.update(k=r['k'],tau2=r['tau2'],I2=r['I2'],Q=r['QE'],Qp=r['QEp'],logit=r['b'][0],se=r['se'][0],p=r['pval'][0])
    if 'pi_lb' in r: o.update(pi_lo=100*expit(r['pi_lb']),pi_hi=100*expit(r['pi_ub']))
    return o
# A primary
prim=rma(P.y,P.v); R['primary']=summ(prim)
R['primary_wald']=summ(rma(P.y,P.v,knha=False))
R['primary_DL']=summ(rma(P.y,P.v,method='DL'))
# B family
fam={}
for f,g in P.groupby('family'):
    if len(g)>=3:
        r=rma(g.y,g.v); fam[f]=summ(r)
    else: fam[f]=dict(k=len(g))
R['family']=fam
Xf=np.column_stack([np.ones(len(P)),(P.family=='Deep learning').astype(float),(P.family=='Hybrid/ensemble').astype(float)])
rf=rma(P.y,P.v,Xf); F,m,df,p=mod_test(rf,[1,2]); R['family_test']=dict(F=F,df1=m,df2=df,p=p,tau2=rf['tau2'],coef=[float(c) for c in rf['b']],se=[float(c) for c in rf['se']])
# C sensitivity
S={}
S['FT_double_arcsine']=None
yf,vf=ft_es(P.x,P.n); rft=rma(yf,vf); nh=len(P)/np.sum(1/P.n)
bt_ft=lambda t: 100*np.sin(t/2)**2   # Miller back-transform approx (harmonic-mean n correction negligible for OA scale)
S['FT_double_arcsine']=dict(oa=bt_ft(rft['b'][0]),lo=bt_ft(rft['ci_lb'][0]),hi=bt_ft(rft['ci_ub'][0]),tau2=rft['tau2'],I2=rft['I2'])
g=glmm_binom_normal(P.x,P.n); S['GLMM_binomial_normal']=dict(oa=100*expit(g['mu']),lo=100*expit(g['ci'][0]),hi=100*expit(g['ci'][1]),tau=g['tau'])
pr=(P.x/P.n).values; rraw=rma(pr,pr*(1-pr)/P.n.values); S['raw_proportion']=dict(oa=100*rraw['b'][0],lo=100*rraw['ci_lb'][0],hi=100*rraw['ci_ub'][0],tau2=rraw['tau2'],I2=rraw['I2'])
# leave-one-out
loo=[]
for i in range(len(P)):
    m_=np.ones(len(P),bool); m_[i]=False; r=rma(P.y[m_],P.v[m_]); loo.append(100*expit(r['b'][0]))
loo=np.array(loo); S['leave_one_out']=dict(min=loo.min(),max=loo.max(),min_id=P.article_id[loo.argmin()],max_id=P.article_id[loo.argmax()])
# three-level, all non-paired_only rows
A=d[d.paired_only==0].copy(); A['y'],A['v']=logit_es(A.x,A.n)
t3=threelevel(A.y.values,A.v.values,A.article_id.values); S['three_level_article']=dict(oa=100*expit(t3['mu']),lo=100*expit(t3['ci'][0]),hi=100*expit(t3['ci'][1]),tau2=t3['tau2'],omega2=t3['omega2'],m=t3['m'],K=t3['K'])
t3d=threelevel(A.y.values,A.v.values,A.dataset_id.values); S['three_level_cluster_dataset']=dict(oa=100*expit(t3d['mu']),lo=100*expit(t3d['ci'][0]),hi=100*expit(t3d['ci'][1]),m=t3d['m'])
# alternative selection rules
def pick(g,rule):
    g=g[g.paired_only==0]
    if rule=='highest': return g.loc[g.oa.idxmax()]
    if rule=='lowest': return g.loc[g.oa.idxmin()]
    s=g.sort_values('oa').reset_index(drop=True); return s.iloc[(len(s)-1)//2]
for rule in ['highest','median','lowest']:
    rows=pd.DataFrame([pick(g,rule) for _,g in d.groupby('study_id')])
    rows['y'],rows['v']=logit_es(rows.x,rows.n); r=rma(rows.y,rows.v); S['selection_'+rule]=summ(r)
# cap
Pc=P.copy(); cap=np.minimum(Pc.n,1e4); Pc['x']=Pc.x*cap/Pc.n; Pc['n']=cap; Pc['y'],Pc['v']=logit_es(Pc.x,Pc.n); S['cap_n_1e4']=summ(rma(Pc.y,Pc.v))
# drop approx/derived/data_conflict
Pk=P[(P.n_val_basis=='stated')&(P.data_conflict==0)]; S['stated_only_no_conflict']=summ(rma(Pk.y,Pk.v))
S['stated_only_no_conflict']['k']=len(Pk)
# strict stopping rule
Ps=P[P.stage1b_rank<=668]; S['strict_rank_le_668']=summ(rma(Ps.y,Ps.v))
# drop scope-doubtful
Pd=P[~P.article_id.isin(['R02868'])]; S['drop_R02868_binary_reedbed']=summ(rma(Pd.y,Pd.v))
# quality >=6
Pq=P[P.quality>=6]; S['quality_ge6']=summ(rma(Pq.y,Pq.v))
R['sensitivity']=S
# D paired
pc=pd.read_csv('analysis/paired_comparisons.csv'); PD={}
for c,g in pc.groupby('contrast'):
    p1=g.oa1/100; p2=g.oa2/100; diff=(g.oa1-g.oa2).values
    v0=(100**2*(p1*(1-p1)+p2*(1-p2))/g.n_val).values
    v5=np.maximum(v0-2*0.5*(100**2*np.sqrt(p1*(1-p1)*p2*(1-p2))/g.n_val).values,1e-12)
    r=rma(diff,v0); r5=rma(diff,v5)
    lg=np.log(p1/(1-p1))-np.log(p2/(1-p2)); vl=(1/(g.n_val*p1*(1-p1))+1/(g.n_val*p2*(1-p2))).values
    d_=lg.values*np.sqrt(3)/np.pi; vd=vl*3/np.pi**2; rg=rma(d_,vd)
    PD[c]=dict(k=len(g),diff=r['b'][0],lo=r['ci_lb'][0],hi=r['ci_ub'][0],p=r['pval'][0],tau2=r['tau2'],I2=r['I2'],diff_corr05=r5['b'][0],lo05=r5['ci_lb'][0],hi05=r5['ci_ub'][0],g=rg['b'][0],g_lo=rg['ci_lb'][0],g_hi=rg['ci_ub'][0],
      n_dl_better=int((diff>0).sum()),ids=list(g.article_id))
R['paired']=PD
# E meta-regression
def design(P_):
    X=pd.DataFrame({'Intercept':1.0,'Deep learning':(P_.family=='Deep learning')*1.0,'Hybrid/ensemble':(P_.family=='Hybrid/ensemble')*1.0,
      'Data fusion':P_.fusion.astype(float),'Resolution: low (>30 m)':(P_.resolution=='low')*1.0,'Resolution: high (<10 m)':(P_.resolution=='high')*1.0,
      'Validation: design-based':(P_.validation=='design_based')*1.0,'Validation: independent site/spatial':(P_.validation.isin(['independent_site','spatial_block']))*1.0,
      'Publication year (per year)':P_.year-2022.0})
    return X
Xd=design(P); cc=P.resolution.notna().values
MR={}
# univariable
groups={'Model family':['Deep learning','Hybrid/ensemble'],'Data fusion':['Data fusion'],'Resolution class':['Resolution: low (>30 m)','Resolution: high (<10 m)'],'Validation design':['Validation: design-based','Validation: independent site/spatial'],'Publication year':['Publication year (per year)']}
uni={}
for name,cols in groups.items():
    m_=cc if name=='Resolution class' else np.ones(len(P),bool)
    X=np.column_stack([np.ones(m_.sum())]+[Xd.loc[m_,c].values for c in cols])
    r=rma(P.y[m_].values,P.v[m_].values,X); idx=list(range(1,len(cols)+1)); F,mm,df,p=mod_test(r,idx)
    uni[name]=dict(k=int(m_.sum()),F=F,df1=mm,df2=df,p=p,tau2=r['tau2'],coef={c:(float(r['b'][i+1]),float(r['se'][i+1]),float(r['pval'][i+1])) for i,c in enumerate(cols)})
MR['univariable']=uni
allcols=[c for c in Xd.columns if c!='Intercept']
Xm=Xd.loc[cc,:].values; rm=rma(P.y[cc].values,P.v[cc].values,Xm)
F,mm,df,p=mod_test(rm,list(range(1,Xm.shape[1])))
MR['multivariable']=dict(k=int(cc.sum()),F=F,df1=mm,df2=df,p=p,tau2=rm['tau2'],R2=max(0,100*(prim['tau2']-rm['tau2'])/prim['tau2']) if prim['tau2']>0 else 0,
   coef={c:(float(rm['b'][i]),float(rm['se'][i]),float(rm['ci_lb'][i]),float(rm['ci_ub'][i]),float(rm['pval'][i])) for i,c in enumerate(Xd.columns)})
# region subgroup pooled
reg={}
for rg_,g in P.groupby('region'):
    if len(g)>=3:
        reg[rg_]=summ(rma(g.y,g.v))
    else: reg[rg_]=dict(k=len(g))
MR['region']=reg
# sample-size relation
MR['spearman_oa_logn']=dict(zip(['rho','p'],map(float,stats.spearmanr(P.oa,np.log10(P.n)))))
MR['spearman_oa_year']=dict(zip(['rho','p'],map(float,stats.spearmanr(P.oa,P.year))))
R['metareg']=MR
# F publication bias
eg=egger(P.y.values,P.v.values); pt=peters(P.y.values,P.x.values,P.n.values)
tf_l=trimfill(P.y.values,P.v.values,'left'); tf_r=trimfill(P.y.values,P.v.values,'right')
R['pubbias']=dict(egger=eg,peters=pt,trimfill_left=dict(k0=tf_l['k0'],oa=100*expit(tf_l['b']),lo=100*expit(tf_l['lo']),hi=100*expit(tf_l['hi'])),trimfill_right=dict(k0=tf_r['k0'],oa=100*expit(tf_r['b']),lo=100*expit(tf_r['lo']),hi=100*expit(tf_r['hi'])))
# extra subgroups
P['vgrp']=np.where(P.validation.isin(['random_split','random_kfold']),'Internal (random split / k-fold)',np.where(P.validation=='design_based','Design-based reference sample','Independent site or spatial block'))
sg={}
for col in ['vgrp','resolution','fusion']:
    sg[col]={}
    for lv,g in P.groupby(col):
        sg[col][str(lv)]=summ(rma(g.y,g.v)) if len(g)>=3 else dict(k=len(g))
R['subgroups']=sg
R['family_by_validation']=pd.crosstab(P.family,P.vgrp).to_dict()
R['oa_bands']=dict(ge95=int((P.oa>=95).sum()),ge90=int((P.oa>=90).sum()),lt85=int((P.oa<85).sum()),lt80=int((P.oa<80).sum()))
# G descriptives
P['period']=pd.cut(P.year,[1999,2009,2015,2019,2025],labels=['2000-2009','2010-2015','2016-2019','2020-2025'])
R['desc']=dict(n_studies=len(P),n_model_rows=len(d),by_period=P.period.value_counts().sort_index().to_dict(),by_region=P.region.value_counts().to_dict(),by_family=P.family.value_counts().to_dict(),
  by_validation=P.validation.value_counts().to_dict(),by_resolution=P.resolution.fillna('not recorded').value_counts().to_dict(),by_fusion=P.fusion.value_counts().to_dict(),
  by_nvalbasis=P.n_val_basis.value_counts().to_dict(),n_conflict=int(P.data_conflict.sum()),oa_min=float(P.oa.min()),oa_max=float(P.oa.max()),oa_median=float(P.oa.median()),oa_iqr=[float(P.oa.quantile(.25)),float(P.oa.quantile(.75))],
  nval_median=float(P.n.median()),nval_iqr=[float(P.n.quantile(.25)),float(P.n.quantile(.75))],nval_max=float(P.n.max()),sel_rule=P.selection_rule.value_counts().to_dict(),
  models_per_study=d.groupby('study_id').size().value_counts().sort_index().to_dict(),quality_mean=float(P.quality.mean()),quality_sd=float(P.quality.std()),quality_median=float(P.quality.median()),
  n_classes_median=float(P.n_classes.dropna().median()),n_classes_k=int(P.n_classes.notna().sum()))
json.dump(R,open('analysis/results.json','w'),indent=1,default=lambda o: o.item() if hasattr(o,'item') else str(o))
P.to_csv('analysis/primary_estimates.csv',index=False)
print(json.dumps({k:R[k] for k in ['primary','family','family_test']},indent=1,default=lambda o:o.item() if hasattr(o,'item') else str(o)))
