"""只掃描 Git 追蹤的文字／憑證路徑；不輸出任何命中的金鑰值。"""
from __future__ import annotations
import argparse
import json
import re
import subprocess
from pathlib import Path

PATTERNS = {
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "google_api_key": re.compile(r"AIza[0-9A-Za-z_-]{30,}"),
    "github_token": re.compile(r"(?:gh[pousr]_[0-9A-Za-z]{25,}|github_pat_[0-9A-Za-z_]{40,})"),
    "openai_key": re.compile(r"sk-(?:proj-)?[0-9A-Za-z_-]{35,}"),
    "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "literal_service_secret": re.compile(
        r"""(?i)(?:appSign|api[_-]?key|client[_-]?secret|hmac[_-]?secret)\s*[:=]\s*['"]([^'"]{24,})['"]"""),
}
PRIVATE_SUFFIXES = (".jks", ".keystore", ".p12", ".pfx")
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".glb", ".onnx", ".task", ".mp3", ".mp4",
                   ".ttf", ".otf", ".jar", ".zip", ".apk", ".ico", ".pdf"}

def scan_text(text):
    return [(name, index) for index, line in enumerate(text.splitlines(), 1)
            for name, pattern in PATTERNS.items() if pattern.search(line)]

def audit(repo):
    repo = Path(repo).resolve()
    names = subprocess.check_output(["git", "-C", str(repo), "ls-files", "-z"]).decode().split("\0")
    findings, count = [], 0
    for name in filter(None, names):
        path = repo / name
        if name.endswith(PRIVATE_SUFFIXES) or path.name in {".env", "key.properties"}:
            findings.append({"file": name, "line": None, "kind": "private_file"})
        if path.suffix.lower() in BINARY_SUFFIXES or not path.is_file():
            continue
        try:
            content = path.read_text(encoding="utf-8-sig")
        except (UnicodeError, OSError):
            continue
        count += 1
        findings.extend({"file": name, "line": line, "kind": kind}
                        for kind, line in scan_text(content))
    return {"repository": repo.name, "textFilesScanned": count, "findings": findings,
            "scope": "current tracked working-tree files only; not history or a proof of no PII"}

def self_test():
    # 拼接測試字串，避免把任何可用憑證或完整金鑰樣式放入本工具。
    assert scan_text("appSign = '" + "f" * 64 + "'")
    assert scan_text("-----BEGIN " + "PRIVATE KEY-----")
    assert not scan_text("String.fromEnvironment('ZEGO_APP_SIGN')")
    assert not scan_text("password=\u0024{DB_PASSWORD}")
    print("PASS: 4 scanner self-checks")

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, default=Path("."))
    cli.add_argument("--self-test", action="store_true")
    cli.add_argument("--allow-embedded-zego", action="store_true",
                     help="擁有者明確允許原展示設定；仍回報而不宣稱沒有風險")
    args = cli.parse_args()
    if args.self_test:
        self_test()
    else:
        result = audit(args.repo)
        if args.allow_embedded_zego:
            result["ownerAcceptedFindings"] = [f for f in result["findings"]
                if f["file"] == "lib/features/call/zego_call_config.dart"
                and f["kind"] == "literal_service_secret"]
            result["blockingFindings"] = [f for f in result["findings"]
                if f not in result["ownerAcceptedFindings"]]
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit(1 if result.get("blockingFindings", result["findings"]) else 0)
