"""使用既有 GCM 授權發佈指定 Repo Release；Token 只留記憶體，不輸出。"""
import argparse
import hashlib
import http.client
import json
import os
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO="Yang20040522/tkuim_project"
TAG="delivery-2026.12.17"
API="https://api.github.com"

def token():
    env=os.environ.copy();env.update(GIT_TERMINAL_PROMPT="0",GCM_INTERACTIVE="Never")
    run=subprocess.run(["git","credential","fill"],input="protocol=https\nhost=github.com\n\n",
                       capture_output=True,text=True,env=env)
    data=dict(line.split("=",1) for line in run.stdout.splitlines() if "=" in line)
    if run.returncode or not data.get("password"):raise RuntimeError("GitHub credential helper unavailable")
    return data["password"]

def request(secret,method,path,body=None):
    headers={"Authorization":"Bearer "+secret,"Accept":"application/vnd.github+json",
             "X-GitHub-Api-Version":"2022-11-28","User-Agent":"RehabAssist-Delivery"}
    payload=None if body is None else json.dumps(body,ensure_ascii=False).encode()
    if payload is not None:headers["Content-Type"]="application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(API+path,data=payload,headers=headers,method=method),timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code==404:return None
        raise RuntimeError("GitHub API HTTP "+str(error.code)) from None

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()

def upload(secret,release_id,path):
    connection=http.client.HTTPSConnection("uploads.github.com",timeout=300)
    route="/repos/"+REPO+"/releases/"+str(release_id)+"/assets?"+urllib.parse.urlencode({"name":path.name})
    connection.putrequest("POST",route)
    connection.putheader("Authorization","Bearer "+secret)
    connection.putheader("User-Agent","RehabAssist-Delivery")
    connection.putheader("Accept","application/vnd.github+json")
    connection.putheader("Content-Type","application/octet-stream")
    connection.putheader("Content-Length",str(path.stat().st_size))
    connection.endheaders()
    sent=0;last=time.monotonic()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            connection.send(chunk);sent+=len(chunk)
            if time.monotonic()-last>20:
                print(path.name+": "+str(sent)+" / "+str(path.stat().st_size),flush=True);last=time.monotonic()
    response=connection.getresponse()
    if response.status!=201:
        connection.close();raise RuntimeError("Upload "+path.name+" HTTP "+str(response.status))
    result=json.loads(response.read());connection.close()
    if result["size"]!=path.stat().st_size:raise RuntimeError("Remote size mismatch")
    if result.get("digest") and result["digest"]!="sha256:"+digest(path):raise RuntimeError("Remote SHA256 mismatch")
    print("Uploaded: "+path.name,flush=True)
    return result

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--draft-only",action="store_true")
    args=cli.parse_args()
    root=Path(__file__).resolve().parents[1];out=root/"release"
    secret=token()
    current=request(secret,"GET","/repos/"+REPO+"/releases/tags/"+TAG)
    if current and not current["draft"]:raise RuntimeError("Release already public; refusing overwrite")
    target=subprocess.check_output(["git","rev-parse","HEAD"],text=True,cwd=root).strip()
    notes=(root/"docs/DELIVERY_RELEASE_NOTES.md").read_text(encoding="utf-8")
    body={"tag_name":TAG,"target_commitish":target,"name":"RehabAssist 專題交付候選版 2026.12.17",
          "body":notes,"draft":True,"prerelease":True}
    release=request(secret,"PATCH" if current else "POST",
                    "/repos/"+REPO+"/releases"+("/"+str(current["id"]) if current else ""),body)
    print("Draft release prepared: "+str(release["id"]),flush=True)
    if not args.draft_only:
        manifest=json.loads((out/"release-manifest.json").read_text(encoding="utf-8"))
        if manifest["sourceCommits"]["mobile"]!=target:raise RuntimeError("Package/HEAD mismatch; rebuild package")
        names=[x["name"] for x in manifest["artifacts"]]+["release-manifest.json","SHA256SUMS.txt"]
        existing={a["name"]:a for a in release["assets"]}
        for name in names:
            path=out/name
            if not path.is_file():raise FileNotFoundError(name)
            if name in existing:
                prior=existing[name]
                if prior["size"]!=path.stat().st_size or prior.get("digest")!="sha256:"+digest(path):
                    raise RuntimeError("Existing asset differs; refusing deletion/overwrite: "+name)
                print("Verified existing asset: "+name,flush=True)
            else:upload(secret,release["id"],path)
        published=request(secret,"PATCH","/repos/"+REPO+"/releases/"+str(release["id"]),{"draft":False})
        actual=request(secret,"GET","/repos/"+REPO+"/releases/"+str(release["id"]))
        if actual["draft"] or set(a["name"] for a in actual["assets"])!=set(names):raise RuntimeError("Published asset list mismatch")
        receipt={"url":actual["html_url"],"tag":actual["tag_name"],"target":target,"prerelease":actual["prerelease"],
                 "assets":[{"name":a["name"],"bytes":a["size"],"sha256":a.get("digest"),
                            "url":a["browser_download_url"]} for a in actual["assets"]]}
        (out/"publication-receipt.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(receipt,ensure_ascii=False,indent=2),flush=True)
