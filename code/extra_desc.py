import json,re,numpy as np,pandas as pd
from scipy import stats
import sys; sys.path.insert(0,"."); from metalib import *
from scipy.special import expit
P=pd.read_csv('analysis/primary_estimates.csv')
M=pd.read_csv('analysis/extraction_models.csv')
def vg(r):
    return {'random_split':'Internal','random_kfold':'Internal','design_based':'Design-based','independent_site':'Independent','spatial_block':'Independent'}[r]
P['vgr']=P.validation.map(vg)
out={}
# family x validation pooled OA
fv={}
for (v,f),g in P.groupby(['vgr','family']):
    if len(g)>=3:
        r=rma(g.y.values,g.v.values); fv[f'{v}|{f}']=dict(k=len(g),oa=float(expit(r['b'][0])*100),lo=float(expit(r['ci_lb'][0])*100),hi=float(expit(r['ci_ub'][0])*100))
    else: fv[f'{v}|{f}']=dict(k=len(g),oa=float(np.median(g.oa)))
out['family_by_validation_pooled']=fv
# descriptive median OA by validation group
out['median_oa_by_vgr']={k:[float(g.oa.median()),float(g.oa.quantile(.25)),float(g.oa.quantile(.75)),len(g)] for k,g in P.groupby('vgr')}
out['median_oa_by_family']={k:[float(g.oa.median()),float(g.oa.quantile(.25)),float(g.oa.quantile(.75)),len(g)] for k,g in P.groupby('family')}
# period x family, region x validation
out['period_family']=pd.crosstab(P.period if 'period' in P else pd.cut(P.year,[1999,2009,2015,2019,2025],labels=['2000-09','2010-15','2016-19','2020-25']),P.family).to_dict()
out['region_vgr']=pd.crosstab(P.region,P.vgr).to_dict()
# spearman OA vs n_classes
q=P.dropna(subset=['n_classes']); rho,p=stats.spearmanr(q.n_classes,q.oa); out['spearman_oa_nclasses']=dict(rho=float(rho),p=float(p),k=len(q))
# n_classes by family
out['nclasses_median']=float(q.n_classes.median()); out['nclasses_iqr']=[float(q.n_classes.quantile(.25)),float(q.n_classes.quantile(.75))]
# algorithm tallies from primary model labels (approximate, label-based)
lab=P.model_label.fillna('').str.lower()
def has(p): return int(lab.str.contains(p,regex=True).sum())
out['alg_tally_primary']={'random forest':has(r'random forest|\brf\b|\brfe'),'svm':has(r'svm|support vector'),'cnn/u-net/deeplab/resnet/transformer/lstm':has(r'cnn|u-?net|deeplab|resnet|transformer|lstm|convolution|segnet|vgg|swin|densenet|efficientnet'),'xgboost/gbm/boost':has(r'xgb|boost|gbm|lightgbm|catboost'),'decision tree/cart':has(r'cart|decision tree'),'knn':has(r'knn|nearest'),'ann/mlp':has(r'ann\b|mlp|neural|perceptron'),'maxlik/other':0}
# quality
out['quality_dist']=P.quality.value_counts().sort_index().to_dict()
# OA by period (pooled)
per=pd.cut(P.year,[1999,2009,2015,2019,2025],labels=['2000-09','2010-15','2016-19','2020-25'])
pp={}
for k,g in P.groupby(per,observed=True):
    r=rma(g.y.values,g.v.values); pp[str(k)]=dict(k=len(g),oa=float(expit(r['b'][0])*100),lo=float(expit(r['ci_lb'][0])*100),hi=float(expit(r['ci_ub'][0])*100))
out['period_pooled']=pp
# share of studies with n_val<=500
out['nval_le500']=int((P.n<=500).sum()); out['nval_ge1e5']=int((P.n>=1e5).sum())
# models per study with >1 families
fam_per=M[M.paired_only==0].groupby('article_id').family.nunique(); out['studies_multi_family']=int((fam_per>1).sum())
json.dump(out,open('analysis/extra_desc.json','w'),indent=1,default=str)
print(json.dumps(out,indent=1,default=str)[:5000])
