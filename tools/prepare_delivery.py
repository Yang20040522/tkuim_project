"""複製指定已追蹤原版 DDL／合成 fixtures；不讀取或匯出資料庫。"""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--backend-root", type=Path, required=True)
    args = cli.parse_args()
    root = Path(__file__).resolve().parents[1]
    backend = args.backend_root.resolve()
    source = backend / "docs/database-rebuild/mysql"
    commit = subprocess.check_output(["git", "-C", str(backend), "rev-parse", "HEAD"], text=True).strip()
    copies = [(p, root / "delivery/database/mysql" / p.name) for p in sorted(source.glob("V00[1-5]__*.sql"))]
    copies += [(source / name, root / "delivery/database/mysql" / name)
               for name in ["seed_default_exercises.sql", "validate_schema.sql"]]
    copies += [(root / name, root / "delivery/datasets" / Path(name).name) for name in [
        "test/fixtures/body_attempt_v3_synthetic.json", "test/fixtures/body_v3_parity.json",
        "ml/tests/fixtures/g5_hand_motion.json", "ml/labels_template.csv"]]
    records = []
    for src, dst in copies:
        if not src.is_file():
            raise FileNotFoundError("缺少交付原檔: " + src.name)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        if sha(src) != sha(dst):
            raise ValueError("複製內容雜湊不一致")
        records.append({"file": str(dst.relative_to(root)).replace("\\", "/"), "sha256": sha(dst),
                        "source": str(src.relative_to(backend if src.is_relative_to(backend) else root)).replace("\\", "/"),
                        "sourceRepository": "backend" if src.is_relative_to(backend) else "mobile"})
    # 僅包含來源版本／檔案雜湊，無帳密、真實樣本或環境變數。
    (root / "delivery/SOURCE_MANIFEST.json").write_text(json.dumps(
        {"backendCommit": commit, "datasetOrigin": "SYNTHETIC_TEST_FIXTURES_ONLY", "files": records},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: 原版 DDL 與明確合成 fixture 複製完成；未連線任何 DB。")
