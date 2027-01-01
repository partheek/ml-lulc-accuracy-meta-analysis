import json,sys,os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
from scipy.special import expit
sys.path.insert(0,'.')
from metalib import *
os.makedirs('figs',exist_ok=True)
R=json.load(open('analysis/results.json'))
P=pd.read_csv('analysis/primary_estimates.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'ps.fonttype':42})
C={'Traditional ML':'#0072B2','Deep learning':'#D55E00','Hybrid/ensemble':'#009E73'}
def save(fig,name):
    fig.savefig(f'figs/{name}.pdf',bbox_inches='tight'); fig.savefig(f'figs/{name}.eps',bbox_inches='tight'); fig.savefig(f'figs/{name}.png',dpi=300,bbox_inches='tight'); plt.close(fig)
# ---- Fig 1 PRISMA
cnt=json.load(open('analysis/prisma_counts.json'))
fig,ax=plt.subplots(figsize=(7.2,8.6)); ax.set_xlim(0,10); ax.set_ylim(0,12.4); ax.axis('off')
def box(x,y,w,h,t,fc='#F2F2F2',fs=8.2,bold=False):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02,rounding_size=0.08',fc=fc,ec='#444',lw=0.8))
    ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,fontweight='bold' if bold else 'normal',linespacing=1.25)
def arr(x1,y1,x2,y2): ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='-|>',color='#444',lw=0.9))
L,Wd=0.2,4.6; X2=5.3; W2=4.6
box(L,11.0,Wd,1.15,f"Records identified (open-access databases)\nDOAJ n = {cnt['doaj']:,}; Europe PMC n = {cnt['epmc']:,}\nTotal n = {cnt['identified']:,}",'#DCE9F5')
box(X2,11.0,W2,1.15,f"Duplicates removed\nn = {cnt['duplicates']:,}")
arr(L+Wd,11.57,X2,11.57)
box(L,9.4,Wd,1.05,f"Unique records screened, stage 1a (rules)\nn = {cnt['unique']:,}")
arr(L+Wd/2,11.0,L+Wd/2,10.45)
box(X2,9.2,W2,1.45,f"Excluded at stage 1a, n = {cnt['x1a']:,}\nno LULC modelling target {cnt['x1a_off']:,}\nconference paper {cnt['x1a_conf']:,}; out of scope {cnt['x1a_scope']:,}\nreview {cnt['x1a_rev']:,}; non-English {cnt['x1a_lang']:,}; no abstract {cnt['x1a_noabs']:,}")
arr(L+Wd,9.9,X2,9.9)
box(L,7.7,Wd,1.0,f"Passed stage 1a\nn = {cnt['pass1a']:,}")
arr(L+Wd/2,9.4,L+Wd/2,8.7)
box(X2,7.5,W2,1.4,f"Not reached before stopping rule\nn = {cnt['not_reached']:,}\n(seeded random order,\nperiod-stratified)")
arr(L+Wd,8.2,X2,8.2)
box(L,6.0,Wd,1.0,f"Abstracts read, stage 1b\nn = {cnt['read1b']:,}")
arr(L+Wd/2,7.7,L+Wd/2,7.0)
box(X2,5.8,W2,1.4,f"Excluded at stage 1b, n = {cnt['x1b']:,}\nout of scope {cnt['x1b_scope']}; benchmark only {cnt['x1b_bench']}\nML not central {cnt['x1b_noml']}; review {cnt['x1b_rev']}")
arr(L+Wd,6.5,X2,6.5)
box(L,4.3,Wd,1.0,f"Full texts assessed, stage 2\nn = {cnt['stage2']:,}")
arr(L+Wd/2,6.0,L+Wd/2,5.3)
box(X2,2.35,W2,3.2,f"Excluded at stage 2, n = {cnt['x2']:,}\nfull text not obtainable {cnt['x2_FT_NA']}\nno validation sample size {cnt['x2_NO_NVAL']}\nno overall accuracy in poolable form {cnt['x2_NO_OA']}\nambiguous unit or conflicting data {cnt['x2_AMBIG']}\nbenchmark scenes only {cnt['x2_BENCH']}\nML not central / non-English {cnt['x2_NOML']+cnt['x2_LANG']}")
arr(L+Wd,4.8,X2,4.8)
box(L,2.4,Wd,1.0,f"Studies included in the meta-analysis\nn = {cnt['included']}",'#DCEFE3',bold=True)
arr(L+Wd/2,4.3,L+Wd/2,3.4)
ax.text(L,1.6,f"Primary set: one estimate per article; {cnt['models']} model estimates extracted in total.",fontsize=8,va='top')
save(fig,'Fig1_PRISMA')
# ---- Fig 2 descriptives
P['period']=pd.cut(P.year,[1999,2009,2015,2019,2025],labels=['2000-09','2010-15','2016-19','2020-25'])
fig,axs=plt.subplots(1,2,figsize=(7.2,3.1),gridspec_kw={'width_ratios':[1,1.15]})
ct=P.groupby(['period','family'],observed=False).size().unstack(fill_value=0).reindex(columns=['Traditional ML','Deep learning','Hybrid/ensemble'])
bot=np.zeros(len(ct))
for f in ct.columns:
    axs[0].bar(ct.index.astype(str),ct[f],bottom=bot,color=C[f],label=f,width=0.65); bot+=ct[f].values
