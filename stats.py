# -*- coding: utf-8 -*-
"""Statistics for the notes repo: size, links, hubs, orphans, tags, types."""
import os
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
SKIP = {"README.md", ".gitignore", "gen_notes.py", "笔记统计.md"}


def load():
    notes = {}
    for name in os.listdir(ROOT):
        if not name.endswith(".md") or name in SKIP:
            continue
        path = os.path.join(ROOT, name)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        title = name[:-3]
        tags = []
        m = re.search(r"^tags:\s*\[(.*?)\]", text, re.M)
        if m:
            tags = [t.strip().strip('"') for t in m.group(1).split(",") if t.strip()]
        t = re.search(r"^type:\s*(\S+)", text, re.M)
        body = text.split("---", 2)[-1]
        out = re.findall(r"\[\[([^\]]+)\]\]", body)
        notes[title] = dict(text=text, tags=tags, type=t.group(1) if t else "?",
                            out=[x for x in out if x != title], chars=len(text))
    return notes


notes = load()
titles = set(notes)
inbound = Counter()
for n in notes.values():
    for o in set(n["out"]):
        inbound[o] += 1

dangling = [(t, o) for t, n in notes.items() for o in n["out"] if o not in titles]
total_out = sum(len(n["out"]) for n in notes.values())
unique_edges = len({(t, o) for t, n in notes.items() for o in n["out"] if o in titles})
chars = [n["chars"] for n in notes.values()]
orphans = [t for t in titles if inbound[t] == 0]
hubs = inbound.most_common(5)
tags = Counter(t for n in notes.values() for t in n["tags"])
types = Counter(n["type"] for n in notes.values())

lines = []
lines.append("# 笔记统计")
lines.append("")
lines.append("| 指标 | 数值 |")
lines.append("|---|---|")
lines.append("| 笔记篇数 | %d |" % len(notes))
lines.append("| 总字符数 | %d |" % sum(chars))
lines.append("| 平均每篇 | %d 字符 |" % (sum(chars) // len(chars)))
lines.append("| 最短 / 最长 | %d / %d 字符 |" % (min(chars), max(chars)))
lines.append("| 链接总数（含重复） | %d |" % total_out)
lines.append("| 去重后的有向边 | %d |" % unique_edges)
lines.append("| 平均每篇出链 | %.1f |" % (total_out / len(notes)))
lines.append("| 悬空链接 | %d |" % len(dangling))
lines.append("| 孤立页（无人引用） | %d |" % len(orphans))
lines.append("")
lines.append("## 类型分布")
lines.append("")
for k, v in types.most_common():
    lines.append("- `%s`：%d 篇" % (k, v))
lines.append("")
lines.append("## 标签分布")
lines.append("")
for k, v in tags.most_common():
    lines.append("- %s：%d" % (k, v))
lines.append("")
lines.append("## 被引用最多的页面（枢纽）")
lines.append("")
for t, c in hubs:
    lines.append("- [[%s]] —— 被 %d 篇引用，链出 %d 篇" % (t, c, len(notes[t]["out"])))
lines.append("")
lines.append("## 孤立页（知识缺口）")
lines.append("")
if orphans:
    for t in orphans:
        lines.append("- [[%s]]" % t)
else:
    lines.append("无 —— 每篇都至少被另一篇引用。")
lines.append("")

report = "\n".join(lines)
with open(os.path.join(ROOT, "笔记统计.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write(report)

print(report)
