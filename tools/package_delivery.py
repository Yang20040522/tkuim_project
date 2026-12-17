"""以明確白名單建立交付附件；不打包工作樹私有資料或測試輸出。"""
import argparse
import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

def sha(path):
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            digest.update(chunk)
    return digest.hexdigest()

def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],text=True).strip()

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--backend-root",type=Path,required=True)
    cli.add_argument("--tv-root",type=Path,required=True)
    args=cli.parse_args()
    root=Path(__file__).resolve().parents[1]
    out=root/"release";out.mkdir(exist_ok=True)
    backend=args.backend_root.resolve();tv=args.tv_root.resolve()
    commits={"mobile":git(root,"rev-parse","HEAD"),"tv":git(tv,"rev-parse","HEAD"),"backend":git(backend,"rev-parse","HEAD")}
    binaries=[
        (root/"build/app/outputs/flutter-apk/app-release.apk","rehabassist-mobile.apk"),
        (tv/"build/app/outputs/flutter-apk/app-release.apk","rehabassist-tv.apk"),
        (backend/"target/trainingsystem-0.0.1-SNAPSHOT.jar","rehabassist-backend.jar")]
    for src,name in binaries:
        if not src.is_file():raise FileNotFoundError("缺少建置產物: "+name)
        shutil.copy2(src,out/name)
        if sha(src)!=sha(out/name):raise ValueError("複製驗證失敗: "+name)
    for repo,name in [(backend,"rehabassist-backend-source.zip"),(tv,"rehabassist-tv-source.zip")]:
        subprocess.run(["git","-C",str(repo),"archive","--format=zip","--output="+str(out/name),"HEAD"],check=True)
    with zipfile.ZipFile(out/"rehabassist-database-and-synthetic-data.zip","w",zipfile.ZIP_DEFLATED) as z:
        for folder in [root/"delivery/database",root/"delivery/datasets"]:
            for file in sorted(folder.rglob("*")):
                if file.is_file():
                    z.write(file,str(file.relative_to(root)))
        z.write(root/"delivery/SOURCE_MANIFEST.json","delivery/SOURCE_MANIFEST.json")
        for name in ["README.md","INSTALL.md","USER_GUIDE.md","docs/DELIVERY_STATUS.md"]:
            z.write(root/name,name)
    names=[name for _,name in binaries]+["rehabassist-backend-source.zip","rehabassist-tv-source.zip","rehabassist-database-and-synthetic-data.zip"]
    artifacts=[{"name":n,"bytes":(out/n).stat().st_size,"sha256":sha(out/n)} for n in names]
    manifest={"releaseTag":"delivery-2026.12.17","sourceCommits":commits,
              "datasetOrigin":"SYNTHETIC_TEST_FIXTURES_ONLY","formalModelAvailable":False,
              "databaseValidation":"STATIC_ONLY_V006_NOT_EXECUTED",
              "knownCredentialException":"Owner permits existing ZEGO demo config; no local login/DB credentials included",
              "artifacts":artifacts}
    (out/"release-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    checksum_names=names+["release-manifest.json"]
    (out/"SHA256SUMS.txt").write_text("".join(sha(out/n)+"  "+n+"\n" for n in checksum_names),encoding="ascii")
    for archive in out.glob("*.zip"):
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:raise ValueError("ZIP CRC 驗證失敗")
            for name in z.namelist():
                if name.startswith(("/","../")) or "/.local/" in name or name.endswith((".credential.xml",".jks",".keystore")):
                    raise ValueError("不允許的附件路徑")
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
