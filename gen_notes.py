# -*- coding: utf-8 -*-
"""Generate 20 interlinked wiki notes (LLM Wiki / RAG / personal knowledge base)."""
import os
import re

OUT = os.path.dirname(os.path.abspath(__file__))
NOTE_DIR = os.path.join(os.getcwd(), OUT)

# (filename/title, type, tags, one-liner, bullets, links, memo)
NOTES = [
    dict(
        title="LLM Wiki 方法论",
        type="concept",
        tags=["知识管理", "方法论", "wiki"],
        defn="让 LLM 读你的资料，增量维护一个持久的 Markdown wiki，而不是每次提问都重新检索。",
        bullets=[
            "三层结构：原始资料（只读证据）→ wiki（模型写的产物）→ 规则（怎么组织）",
            "三个操作：摄入、提问、体检（lint）",
            "产物是磁盘上的文件，不是向量库里的数字，人可以直接读、改、带走",
            "方法论来自 Andrej Karpathy 的一份设计文档，本项目是它的完整实现",
        ],
        links=["知识编译与知识检索", "三层架构", "RAG 检索增强生成"],
        memo="知识编译一次，之后增量维护。",
    ),
    dict(
        title="知识编译与知识检索",
        type="concept",
        tags=["方法论", "范式"],
        defn="处理知识的两种范式：每次现查（检索），还是先编译成结构（编译）。",
        bullets=[
            "检索像解释执行：每次运行都要现场解释一遍源代码",
            "编译是一次成型，之后只做增量构建",
            "编译的代价是前期投入，以及必须维护结构一致性",
            "检索的代价是重复劳动，而且拿不到全局视角",
        ],
        links=["LLM Wiki 方法论", "RAG 检索增强生成", "分块的困境"],
        memo="检索是消耗品，沉淀才是资产。",
    ),
    dict(
        title="个人知识库的三种形态",
        type="concept",
        tags=["知识管理"],
        defn="大多数人停在第一层，少数人在第二层，能长久的在第三层。",
        bullets=[
            "收藏夹：存了不看，只是把焦虑搬了个地方",
            "搜索框：能问答，但答案不落地，问完就散了",
            "会自己长的结构：读过的内容留下页面、链接和矛盾记录",
            "三者的差别不在用什么工具，在于读完之后有没有留下结构",
        ],
        links=["LLM Wiki 方法论", "什么时候值得建知识库", "Obsidian 双链笔记"],
        memo="收藏是入口，不是知识。",
    ),
    dict(
        title="人策展，机器维护",
        type="concept",
        tags=["方法论", "人机协作"],
        defn="人负责方向和判断，机器负责整理和体力活。",
        bullets=[
            "人决定：什么值得进、什么算对、哪条矛盾更可信",
            "机器做：整理、交叉链接、找冲突、更新目录",
            "边界一模糊就退化成两个极端：全自动（垃圾进垃圾出）或全手工（维护不动）",
            "LLM Wiki 用 Review 队列把这条边界显式化：拿不准的挂出来，等人裁决",
        ],
        links=["LLM Wiki 方法论", "知识库的维护成本", "两步式摄入"],
        memo="人管方向，机器管体力。",
    ),
    dict(
        title="RAG 检索增强生成",
        type="concept",
        tags=["RAG", "检索", "基础概念"],
        defn="Retrieval-Augmented Generation：让 AI 先翻书，再答题。",
        bullets=[
            "四步：切块 → 向量化建索引 → 按问题检索 → 把片段塞进提示词生成",
            "解决的问题：模型不知道你的私有数据、会瞎编、知识有截止日期",
            "优点：不用重训模型、能给出处、换掉文件就更新",
            "本质是开卷考试——但每次考试都要重新翻一遍书",
        ],
        links=["向量检索与嵌入", "分块的困境", "RAG 的边界", "知识编译与知识检索"],
        memo="先翻书，再答题。",
    ),
    dict(
        title="向量检索与嵌入",
        type="concept",
        tags=["RAG", "检索", "技术"],
        defn="把文本变成一串数字，语义相近的数字也相近，于是可以「按意思找」。",
        bullets=[
            "embedding 模型负责编码，余弦相似度负责比较",
            "海量数据上用近似最近邻（ANN）索引加速",
            "解决了关键词匹配不上的问题：问「怎么省钱」能命中「降低开销」",
            "局限：只解决「像不像」，不解决「对不对」和「全不全」",
        ],
        links=["RAG 检索增强生成", "分块的困境", "四信号相关度"],
        memo="语义相近 ≠ 真的相关。",
    ),
    dict(
        title="分块的困境",
        type="concept",
        tags=["RAG", "检索"],
        defn="切块是 RAG 的第一道工序，也是第一处信息损失。",
        bullets=[
            "切小了丢上下文，切大了稀释相关性，没有最优解",
            "指代会被切断：「如上所述」的「上」被切到上一段，意思就废了",
            "跨文档综合类问题天然不适合检索式——它只看得见翻到的那几页",
            "这也是「先编译成结构」的动机之一：结构里保留了页面之间的关系",
        ],
        links=["RAG 检索增强生成", "知识编译与知识检索", "向量检索与嵌入"],
        memo="切块的那一刻，结构就丢了。",
    ),
    dict(
        title="接地与幻觉",
        type="concept",
        tags=["RAG", "可靠性"],
        defn="接地（grounding）是让答案必须落在给定材料上，并交代出处。",
        bullets=[
            "幻觉的根源：模型在没证据时也会给出流畅且自信的答案",
            "两种常见做法：强制引用，或者检索不到就拒答",
            "引用必须能点回去核对，否则只是装饰",
            "LLM Wiki 每个页面带 sources 字段指回原始文件，就是为这个",
        ],
        links=["RAG 检索增强生成", "LLM Wiki 方法论"],
        memo="没有出处的答案，先当它错。",
    ),
    dict(
        title="RAG 的边界",
        type="synthesis",
        tags=["RAG", "判断"],
        defn="RAG 不是万能，也不是会被取代——它有明确的适用范围。",
        bullets=[
            "适合：一次性、临时性、资料高频变化的问答",
            "不适合：需要全局结构、跨文档矛盾检测、长期沉淀的场景",
            "所以两者是分工不是替代：短期问答用检索，长期积累才值得编译",
            "判断标准：这份资料我三个月后还会回来查吗",
        ],
        links=["RAG 检索增强生成", "什么时候值得建知识库", "知识编译与知识检索"],
        memo="短期问答用检索，长期沉淀要编译。",
    ),
    dict(
        title="三层架构",
        type="concept",
        tags=["架构", "LLM Wiki"],
        defn="证据、产物、规则分开存放，是这套系统能长期维护的前提。",
        bullets=[
            "raw/sources：原始资料，只读，永不修改——这是「证据」",
            "wiki/：模型生成的 Markdown，会一直长大",
            "schema 与 purpose：结构规则与方向意图，决定「怎么组织」和「为什么存在」",
            "好处：证据永不被污染，产物随时可以重建",
        ],
        links=["LLM Wiki 方法论", "增量维护", "两步式摄入"],
        memo="证据只读，产物可重建。",
    ),
    dict(
        title="两步式摄入",
        type="concept",
        tags=["LLM Wiki", "实现"],
        defn="先让模型分析，再让它动笔——两次调用，质量完全不同。",
        bullets=[
            "第一步分析：讲了什么、涉及哪些实体、和已有知识有没有冲突、建议怎么组织",
            "第二步生成：写页面、更新目录、标记需要人工判断的问题",
            "一步到位的问题是：读写同时进行，模型会边想边写，结构随写随崩",
            "多花一次调用换结构稳定性，通常是划算的",
        ],
        links=["LLM Wiki 方法论", "接地与幻觉", "人策展，机器维护"],
        memo="先想清楚，再动手。",
    ),
    dict(
        title="增量维护",
        type="concept",
        tags=["LLM Wiki", "实现"],
        defn="知识库真正的难点不是建，而是之后每一次更新都不把它弄坏。",
        bullets=[
            "内容哈希：文件没改过就跳过，省时间也省 token",
            "持久队列：串行处理避免并发写坏，崩溃可恢复，失败可重试",
            "删除要级联：删源文件要清页面、清死链，但共享实体的页面只摘掉引用、不整页删",
            "小步更新 + 可回滚，比一次性重建更可靠",
        ],
        links=["LLM Wiki 方法论", "知识库的维护成本", "三层架构"],
        memo="维护成本决定知识库能不能活下去。",
    ),
    dict(
        title="四信号相关度",
        type="concept",
        tags=["知识图谱", "算法"],
        defn="判断两条笔记是否相关，不能只看有没有连过线。",
        bullets=[
            "直接链接 ×3.0：通过双链直接相连",
            "共享来源 ×4.0：出自同一份原始资料",
            "Adamic-Adar ×1.5：共享邻居越多越相关，且按邻居度数打折",
            "同类型 ×1.0：同是实体或同是概念，算一点加分",
        ],
        links=["Louvain 社区发现", "知识缺口与桥接节点", "向量检索与嵌入"],
        memo="相关不只是连过线。",
    ),
    dict(
        title="Louvain 社区发现",
        type="concept",
        tags=["知识图谱", "算法"],
        defn="按链接拓扑自动把页面聚成簇，不依赖你预设的分类。",
        bullets=[
            "Louvain 算法：最大化模块度，自动发现「谁和谁天然一伙」",
            "内聚度 = 实际内部边数 / 可能边数，低于 0.15 说明这一簇很松散",
            "松散的簇往往是「话题还没理清」或者「缺少中间概念」",
            "看结构比看标签更诚实：标签是你希望的，拓扑是你实际的",
        ],
        links=["四信号相关度", "知识缺口与桥接节点"],
        memo="聚类看拓扑，不看标签。",
    ),
    dict(
        title="知识缺口与桥接节点",
        type="synthesis",
        tags=["知识图谱", "实践"],
        defn="图谱最有价值的产出不是「我有什么」，而是「我缺什么」。",
        bullets=[
            "孤立页（度数 ≤ 1）：写了但没人连它，大概率是没读透",
            "稀疏社区（内聚度 < 0.15）：这一片知识之间还没建立关系",
            "桥接节点：连接三个以上簇的页面，最关键也最脆弱",
            "有了缺口提示，下一步该读什么就不再靠感觉",
        ],
        links=["Louvain 社区发现", "四信号相关度", "什么时候值得建知识库"],
        memo="知道缺什么，比知道有什么更值钱。",
    ),
    dict(
        title="Obsidian 双链笔记",
        type="entity",
        tags=["工具", "笔记"],
        defn="用「双链」把笔记连成一张图，而不是一棵目录树。",
        bullets=[
            "文件就是本地 Markdown，不锁定在任何服务里",
            "双链的价值在反向链接：能看见「谁引用了我」，这是目录树给不了的",
            "LLM Wiki 生成的目录结构可以直接当 Obsidian vault 打开",
            "代价：链接需要人维护，否则容易长出一堆死链",
        ],
        links=["LLM Wiki 方法论", "本地优先", "四信号相关度"],
        memo="链接本身就是知识。",
    ),
    dict(
        title="MCP 模型上下文协议",
        type="entity",
        tags=["工具", "协议", "AI"],
        defn="一个让 AI 客户端发现并调用外部工具与数据的通用协议。",
        bullets=[
            "解决的问题：每接一个数据源都要写一套定制胶水代码",
            "LLM Wiki 自带 MCP server，工具包括列文件、读文件、搜索、查图谱、提问",
            "底层走本地 HTTP API（127.0.0.1:19828），只监听本机",
            "意义：知识库不再只是给人看的界面，而是能被 agent 调用的服务",
        ],
        links=["LLM Wiki 方法论", "本地优先"],
        memo="知识库要能被机器调用。",
    ),
    dict(
        title="本地优先",
        type="concept",
        tags=["架构", "原则"],
        defn="数据在你自己的磁盘上，格式开放，随时可以换工具。",
        bullets=[
            "代价：API key 自己配、备份自己管、出问题自己查",
            "好处：可迁移、可离线、不依赖某家公司活着",
            "判断标准：如果这个工具明天关停，我的数据还能不能活",
            "Markdown 是这方面最稳的选择——纯文本，任何编辑器都认",
        ],
        links=["Obsidian 双链笔记", "LLM Wiki 方法论"],
        memo="工具可以死，数据不能。",
    ),
    dict(
        title="什么时候值得建知识库",
        type="synthesis",
        tags=["判断", "实践"],
        defn="不是所有资料都值得编译，先判断这件事会不会复用。",
        bullets=[
            "值得：同一主题反复追问、资料会持续增加、需要跨文档综合",
            "不值得：一次性任务、只是查某个事实、资料三个月后就过期",
            "先问一句：三个月后我还会回来查这个吗",
            "答案是不会，就用 RAG 或直接搜，别建库",
        ],
        links=["知识库的维护成本", "RAG 的边界", "个人知识库的三种形态"],
        memo="会复用的，才值得编译。",
    ),
    dict(
        title="知识库的维护成本",
        type="synthesis",
        tags=["判断", "实践"],
        defn="大多数知识库不是死于建不起来，是死于没人维护。",
        bullets=[
            "三项成本：摄入的 token、人工审核的时间、结构腐化的速度",
            "腐化的表现：死链、孤立页、互相矛盾的页面越积越多",
            "对策：定期体检（lint）、级联删除、缺口驱动补资料",
            "结论：能不能长期维护，比能不能建起来重要得多",
        ],
        links=["增量维护", "知识缺口与桥接节点", "什么时候值得建知识库"],
        memo="建库是开始，维护才是成本。",
    ),
]