for i,t in enumerate(bot): axs[0].text(i,t+0.8,int(t),ha='center',fontsize=8)
axs[0].set_ylabel('Studies (n)'); axs[0].set_title('a  By publication period',loc='left',fontsize=9,fontweight='bold'); axs[0].legend(frameon=False,fontsize=7.5,loc='upper left')
rg=P.region.value_counts(); order=[r for r in rg.index]
axs[1].barh(order[::-1],[rg[r] for r in order[::-1]],color='#56B4E9')
for i,r in enumerate(order[::-1]): axs[1].text(rg[r]+0.8,i,f"{rg[r]}",va='center',fontsize=8)
axs[1].set_xlabel('Studies (n)'); axs[1].set_title('b  By world region of study area',loc='left',fontsize=9,fontweight='bold'); axs[1].set_xlim(0,max(rg)*1.15)
fig.tight_layout(); save(fig,'Fig2_evidence_base')
# ---- Fig 3 forest plot
Q=P.sort_values(['family','oa']).reset_index(drop=True)
fam_order=['Traditional ML','Deep learning','Hybrid/ensemble']
rows=[]; 
for f in fam_order:
    g=Q[Q.family==f]
    for _,r in g.iterrows(): rows.append(('s',r))
    rows.append(('d',f))
n=len(rows); fig,ax=plt.subplots(figsize=(7.2,0.062*n+1.2))
y=n; ypos=[]
lo_all=[];
for kind,r in rows:
    y-=1
    if kind=='s':
        se=np.sqrt(r.v); lo=expit(r.y-1.96*se)*100; hi=expit(r.y+1.96*se)*100
        ax.plot([lo,hi],[y,y],color=C[r.family],lw=0.7); ax.plot(r.oa,y,'s',ms=2.0,color=C[r.family])
    else:
        fr=R['family'][r]
        ax.fill([fr['lo'],fr['oa'],fr['hi'],fr['oa']],[y,y+1.2,y,y-1.2],color=C[r],zorder=3)
        ax.text(31,y,f"{r}: {fr['oa']:.1f}% ({fr['lo']:.1f}-{fr['hi']:.1f}), k = {fr['k']}",fontsize=6.5,va='center',fontweight='bold',color=C[r])
        y-=1.6
ax.axvline(R['primary']['oa'],color='#888',ls='--',lw=0.7)
ax.set_xlim(30,100.5); ax.set_ylim(y-1.2,n+0.5); ax.set_yticks([]); ax.spines['left'].set_visible(False)
ax.set_xlabel('Overall accuracy (%), 95% confidence interval from the binomial sample size')
ax.set_title(f"Overall pooled accuracy {R['primary']['oa']:.1f}% (95% CI {R['primary']['lo']:.1f}-{R['primary']['hi']:.1f}; 95% PI {R['primary']['pi_lo']:.1f}-{R['primary']['pi_hi']:.1f}); k = {R['primary']['k']}",fontsize=8.5,loc='left')
save(fig,'FigS1_forest')

# ---- Fig 3 caterpillar
Q=P.sort_values('oa').reset_index(drop=True)
fig,ax=plt.subplots(figsize=(7.2,3.7))
pr=R['primary']
ax.axhspan(pr['pi_lo'],pr['pi_hi'],color='#e9e9e9',zorder=0,lw=0)
ax.axhline(pr['oa'],color='#444',lw=0.9,zorder=1)
for i,r in Q.iterrows():
    se=np.sqrt(r.v); lo=expit(r.y-1.96*se)*100; hi=expit(r.y+1.96*se)*100
    ax.plot([i,i],[lo,hi],color=C[r.family],lw=0.8,alpha=0.7,zorder=2); ax.plot(i,r.oa,'o',ms=2.6,color=C[r.family],zorder=3)
