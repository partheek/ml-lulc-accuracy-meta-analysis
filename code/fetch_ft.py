# Full-text retrieval by script. Order: (1) Europe PMC full-text XML if the DOI maps to a PMCID; (2) publisher HTML via
# DOI for publishers reachable from this workspace with an honest user agent (not MDPI / Elsevier / IEEE / T&F: those
# are handled with the web-fetch tool). Output: fulltext/<record_id>.txt (tables kept as ' | ' rows) + fulltext/status.json
import json, re, sys, os, html, time, urllib.request, urllib.parse
UA={"User-Agent":"ms-meta-analysis-research/1.0 (academic; systematic review of public open-access articles)"}
recs={r["record_id"]:r for r in json.load(open("search/merged_records.json"))}
ST="fulltext/status.json"; status=json.load(open(ST)) if os.path.exists(ST) else {}
def get(url,tries=2,accept=None):
    h=dict(UA); 
    if accept: h["Accept"]=accept
    last=None
    for i in range(tries):
        try:
            resp=urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=60); return resp.read(), resp.geturl()
        except Exception as e: last=e; time.sleep(1.5)
    raise last
def html_to_text(b):
    t=b.decode("utf8","ignore")
    t=re.sub(r"(?is)<(script|style|noscript|svg|nav|footer|header)[^>]*>.*?</\1>"," ",t)
    t=re.sub(r"(?i)</(td|th)>"," | ",t); t=re.sub(r"(?i)</(tr|p|div|li|h[1-6]|caption|figcaption|section|table)>","\n",t); t=re.sub(r"(?i)<br\s*/?>","\n",t)
    t=re.sub(r"<[^>]+>","",t); t=html.unescape(t)
    t=re.sub(r"[ \t\r\f\v]+"," ",t); t=re.sub(r"\n\s*\n+","\n",t); return t.strip()
def pmcid_for(doi):
    try:
        b,_=get("https://www.ebi.ac.uk/europepmc/webservices/rest/search?query="+urllib.parse.quote(f'DOI:"{doi}"')+"&format=json&resultType=lite")
        res=json.loads(b).get("resultList",{}).get("result",[])
        for x in res:
            if x.get("pmcid") and x.get("isOpenAccess")=="Y": return x["pmcid"]
    except Exception: pass
    return None
SKIP=("mdpi.com","sciencedirect.com","ieeexplore.ieee.org","tandfonline.com","onlinelibrary.wiley.com","elsevier.com")
def do(k):
    r=recs[k]; doi=r.get("doi") or ""; out=f"fulltext/{k}.txt"
    if os.path.exists(out) and os.path.getsize(out)>5000: return "cached:"+status.get(k,{}).get("route","?")
    pm=r.get("pmcid") or (pmcid_for(doi) if doi else None)
    if pm:
        try:
            b,_=get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pm}/fullTextXML"); t=html_to_text(b)
            if len(t)>5000: open(out,"w").write(t); status[k]={"route":"EuropePMC","id":pm,"chars":len(t)}; return f"ok EuropePMC {pm} {len(t)}"
        except Exception as e: pass
    links=[l for l in (r.get("links") or []) if l]
    host=urllib.parse.urlparse(links[0]).netloc.lower() if links else ""
    BLOCKED=("sciencedirect.com","tandfonline.com","ieeexplore.ieee.org","hindawi.com")
    if any(s in host for s in BLOCKED) or doi.startswith(("10.1016","10.1109","10.1080","10.1155")):
        status[k]={"route":"FT_NA_HOST","url":links[0] if links else "https://doi.org/"+doi,"note":"host failed in test fetches (ScienceDirect x6, Taylor & Francis x3, IEEE x1, Hindawi x1)"}; return "FT_NA_HOST"
    if any(s in host for s in SKIP) or doi.startswith("10.3390"):
        status[k]={"route":"WEBFETCH","url":links[0] if links else "https://doi.org/"+doi}; return "needs-webfetch "+status[k]["url"]
    url="https://doi.org/"+doi if doi else (links[0] if links else None)
    if not url: status[k]={"route":"NONE"}; return "no-url"
    try:
        b,final=get(url,accept="text/html"); t=html_to_text(b)
        if len(t)>8000 and not re.search(r"(?i)access denied|are you a robot|captcha",t[:3000]): open(out,"w").write(t); status[k]={"route":"publisher-html","url":final,"chars":len(t)}; return f"ok html {urllib.parse.urlparse(final).netloc} {len(t)}"
        status[k]={"route":"WEBFETCH","url":final,"note":"short/blocked html"}; return "needs-webfetch(short) "+final
    except Exception as e:
        status[k]={"route":"WEBFETCH","url":url,"note":str(e)[:60]}; return "needs-webfetch(err) "+url
if __name__=="__main__":
    os.makedirs("fulltext",exist_ok=True)
    for k in sys.argv[1:]:
        print(k,do(k),flush=True)
    json.dump(status,open(ST,"w"),indent=0)