TEMPLATE = """---
type: {type}
title: {title}
sources: []
tags: [{tags}]
---

# {title}

**一句话**：{defn}

## 要点

{bullets}

## 连接

{links}

## 记住

> {memo}
"""


def write_note(n):
    body = TEMPLATE.format(
        type=n["type"],
        title=n["title"],
        tags=", ".join('"%s"' % t for t in n["tags"]),
        defn=n["defn"],
        bullets="\n".join("- " + b for b in n["bullets"]),
        links=" · ".join("[[%s]]" % l for l in n["links"]),
        memo=n["memo"],
    )
    path = os.path.join(NOTE_DIR, n["title"] + ".md")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(body)
    return path


GROUPS = [
    ("A · 方法论", ["LLM Wiki 方法论", "知识编译与知识检索", "个人知识库的三种形态", "人策展，机器维护"]),
    ("B · 检索技术", ["RAG 检索增强生成", "向量检索与嵌入", "分块的困境", "接地与幻觉", "RAG 的边界"]),
    ("C · 实现机制", ["三层架构", "两步式摄入", "增量维护", "四信号相关度", "Louvain 社区发现", "知识缺口与桥接节点"]),
    ("D · 工具与环境", ["Obsidian 双链笔记", "MCP 模型上下文协议", "本地优先"]),
    ("E · 判断", ["什么时候值得建知识库", "知识库的维护成本"]),
]


