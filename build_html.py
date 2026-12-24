"""OVERFLOW.md から index.html を作る。使い方: python build_html.py（追加のインストールはいらない）
対応しているのは、OVERFLOW.md で使っている書き方だけ（見出し・表・リスト・引用・太字・コード・リンク・HTML）"""
import html
import re
from pathlib import Path

HERE = Path(__file__).parent


def inline(s):
    codes = []

    def keep(m):
        codes.append("<code>" + html.escape(m.group(1)) + "</code>")
        return f"\0{len(codes) - 1}\0"

    s = re.sub(r"`([^`]+)`", keep, s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    return re.sub(r"\0(\d+)\0", lambda m: codes[int(m.group(1))], s)



def row(line, tag, aligns):
    # 先頭の空のマスが消えないように、両端の | を 1 つずつだけ外す
    body = line.strip()[1:-1]
    out = ""
    for i, c in enumerate(body.split("|")):
        style = ' style="text-align:center"' if i < len(aligns) and aligns[i] else ""
        out += f"<{tag}{style}>{inline(c.strip())}</{tag}>"
    return f"<tr>{out}</tr>"


def convert(text):
    lines, out, i = text.splitlines(), [], 0
    while i < len(lines):
        s = lines[i]
        if not s.strip():
            i += 1
        elif m := re.match(r"(#{1,4}) (.+)", s):
            n = len(m.group(1))
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>")
            i += 1
        elif s.strip() == "---":
            out.append("<hr>")
            i += 1
        elif s.startswith("|"):
            aligns = [c.strip().startswith(":") and c.strip().endswith(":") for c in lines[i + 1].strip()[1:-1].split("|")]
            head = row(s, "th", aligns)
            i += 2
            body = ""
            while i < len(lines) and lines[i].startswith("|"):
                body += row(lines[i], "td", aligns) + "\n"
                i += 1
            out.append(f"<table><thead>{head}</thead><tbody>\n{body}</tbody></table>")
        elif s.startswith("> "):
            out.append(f"<blockquote><p>{inline(s[2:])}</p></blockquote>")
            i += 1
        elif re.match(r"\s*- ", s):
            depth = -1
            buf = ""
            while i < len(lines) and (m := re.match(r"(\s*)- (.+)", lines[i])):
                d = len(m.group(1)) // 2
                if d > depth:
                    buf += "<ul>"
                else:
                    buf += "</li>" + "</ul></li>" * (depth - d)
                buf += f"<li>{inline(m.group(2))}"
                depth = d
                i += 1
            out.append(buf + "</li></ul>" * (depth + 1))
        elif s.startswith("<"):
            while i < len(lines) and lines[i].strip():
                out.append(lines[i])
                i += 1
        else:
            para = []
            while i < len(lines) and lines[i].strip():
                para.append(inline(lines[i].rstrip()) + ("<br>" if lines[i].endswith("  ") else ""))
                i += 1
            out.append("<p>" + "\n".join(para) + "</p>")
    return "\n".join(out)


body = convert((HERE / "OVERFLOW.md").read_text(encoding="utf-8"))
body = body.replace('<link rel="stylesheet" href="style.css">', "")
body = body.replace("<img ", '<img loading="lazy" ')
(HERE / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OVERFLOW | 森岡 大地</title>
<meta name="description" content="速度が火力と盾になる 3D TPS『OVERFLOW』の作品ページ">
<link rel="stylesheet" href="style.css">
</head>
<body>
{body}
</body>
</html>
""", encoding="utf-8", newline="\n")
print("index.html を作りました")
