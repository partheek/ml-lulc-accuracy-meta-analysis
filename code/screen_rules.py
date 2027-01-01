# Stage 1a rules S1a-v2 (protocol amendments A1, A2). v1 kept in screen_rules_v1.py.
import re, json, csv, random, collections, sys
REVIEW_T=re.compile(r"\b(systematic(ally)? (literature )?review|literature review|scoping review|meta-?analys[ie]s|bibliometric|scientometric|state[- ]of[- ]the[- ]art review|comprehensive review|critical review|overview of|a review|review of|reviewing|survey of|research progress|research trends)\b",re.I)
REVIEW_A=re.compile(r"\b(this (systematic )?(literature )?review|this paper reviews|we review(ed)?|systematic (literature )?review|prisma (statement|guidelines?|checklist|flow|2020|protocol)|scoping review|bibliometric (analysis|review)|meta-?analys[ie]s of)\b",re.I)
CONF_OK=re.compile(r"proceedings on engineering sciences",re.I)
CONF_J=re.compile(r"(international archives of the photogrammetry|isprs annals|proceedings|conference|symposium|workshop|iop conf|e3s web of conferences|matec web)",re.I)
LAND_CORE=re.compile(r"(land[- ]?(use|cover|usage)|lulc|lucc|landcover|land[- ]use/land[- ]cover|land change|urban (growth|expansion|sprawl))",re.I)
LAND=r"(land[- ]?(use|cover|usage)|lulc|lucc|landcover|land change|urban (growth|expansion|sprawl|land|area|form|function|extent)|built[- ]?up|impervious|crop[- ]?(type|land|map)|cropping|vegetation|forest|plantation|wetland|irrigated|paddy|settlement|thematic|land surface|agricultur\w*|cultivat\w*|water bod\w*|surface water|mangrove|rangeland|grassland)"
TASK=r"(classif|map|chang|predict|simulat|forecast|monitor|detect|dynamic|transition|pattern|segment|scenario|project|identif|extract|recogni|delineat)"
SCOPE=re.compile(LAND+r".{0,100}"+TASK+"|"+TASK+r".{0,100}"+LAND,re.I|re.S)
OFFTOPIC=re.compile(r"(landslide|flood|groundwater|soil (organic|moisture|salinity|ph|carbon|cd|nitrogen|temperature|enzyme)|biomass|yield|evapotranspiration|runoff|radon|wildfire|fire (occurrence|risk)|permafrost|susceptibility|species distribution|habitat suitab|air quality|pm2\.5|drought|erosion|subsidence|antimicrobial|tick|real estate|poverty|visual question|scene classification|remote sensing image scene|rainfall|streamflow|hydrolog|geolog|mineral|prospectiv|radiation|wind|solar|energy|carbon (stock|flux)|aboveground)",re.I)
STOP=set("the of and in to a is for with on that by this as are from was were be an at or which using used based can has have it its we our their these not".split())
def english(t):
    w=re.findall(r"[a-zA-Z']+",t.lower())
    return len(w)>=20 and sum(x in STOP for x in w)/len(w)>=0.20
def decide(r):
    t=re.sub(r"<[^>]+>"," ",r.get("title") or ""); a=re.sub(r"<[^>]+>"," ",r.get("abstract") or "")
    y=r.get("year")
    if y is None or y<2000 or y>2025: return "exclude","EX_DATE"
    if not a.strip(): return "exclude","EX_NOABS"
    if CONF_J.search(r.get("journal") or "") and not CONF_OK.search(r.get("journal") or ""): return "exclude","EX_CONF"
    if not english(t+" "+a): return "exclude","EX_LANG"
    if REVIEW_T.search(t) or REVIEW_A.search(a): return "exclude","EX_REVIEW"
    kw=" ; ".join(r.get("keywords") or [])
    if not LAND_CORE.search(t) and OFFTOPIC.search(t): return "exclude","EX_OFFTOPIC"
    if not SCOPE.search(t+" . "+a+" . "+kw): return "exclude","EX_SCOPE"
    return "pass","" 
if __name__=="__main__":
    recs=json.load(open("search/merged_records.json")); rows=[]
    for r in recs:
        d,c=decide(r)
        rows.append({"record_id":r["record_id"],"database":"+".join([r["source"]]+r.get("also_in",[])),"title":r["title"],"year":r["year"],"doi":r["doi"],
            "stage":"1a","reviewer1":"Claude (rule set S1a-v2)","reviewer2":"","final_decision":d,"exclusion_reason":c,"notes":""})
    w=csv.DictWriter(open("screening_log_stage1a.csv","w",newline="",encoding="utf8"),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    cnt=collections.Counter((x["final_decision"],x["exclusion_reason"]) for x in rows)
    print(json.dumps({f"{k[0]}:{k[1]}":v for k,v in cnt.items()},indent=1))
    # precision-check sample: 100 random excluded records (seed 20261029), written for hand reading
    ex=[x for x in rows if x["final_decision"]=="exclude" and x["exclusion_reason"] in ("EX_REVIEW","EX_SCOPE","EX_OFFTOPIC")]
    random.Random(20261030).shuffle(ex); json.dump([x["record_id"] for x in ex[:100]],open("precision_sample_ids_v2.json","w"))
