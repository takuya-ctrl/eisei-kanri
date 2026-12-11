#!/usr/bin/env python3
"""src/q_*.txt の問題を読み込んで、src/app.html に埋め込み、index.html を作る。

問題ファイルの書き方:
  @hl            … 科目コード（hl/he/gl/ge/ph）
  Q 問題文
  - 誤りの選択肢
  + 正解の選択肢（1つだけ）
  E 解説
  （空行で次の問題）
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SUBJ = {"hl", "he", "gl", "ge", "ph"}


def parse(path):
    qs, subj, cur = [], None, None
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("@"):
            subj = line[1:]
            assert subj in SUBJ, f"{path}:{n} 科目コード {subj}"
            continue
        tag, body = line[0], line[2:].strip()
        if tag == "Q":
            cur = {"s": subj, "q": body, "c": [], "a": -1, "e": ""}
            qs.append(cur)
        elif tag in "+-":
            if tag == "+":
                assert cur["a"] == -1, f"{path}:{n} 正解が2つある"
                cur["a"] = len(cur["c"])
            cur["c"].append(body)
        elif tag == "E":
            cur["e"] = body
        else:
            sys.exit(f"{path}:{n} 読めない行: {line}")
    for q in qs:
        assert q["a"] >= 0 and len(q["c"]) >= 4 and q["e"], f"{path}: 不完全な問題 {q['q'][:30]}"
    return qs


def main():
    qs = []
    for f in sorted((ROOT / "src").glob("q_*.txt")):
        qs += parse(f)
    seen = {}
    for q in qs:
        # 問題文から安定したIDを作る（並び替えても記録が残るように）
        h = 0
        for ch in q["s"] + q["q"]:
            h = (h * 131 + ord(ch)) % 4294967291
        q["id"] = f"{q['s']}{h:08x}"
        assert q["id"] not in seen, "重複した問題: " + q["q"][:30]
        seen[q["id"]] = 1
    data = json.dumps(qs, ensure_ascii=False, separators=(",", ":"))
    html = (ROOT / "src/app.html").read_text(encoding="utf-8")
    assert "/*__DATA__*/" in html
    html = html.replace("/*__DATA__*/[]", data)
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    cnt = {}
    for q in qs:
        cnt[q["s"]] = cnt.get(q["s"], 0) + 1
    print("問題数", len(qs), cnt)


if __name__ == "__main__":
    main()