ax.set_xlim(-2,len(Q)+1); ax.set_ylim(40,100.5); ax.set_xlabel('Studies, ranked by reported overall accuracy (n = 122)'); ax.set_ylabel('Overall accuracy (%)')
ax.text(2,pr['pi_hi']-1.0,f"95% prediction interval {pr['pi_lo']:.1f}-{pr['pi_hi']:.1f}%",fontsize=7.5,va='top',color='#555')
ax.text(len(Q)-1,pr['oa']-1.0,f"Pooled {pr['oa']:.1f}% (95% CI {pr['lo']:.1f}-{pr['hi']:.1f})",fontsize=7.5,ha='right',va='top')
import matplotlib.lines as mlines
ax.legend(handles=[mlines.Line2D([],[],marker='o',ls='',color=C[f],ms=4,label=f"{f} (k = {int((P.family==f).sum())})") for f in fam_order],frameon=False,fontsize=7.5,loc='lower right')
ax.set_xticks([])
save(fig,'Fig3_caterpillar')
# ---- Fig 4 validation design x family
vmap={'random_split':'Internal','random_kfold':'Internal','design_based':'Design-based','independent_site':'Independent','spatial_block':'Independent'}
P['vgr']=P.validation.map(vmap)
vorder=['Internal','Design-based','Independent']; vlab={'Internal':'Internal split\n(random split or k-fold)','Design-based':'Design-based\nreference sample','Independent':'Independent site\nor spatial block'}
fig,ax=plt.subplots(figsize=(7.2,3.6))
offs={'All':-0.25,'Traditional ML':0.0,'Deep learning':0.25}
for xi,v in enumerate(vorder):
    g=P[P.vgr==v]
    for key,off in offs.items():
        gg=g if key=='All' else g[g.family==key]
        if len(gg)<3: continue
        r=rma(gg.y.values,gg.v.values); b=expit(r['b'][0])*100; lo=expit(r['ci_lb'][0])*100; hi=expit(r['ci_ub'][0])*100
        col='#222' if key=='All' else C[key]
        ax.plot([xi+off]*2,[lo,hi],color=col,lw=1.4); ax.plot(xi+off,b,'D' if key=='All' else 'o',color=col,ms=5)
        ax.text(xi+off+0.035,b,f"k={len(gg)}",fontsize=7,va='center')
ax.set_xticks(range(3)); ax.set_xticklabels([vlab[v] for v in vorder],fontsize=8.5); ax.set_ylabel('Pooled overall accuracy (%)'); ax.set_ylim(60,100)
ax.legend(handles=[mlines.Line2D([],[],marker='D',ls='',color='#222',ms=5,label='All studies')]+[mlines.Line2D([],[],marker='o',ls='',color=C[f],ms=5,label=f) for f in fam_order[:2]],frameon=False,fontsize=7.5,loc='lower left',ncol=3)
save(fig,'Fig4_validation_family')
# ---- Fig 4 sensitivity
S=R['sensitivity']
items=[('Primary: logit, REML + Knapp-Hartung',R['primary']),('Logit, Wald CI (no KH)',R['primary_wald']),('Logit, DerSimonian-Laird',R['primary_DL']),('Freeman-Tukey double-arcsine',S['FT_double_arcsine']),('Binomial-normal GLMM',S['GLMM_binomial_normal']),('Raw proportion',S['raw_proportion']),
 ('Three-level, all models (cluster-robust)',S['three_level_article']),('Model rule: highest OA',S['selection_highest']),('Model rule: median OA',S['selection_median']),('Model rule: lowest OA',S['selection_lowest']),
 ('n_val capped at 10,000',S['cap_n_1e4']),(f"Stated n_val only, no data conflict (k = {S['stated_only_no_conflict']['k']})",S['stated_only_no_conflict']),('Strict stopping rule (rank <= 668)',S['strict_rank_le_668']),('Quality score >= 6',S['quality_ge6'])]
fig,ax=plt.subplots(figsize=(7.2,3.9))
for i,(lab,r) in enumerate(items[::-1]):
    ax.plot([r['lo'],r['hi']],[i,i],color='#0072B2',lw=1.4); ax.plot(r['oa'],i,'o',color='#0072B2',ms=4)
    ax.text(r['hi']+0.25,i,f"{r['oa']:.1f}",va='center',fontsize=7.5)
