import json,csv,collections,re
import numpy as np
recs={r["record_id"]:r for r in json.load(open("search/merged_records.json"))}
order=json.load(open("stage1b_order.json")); rank={o['record_id']:o['rank'] for o in order}
dec={int(r[0]):(r[1],r[3]) for r in list(csv.reader(open('stage1b_decisions.csv')))[1:]}
last={}
for l in open('extract/papers.jsonl'):
    l=l.strip()
    if l:
        j=json.loads(l); last[j['record_id']]=j
rescr=json.load(open('rescreen_result.json')); rs_ranks=set(json.load(open('rescreen_ranks.json')))
rs_dis={d[0] for d in rescr['disagreements']}
# ---- screening log
s1a={r['record_id']:r for r in csv.DictReader(open('screening_log_stage1a.csv'))}
code_text={'EX_OFFTOPIC':'scope rule S1a-v2 (no LULC modelling target in title/abstract/keywords)','EX_CONF':'conference paper','EX_SCOPE':'out of scope (negative title filter)','EX_REVIEW':'review/meta-analysis/bibliometric','EX_LANG':'non-English','EX_NOABS':'no abstract'}
ex_text={'EX_FT_NA':'full text not obtainable','EX_NO_NVAL':'OA reported without validation sample size','EX_NO_OA':'no overall accuracy in poolable form','EX_AMBIG':'ambiguous unit or conflicting reporting','EX_BENCH':'benchmark scene dataset, no study area','EX_LANG':'non-English','EX_NOML':'ML not central'}
x1b={'X_SCOPE':'out of scope at abstract screening','X_BENCH':'benchmark dataset only','X_REVIEW':'review/meta-analysis','X_NOML':'ML not central'}
rows=[]; cnt=collections.Counter()
for rid,r in s1a.items():
    row=dict(r); row['reviewer1']='Claude (AI assistant)'; row['reviewer2']=''
    if r['final_decision']!='pass':
        row['stage']='1a'; row['final_decision']='excluded'; row['exclusion_reason']=r['exclusion_reason']; row['notes']=code_text.get(r['exclusion_reason'],'')
        cnt['1a_excl']+=1
    else:
        k=rank.get(rid)
        if k is None or k>675:
            row['stage']='1a'; row['final_decision']='not reached'; row['exclusion_reason']='NOT_REACHED'; row['notes']='passed stage 1a; not reached before the stopping rule (A1, A4); stage-1b rank %s'%k
            cnt['not_reached']+=1
        else:
            d,c=dec[k]
            note='stage-1b rank %d'%k
            if k in rs_ranks: note+='; blind re-screen: %s'%('disagreed' if k in rs_dis else 'agreed')
            if c!='INC':
                row['stage']='1b'; row['final_decision']='excluded'; row['exclusion_reason']=c; row['notes']=note+'; '+x1b.get(c,'')
                cnt['1b_excl']+=1
            else:
                j=last[rid]; row['stage']='2'
                if j['status']=='POOLABLE':
                    row['final_decision']='included'; row['exclusion_reason']=''; row['notes']=note+'; poolable'
                    cnt['included']+=1
                else:
                    row['final_decision']='excluded'; row['exclusion_reason']=j['status']; row['notes']=note+'; '+ex_text.get(j['status'],'')+(': '+j.get('note','') if j.get('note') else '')
                    cnt['2_excl_'+j['status']]+=1
    rows.append(row)
cols=['record_id','database','title','year','doi','stage','reviewer1','reviewer2','final_decision','exclusion_reason','notes']
with open('analysis/screening_log.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); [w.writerow({c:r.get(c,'') for c in cols}) for r in rows]
print(dict(cnt))
# ---- extraction
pool=sorted([(rank[r],r) for r,j in last.items() if j['status']=='POOLABLE'])
rng=np.random.default_rng(20261029)
em=[]; paired=[]; qs=[]
for sid,(k,rid) in enumerate(pool,1):
    j=last[rid]; models=j['models']
    cand=[i for i,m in enumerate(models) if not m.get('paired_only')]
    prim=[i for i in cand if models[i]['is_primary']==1]
    if prim: sel=prim[0]; how='designated'
    else: sel=int(rng.choice(cand)); how='seeded_draw'
    for i,m in enumerate(models):
        if m.get('n_correct') is None: m['n_correct']=int(round(m['oa']/100*m['n_val']))
        fam=m['family']
        em.append(dict(study_id=sid,article_id=rid,dataset_id=j['dataset_id'],model_label=m['label'],oa=m['oa'],n_val=m['n_val'],n_correct=m['n_correct'],family=fam,is_primary=m['is_primary'],
          stream='A',validation=j['validation'],quality=j['quality'],n_classes=j.get('n_classes') or '',area_km2='',horizon_years='',fusion=j.get('fusion') if j.get('fusion') is not None else '',
          resolution=j.get('resolution') or '',architecture='ensemble_hybrid' if fam=='Hybrid/ensemble' else 'single',n_sources=j.get('n_sources') or '',transfer_learning='',domain_adaptation='',ml_ca_coupling='',
          region=j.get('region') or 'Unspecified',year=j['year'],source_note=(j.get('route','')+'; '+j.get('quote_nval','')[:160]).strip('; '),
          selected_primary=int(i==sel),selection_rule=how if i==sel else '',n_val_basis=j['n_val_basis'].split(' ')[0].strip('(').rstrip(),data_conflict=int(bool(j.get('data_conflict'))),paired_only=int(bool(m.get('paired_only'))),stage1b_rank=k))
    # paired contrasts
    byn=collections.defaultdict(lambda: collections.defaultdict(list))
    for m in models: byn[m['n_val']][m['family']].append(m['oa'])
    for n,fm in byn.items():
        fam={f:float(np.mean(v)) for f,v in fm.items()}
        for name,(a,b) in {'DL_vs_ML':('Deep learning','Traditional ML'),'Hyb_vs_ML':('Hybrid/ensemble','Traditional ML'),'Hyb_vs_DL':('Hybrid/ensemble','Deep learning')}.items():
            if a in fam and b in fam:
                paired.append(dict(study_id=sid,article_id=rid,dataset_id=j['dataset_id'],contrast=name,oa1=round(fam[a],3),oa2=round(fam[b],3),n_val=n,k1=len(fm[a]),k2=len(fm[b])))
    qs.append(dict(study_id=sid,article_id=rid,q1_population='',q2_ml_method='',q3_validation='',q4_multiple_metrics='',q5_sample_size='',q6_class_imbalance='',q7_feature_selection='',q8_baselines='',q9_limitations='',q10_data_availability='',total=j['quality']))
def wr(fn,rows):
    with open(fn,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
wr('analysis/extraction_models.csv',em); wr('analysis/paired_comparisons.csv',paired); wr('analysis/quality_scores.csv',qs)
print(len(pool),'studies',len(em),'model rows',len(paired),'paired rows',collections.Counter(p['contrast'] for p in paired))
