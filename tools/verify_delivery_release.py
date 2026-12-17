"""匿名讀取公開 Release；以 GitHub digest/長度與小範圍下載核對附件。"""
import hashlib
import json
import urllib.request

REPO="Yang20040522/tkuim_project"
TAG="delivery-2026.12.17"

def read(url,limit=1024*1024):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"RehabAssist-Delivery"}),timeout=60) as r:
        data=r.read(limit+1)
        if len(data)>limit:raise ValueError("Metadata unexpectedly large")
        return data

if __name__=="__main__":
    release=json.loads(read("https://api.github.com/repos/"+REPO+"/releases/tags/"+TAG))
    if release["draft"]:raise ValueError("Release still draft")
    assets={a["name"]:a for a in release["assets"]}
    manifest_bytes=read(assets["release-manifest.json"]["browser_download_url"])
    manifest=json.loads(manifest_bytes)
    expected={a["name"]:a for a in manifest["artifacts"]}
    expected["release-manifest.json"]={"bytes":len(manifest_bytes),"sha256":hashlib.sha256(manifest_bytes).hexdigest()}
    sums=read(assets["SHA256SUMS.txt"]["browser_download_url"])
    expected["SHA256SUMS.txt"]={"bytes":len(sums),"sha256":hashlib.sha256(sums).hexdigest()}
    if set(assets)!=set(expected):raise ValueError("Asset names mismatch")
    results=[]
    for name,item in expected.items():
        remote=assets[name]
        if remote["size"]!=item["bytes"] or remote.get("digest")!="sha256:"+item["sha256"]:
            raise ValueError("Remote size/hash mismatch: "+name)
        req=urllib.request.Request(remote["browser_download_url"],headers={
            "User-Agent":"RehabAssist-Delivery","Range":"bytes=0-3"})
        with urllib.request.urlopen(req,timeout=60) as r:
            first=r.read(4)
            if len(first)!=4:raise ValueError("Public download unavailable: "+name)
            length=r.headers.get("Content-Range","").split("/")[-1] if r.status==206 else r.headers.get("Content-Length")
            if length and int(length)!=item["bytes"]:raise ValueError("Public length mismatch: "+name)
        results.append({"name":name,"bytes":item["bytes"],"sha256":item["sha256"],"publicDownload":"PASS"})
    print(json.dumps({"status":"PASS","release":release["html_url"],"tag":TAG,"prerelease":release["prerelease"],
        "sourceCommits":manifest["sourceCommits"],"assets":results,
        "scope":"Anonymous 4-byte range download + GitHub SHA256/size; not a second complete multi-GB download"},
        ensure_ascii=False,indent=2))