ax.set_yticks(range(len(items))); ax.set_yticklabels([l for l,_ in items[::-1]],fontsize=8); ax.axvline(R['primary']['oa'],color='#999',ls='--',lw=0.7)
ax.set_xlabel('Pooled overall accuracy (%)'); lo=min(r['lo'] for _,r in items); hi=max(r['hi'] for _,r in items); ax.set_xlim(lo-0.5,hi+1.6)
save(fig,'Fig6_sensitivity')
# ---- Fig 5 meta-regression + paired
mv=R['metareg']['multivariable']['coef']; names=[k for k in mv if k!='Intercept']
fig,axs=plt.subplots(1,2,figsize=(7.2,3.2),gridspec_kw={'width_ratios':[1.5,1]})
ax=axs[0]
for i,nm in enumerate(names[::-1]):
    b,se,lo,hi,p=mv[nm]; ax.plot([np.exp(lo),np.exp(hi)],[i,i],color='#444',lw=1.2); ax.plot(np.exp(b),i,'o',color='#D55E00' if p<0.05 else '#444',ms=4)
ax.axvline(1,color='#999',lw=0.8); ax.set_xscale('log'); ax.set_xticks([0.25,0.5,1,2,4]); ax.set_xticklabels(['0.25','0.5','1','2','4']); ax.minorticks_off(); ax.set_xlim(0.2,5); ax.set_yticks(range(len(names))); ax.set_yticklabels(names[::-1],fontsize=7.5)
ax.set_xlabel('Odds ratio of correct classification\n(multivariable meta-regression)',fontsize=8); ax.set_title('a',loc='left',fontweight='bold',fontsize=9)
pcs=pd.read_csv('analysis/paired_comparisons.csv'); ax=axs[1]
g=pcs[pcs.contrast=='DL_vs_ML'].copy(); g['d']=g.oa1-g.oa2; g=g.sort_values('d').reset_index(drop=True)
ax.barh(range(len(g)),g.d,color=np.where(g.d>0,'#D55E00','#0072B2'),height=0.6); ax.axvline(0,color='#444',lw=0.8)
pdv=R['paired']['DL_vs_ML']; ax.axvspan(pdv['lo'],pdv['hi'],color='#bbb',alpha=0.4,lw=0); ax.axvline(pdv['diff'],color='#222',ls='--',lw=0.9)
ax.set_yticks(range(len(g))); ax.set_yticklabels(g.article_id,fontsize=7); ax.set_xlabel('Deep learning minus traditional ML\n(percentage points, same test data)',fontsize=8); ax.set_title('b',loc='left',fontweight='bold',fontsize=9)
fig.tight_layout(); save(fig,'Fig5_moderators_paired')
# ---- Fig 6 funnel
fig,ax=plt.subplots(figsize=(4.6,4.2)); se=np.sqrt(P.v)
for f in fam_order:
    g=P[P.family==f]; ax.scatter(g.y,np.sqrt(g.v),s=14,color=C[f],label=f,alpha=0.85,edgecolor='none')
mu=R['primary']['logit']; tau2=R['primary']['tau2']
ses=np.logspace(np.log10(se.min()*0.8),np.log10(se.max()*1.1),100)
ax.plot([mu]*2,[ses.min(),ses.max()],color='#444',lw=0.8)
ax.plot(mu-1.96*np.sqrt(ses**2),ses,color='#888',ls='--',lw=0.7); ax.plot(mu+1.96*np.sqrt(ses**2),ses,color='#888',ls='--',lw=0.7)
ax.set_yscale('log'); ax.invert_yaxis(); ax.set_ylabel('Standard error of logit(OA) (log scale)'); 
ticks=[0.5,1,2,3,4,5,6]; ax.set_xticks([np.log(p/(1-p)) for p in [0.5,0.7,0.85,0.95,0.99]]); ax.set_xticklabels(['50','70','85','95','99']); ax.set_xlabel('Overall accuracy (%)'); ax.legend(frameon=False,fontsize=7.5,loc='upper left')
eg=R['pubbias']['egger']; ax.set_title(f"Egger p = {eg['p']:.2f}; Peters p = {R['pubbias']['peters']['p']:.2f}",fontsize=8,loc='left')
save(fig,'FigS2_funnel')
print('figs ok')
