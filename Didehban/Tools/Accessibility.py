"""Optional axe-core browser review on an explicitly selected public website."""
from pathlib import Path
import argparse,hashlib,ipaddress,json,socket,re
from urllib.parse import urlsplit
HERE=Path(__file__).resolve().parent

def analyze(url,output):
    parsed=urlsplit(url)
    if parsed.scheme!="https" or not parsed.hostname or parsed.netloc!=parsed.hostname or parsed.query or parsed.fragment:
        raise ValueError("use a public HTTPS page without private query parameters")
    if any(not ipaddress.ip_address(x[4][0]).is_global for x in socket.getaddrinfo(parsed.hostname,443,0,socket.SOCK_STREAM)):
        raise ValueError("nonpublic address")
    if re.search(r"/(?:wp-admin|wp-login\.php|checkout|my-account|admin|login)(?:/|$)",parsed.path,re.I):
        raise ValueError("private or sensitive page")
    path=Path(output).resolve()
    if path.exists():raise FileExistsError(path)
    axe=HERE/"axe-core/axe.min.js"
    provenance=json.loads((axe.parent/"provenance.json").read_text("utf8"))
    if hashlib.sha256(axe.read_bytes()).hexdigest()!=provenance["sha256"]:raise ValueError("axe integrity")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        raise RuntimeError("Optional browser check requires an authorized local Python Playwright environment and Chrome.") from e
    records=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True,args=["--disable-background-networking"])
        try:
            page=browser.new_page(viewport={"width":360,"height":920},service_workers="block",bypass_csp=True)
            def route(r):
                u=urlsplit(r.request.url)
                if r.request.method in ("GET","HEAD") and u.scheme=="https" and u.hostname in (parsed.hostname,"fonts.gstatic.com","fonts.googleapis.com"):
                    return r.continue_()
                return r.abort()
            page.route("**/*",route)
            response=page.goto(url,wait_until="domcontentloaded",timeout=30000)
            if not response or response.status!=200 or urlsplit(page.url).hostname!=parsed.hostname:raise ValueError("unexpected page")
            page.add_script_tag(path=str(axe))
            for width in (360,1440):
                page.set_viewport_size({"width":width,"height":920})
                for theme in ("light","dark"):
                    page.emulate_media(color_scheme=theme)
                    page.evaluate("(x)=>{document.documentElement.setAttribute('data-mytel-theme',x);document.documentElement.setAttribute('data-theme',x)}",theme)
                    page.wait_for_timeout(200)
                    result=page.evaluate("""async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']},resultTypes:['violations','incomplete'],iframes:false})""")
                    records.append({"width":width,"theme":theme,"violations":[{"rule":v["id"],"impact":v["impact"],"count":len(v["nodes"]),"targets":[n["target"] for n in v["nodes"][:8]]}for v in result["violations"]],"incomplete":[{"rule":v["id"],"count":len(v["nodes"])}for v in result["incomplete"]]})
        finally:browser.close()
    receipt={"tool":"axe-core","version":provenance["version"],"url":url,"results":records,"needsHumanReview":True,"externalWrites":0}
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x",encoding="utf8")as f:json.dump(receipt,f,ensure_ascii=False,indent=2)
    return receipt
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--url",required=True);p.add_argument("--output",required=True)
    a=p.parse_args()
    print(json.dumps(analyze(a.url,a.output),ensure_ascii=False))

