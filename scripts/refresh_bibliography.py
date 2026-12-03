"""Refresh the static bibliography. Never replace a successful snapshot after a failed fetch."""
import html, json, re, unicodedata
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode, quote
ROOT=Path(__file__).resolve().parents[1]
def fetch(url):
    with urlopen(Request(url, headers={"Accept":"application/json","User-Agent":"AcademicBibliography/1.0"}),timeout=45) as r:
        return json.load(r)
def first(v):
    return v[0] if isinstance(v,list) and v else (v if isinstance(v,str) else "")
def doi(v):
    return re.sub(r"^https?://(?:dx\.)?doi\.org/","",str(v or ""),flags=re.I).strip().lower()
def title_key(v):
    return "".join(c for c in unicodedata.normalize("NFKD",v.casefold()) if c.isalnum())
def hal_records():
    out=[]; start=0
    while True:
        params={"q":"authIdHal_s:johann-bourcier","rows":100,"start":start,"wt":"json","sort":"docid asc","fl":"title_s,authFullName_s,producedDateY_i,uri_s,doiId_s,journalTitle_s,conferenceTitle_s,docType_s"}
        response=fetch("https://api.hal.science/search/?"+urlencode(params))["response"]
        docs=response["docs"]
        for d in docs:
            t=first(d.get("title_s"))
            if t:
                out.append({"title":t,"authors":d.get("authFullName_s",[]),"year":d.get("producedDateY_i"),"venue":first(d.get("journalTitle_s")) or first(d.get("conferenceTitle_s")),"doi":doi(first(d.get("doiId_s"))),"hal":first(d.get("uri_s")),"source":"HAL"})
        start+=len(docs)
        if start>=response["numFound"]: break
        if not docs: raise RuntimeError("Incomplete HAL response")
    if not out: raise RuntimeError("Empty HAL response")
    return out
def orcid_records():
    out=[]
    data=fetch("https://pub.orcid.org/v3.0/0000-0003-2947-9150/works")
    for group in data["group"]:
        for w in group["work-summary"][:1]:
            t=w["title"]["title"]["value"]
            date=w.get("publication-date") or {}
            ids=(w.get("external-ids") or {}).get("external-id",[])
            d=next((doi(x.get("external-id-value")) for x in ids if x.get("external-id-type")=="doi" and x.get("external-id-relationship")=="self"),"")
            out.append({"title":t,"authors":[],"year":(date.get("year") or {}).get("value"),"venue":(w.get("journal-title") or {}).get("value",""),"doi":d,"hal":"","source":"ORCID"})
    if not out: raise RuntimeError("Empty ORCID response")
    return out
def merge(records):
    out=[]; seen_doi=set(); seen_title=set()
    for r in records:
        d=doi(r.get("doi")); t=title_key(r["title"])
        if (d and d in seen_doi) or t in seen_title: continue
        if d: seen_doi.add(d)
        seen_title.add(t); out.append(r)
    return sorted(out,key=lambda r:(int(r.get("year") or 0),r["title"].casefold()),reverse=True)
def render(records):
    esc=lambda v:html.escape(str(v or ""),quote=True)
    parts=['<div class="entries">']
    for r in records:
        links=[]
        if r.get("hal","").startswith("https://"): links.append('<a href="'+esc(r["hal"])+'">HAL</a>')
        if r.get("doi"): links.append('<a href="https://doi.org/'+esc(quote(r["doi"],safe="/()"))+'">DOI</a>')
        if not links and r.get("source")=="ORCID": links.append('<a href="https://orcid.org/0000-0003-2947-9150">ORCID</a>')
        meta=" · ".join(str(x) for x in [r.get("venue"),r.get("year")] if x)
        parts.append('<article><h3>'+esc(r["title"])+'</h3><p>'+esc(", ".join(r.get("authors",[])))+'</p><p class="meta">'+esc(meta)+'</p><p>'+" · ".join(links)+'</p></article>')
    return "".join(parts)+"</div>"
def main():
    records=merge(hal_records()+orcid_records())
    path=ROOT/"publications/index.html"
    start="<!-- GENERATED_BIBLIOGRAPHY_START -->"; end="<!-- GENERATED_BIBLIOGRAPHY_END -->"
    current=path.read_text()
    if current.count(start)!=1 or current.count(end)!=1: raise RuntimeError("Missing or repeated markers")
    updated=current.split(start)[0]+start+render(records)+end+current.split(end)[1]
    snapshot=ROOT/"data/bibliography.json"
    snapshot.write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n")
    path.write_text(updated)
if __name__=="__main__": main()
