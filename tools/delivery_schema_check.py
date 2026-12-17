"""V001～V006 靜態形狀盤點；不連線、不宣稱 MySQL 執行通過。"""
import argparse
import json
import re
from pathlib import Path

def split_columns(body):
    depth, quote, start = 0, False, 0
    chunks = []
    for i, c in enumerate(body):
        if c == "'":
            quote = not quote
        if not quote:
            depth += (c == "(") - (c == ")")
            if c == "," and depth == 0:
                chunks.append(body[start:i]); start = i + 1
    return chunks + [body[start:]]

def inspect(folder):
    paths = sorted(Path(folder).glob("V00[1-6]__*.sql"))
    if len(paths) != 6:
        raise ValueError("需要 V001～V005 原檔與 V006 交付相容補丁")
    texts = [re.sub(r"--[^\n]*", "", p.read_text(encoding="utf-8-sig")) for p in paths]
    tables, columns = [], 0
    for text in texts:
        for match in re.finditer(r"CREATE\s+TABLE\s+(\w+)\s*\((.*?)\)\s*ENGINE", text, re.I | re.S):
            tables.append(match[1])
            columns += sum(bool(re.match(r"\w+\s+(?:BIGINT|INT|VARCHAR|CHAR|DECIMAL|TINYINT|DATETIME|DATE|LONGTEXT|LONGBLOB|DOUBLE)\b", c.strip(), re.I))
                           for c in split_columns(match[2]))
    combined = "\n".join(texts)
    columns += len(re.findall(r"\bADD\s+COLUMN\s+\w+\s+", combined, re.I))
    counts = dict(tables=len(tables), columns=columns,
                  foreignKeys=len(re.findall(r"\bFOREIGN\s+KEY\s*\(", combined, re.I)),
                  checks=len(re.findall(r"\bCHECK\s*\(", combined, re.I)) - len(re.findall(r"\bDROP\s+CHECK\b", combined, re.I)),
                  generatedColumns=len(re.findall(r"GENERATED\s+ALWAYS\s+AS", combined, re.I)))
    expected = dict(tables=29, columns=257, foreignKeys=34, checks=18, generatedColumns=2)
    if counts != expected or len(set(tables)) != 29:
        raise ValueError("靜態 DDL 數量不符合已盤點基準: " + repr(counts))
    return {"status": "PASS_STATIC_ONLY", "counts": counts, "tables": tables,
            "warning": "未執行 MySQL；V006 為針對 v4 的交付補丁，仍須隔離 MySQL 驗收"}

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", nargs="?", default="delivery/database/mysql")
    args = cli.parse_args()
    print(json.dumps(inspect(args.folder), ensure_ascii=False, indent=2))