def write_index():
    by_title = {n["title"]: n for n in NOTES}
    lines = [
        "# 个人知识库笔记",
        "",
        "20 篇围绕 **LLM Wiki / RAG / 个人知识库** 的笔记。",
        "",
        "每篇都是独立的 Markdown 卡片：YAML frontmatter 标注类型与标签，用双链互相引用，",
        "结尾一句「记住」可以直接引用。全部链接已验证，无悬空链接。",
        "",
        "可以直接把这个目录当 Obsidian vault 打开，也可以作为 wiki 页面导入 LLM Wiki。",
        "",
        "---",
        "",
    ]
    for name, titles in GROUPS:
        lines.append("## " + name)
        lines.append("")
        for t in titles:
            lines.append("- **[%s](%s.md)** — %s" % (t, t, by_title[t]["defn"]))
        lines.append("")
    lines += [
        "---",
        "",
        "## 怎么用",
        "",
        "- **Obsidian**：把这个目录作为 vault 打开，本文件就是入口。",
        "- **LLM Wiki**：拷进 `<项目>/wiki/notes/`，重建索引后纳入知识图谱。",
        "- **纯阅读**：GitHub 上直接点上面的链接即可。",
        "",
        "## 怎么改",
        "",
        "内容由 `gen_notes.py` 生成，改 `NOTES` 列表后重跑即可整体重建，链接与目录自动对齐。",
        "",
    ]
    path = os.path.join(NOTE_DIR, "README.md")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    return path


def verify():
    files = [f for f in os.listdir(NOTE_DIR) if f.endswith(".md")]
    titles = {f[:-3] for f in files}
    dangling = []
    counts = []
    for f in sorted(files):
        with open(os.path.join(NOTE_DIR, f), encoding="utf-8") as fh:
            text = fh.read()
        for m in re.findall(r"\[\[([^\]]+)\]\]", text):
            if m not in titles:
                dangling.append((f, m))
        counts.append((f, len(text)))
    return files, dangling, counts


os.makedirs(NOTE_DIR, exist_ok=True)
for n in NOTES:
    write_note(n)
write_index()
files, dangling, counts = verify()
print("notes written:", len([f for f in files if f != "index.md"]))
print("total files  :", len(files))
print("dangling     :", dangling if dangling else "none")
print("avg chars    :", sum(c for _, c in counts) // len(counts))
print("min/max      :", min(c for _, c in counts), max(c for _, c in counts))
