# -*- coding: utf-8 -*-
"""生成报告图表：图1 差评真实归因分布；图2 评测集按题型通过率。"""
import os, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = r"C:\Users\郭滨\Doubao\chats\2026-12-09\new-chat\202471006_郭滨_H"
MID = os.path.join(ROOT, "02_分析", "中间结果")
# 中文字体
for f in ["Microsoft YaHei", "SimHei"]:
    if any(f in x.name for x in font_manager.fontManager.ttflist):
        plt.rcParams["font.sans-serif"] = [f]; break
plt.rcParams["axes.unicode_minus"] = False

# 图1 差评归因分布
attr = pd.read_csv(os.path.join(MID, "差评归因分布.csv"), encoding="utf-8-sig")
fig, ax = plt.subplots(figsize=(10, 5.6), dpi=150)
colors = ["#2b6cb0", "#3182ce", "#63b3ed", "#90cdf4"]
bars = ax.bar(attr["归因类别"], attr["差评数"], color=colors)
for b, v, p in zip(bars, attr["差评数"], attr["占比%"]):
    ax.text(b.get_x()+b.get_width()/2, v+6, f"{v}条\n{p}%", ha="center", fontsize=10)
ax.set_title("图1  差评真实归因分布（1-2星非空文本，n=1512，2025-06～2026-12）", fontsize=12)
ax.set_ylabel("差评数（条）")
ax.set_ylim(0, attr["差评数"].max()*1.25)
ax.spines[["top","right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(MID, "图1_差评归因分布.png"), dpi=150, bbox_inches="tight")
plt.close(fig)

# 图2 评测按题型通过率
import json
with open(os.path.join(MID, "评测准确率报告.json"), encoding="utf-8") as f:
    rep = json.load(f)
bt = pd.DataFrame(rep["分题型通过率"])
fig, ax = plt.subplots(figsize=(10, 5.6), dpi=150)
bars = ax.bar(bt["题型"], bt["通过率%"], color="#2f855a")
for b, v, n in zip(bars, bt["通过率%"], bt["题数"]):
    ax.text(b.get_x()+b.get_width()/2, v+2, f"{v}%\n({n}题)", ha="center", fontsize=10)
ax.set_title("图2  评测集按题型通过率（共22题，2026-12-09）", fontsize=12)
ax.set_ylabel("通过率（%）"); ax.set_ylim(0, 112)
ax.spines[["top","right"]].set_visible(False)
fig.tight_layout()
fig.savefig(os.path.join(MID, "图2_评测题型通过率.png"), dpi=150, bbox_inches="tight")
plt.close(fig)
print("图表已生成：图1、图2")
print(bt.to_string(index=False))
