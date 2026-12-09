# -*- coding: utf-8 -*-
"""
《人工智能工具应用实践》期末大作业 —— 题目H 数据清洗脚本
学号：202471006    姓名：郭滨    班级：24级电商（商务智能方向）班
功能：工单去重、评价打标（空文本/反讽/刷单）、归因分类、政策版本裁定，输出清洗后数据与中间结果。
"""
import os, json
import pandas as pd

BASE = r"D:\216\期末大作业交付包_24级电商（商务智能方向）班\24级电商（商务智能方向）班"
H = os.path.join(BASE, "01_题目素材包", "题目H_电商客服智能体与差评归因助手")
EXT = os.path.join(BASE, "02_教师分阶段发放", "题目H_第三步增量数据", "reviews_ext.csv")
ROOT = r"C:\Users\郭滨\Doubao\chats\2026-12-09\new-chat\202471006_郭滨_H"
OUT_DATA = os.path.join(ROOT, "01_数据", "清洗后数据")
OUT_MID = os.path.join(ROOT, "02_分析", "中间结果")
os.makedirs(OUT_DATA, exist_ok=True); os.makedirs(OUT_MID, exist_ok=True)

# ---------- 1. 工单读取与去重 ----------
tickets = pd.read_csv(os.path.join(H, "90_原始数据", "tickets.csv"), encoding="utf-8-sig")
tickets["create_date"] = pd.to_datetime(tickets["create_date"])
n_ticket_raw = len(tickets)
dup_ids = tickets[tickets.duplicated("ticket_id", keep=False)].ticket_id.unique().tolist()
dup_detail = []
for tid in dup_ids:
    g = tickets[tickets.ticket_id == tid]
    same = g.drop(columns=["ticket_id"]).drop_duplicates().shape[0] == 1
    dup_detail.append({"ticket_id": tid, "出现次数": len(g), "内容是否一致": "是" if same else "否"})
tickets_clean = tickets.drop_duplicates("ticket_id", keep="first").reset_index(drop=True)
n_ticket_clean = len(tickets_clean)

def policy_version(d):
    if d < pd.Timestamp("2026-04-01"): return "v1"
    if d < pd.Timestamp("2026-12-01"): return "v2"
    return "v2.1"
tickets_clean["policy_version"] = tickets_clean["create_date"].apply(policy_version)

# ---------- 2. 评价读取（含增量） ----------
reviews = pd.read_csv(os.path.join(H, "90_原始数据", "reviews.csv"), encoding="utf-8-sig")
reviews["text"] = reviews["text"].fillna("").astype(str).str.strip()
reviews["date"] = pd.to_datetime(reviews["date"]); reviews["source"] = "原始"
ext = pd.read_csv(EXT, encoding="utf-8-sig")
ext["text"] = ext["text"].fillna("").astype(str).str.strip()
ext["date"] = pd.to_datetime(ext["date"]); ext["source"] = "第三步增量"
reviews_all = pd.concat([reviews, ext], ignore_index=True)

# ---------- 3. 归因规则 ----------
IRONY = {
    "质量真棒，拆开就裂了": "质量",
    "真是太好了，等了三个月才收到": "物流",
    "服务真贴心，问了五次才有人理": "服务态度",
    "包装真精美，打开全是碎的": "物流",
    "客服回复真及时，三天才回一句": "服务态度",
}
NEG_RULES = [
    (["用了一周就坏了", "用两天就坏了", "收到货有划痕", "有划痕"], "质量"),
    (["等了半个月才发货", "等了两周才到，太慢了", "太慢了"], "物流"),
    (["客服一直不回复", "客服还推诿", "推诿"], "服务态度"),
    (["尺码偏小", "换货麻烦", "实物与描述不符", "尺寸和描述不符", "描述不符"], "尺码/描述"),
]
POS_RULES = [
    (["物流很快", "包装仔细", "包装完好"], "物流好评"),
    (["客服态度好", "解决问题快", "问题解决快"], "服务好评"),
    (["尺码标准", "喜欢"], "尺码好评"),
    (["质量很好", "质量不错", "会回购"], "质量好评"),
    (["性价比高", "性价比"], "价格好评"),
]

def classify(text, star):
    if text == "":
        return ("空文本", "未知", 0, 1)
    if text in IRONY:
        return (IRONY[text], "负面", 1, 0)
    for kws, cat in NEG_RULES:
        if any(k in text for k in kws):
            return (cat, "负面", 0, 0)
    for kws, cat in POS_RULES:
        if any(k in text for k in kws):
            return (cat, "正面", 0, 0)
    return ("其他", "中性", 0, 0)

attrs, sents, irony, empty = [], [], [], []
for _, r in reviews_all.iterrows():
    cat, sent, ir, em = classify(r["text"], r["star"])
    attrs.append(cat); sents.append(sent); irony.append(ir); empty.append(em)
reviews_all["归因类别"] = attrs
reviews_all["真实情感"] = sents
reviews_all["是否反讽"] = irony
reviews_all["是否空文本"] = empty
reviews_all["policy_version"] = reviews_all["date"].apply(policy_version)

# ---------- 4. 刷单分档：强疑似=7天内≥2条五星；弱疑似=累计≥3条五星 ----------
reviews_all["fraud_level"] = "0"
five = reviews_all[reviews_all.star == 5].sort_values(["customer_id", "date"])
strong, weak = set(), set()
for cid, g in five.groupby("customer_id"):
    g = g.sort_values("date").reset_index(drop=True)
    n5 = len(g); window_hit = False
    for i in range(len(g)):
        if ((g["date"] - g.loc[i, "date"]).dt.days.abs() <= 7).sum() >= 2:
            window_hit = True; break
    if window_hit: strong.update(g["review_id"].tolist())
    elif n5 >= 3: weak.update(g["review_id"].tolist())
reviews_all.loc[reviews_all.review_id.isin(strong), "fraud_level"] = "强疑似"
reviews_all.loc[reviews_all.review_id.isin(weak), "fraud_level"] = "弱疑似"
reviews_all["is_fraud"] = reviews_all["fraud_level"].isin(["强疑似", "弱疑似"]).astype(int)

# ---------- 5. 导出 ----------
tickets_clean.to_csv(os.path.join(OUT_DATA, "tickets_clean.csv"), index=False, encoding="utf-8-sig")
reviews_all.to_csv(os.path.join(OUT_DATA, "reviews_labeled.csv"), index=False, encoding="utf-8-sig")
pd.DataFrame(dup_detail).to_csv(os.path.join(OUT_DATA, "重复工单核对表.csv"), index=False, encoding="utf-8-sig")

neg = reviews_all[(reviews_all.star <= 2) & (reviews_all["是否空文本"] == 0)]
attr_dist = neg["归因类别"].value_counts().rename_axis("归因类别").reset_index(name="差评数")
attr_dist["占比%"] = (attr_dist["差评数"] / attr_dist["差评数"].sum() * 100).round(1)
attr_dist.to_csv(os.path.join(OUT_MID, "差评归因分布.csv"), index=False, encoding="utf-8-sig")

chan = tickets_clean.groupby("channel").agg(
    工单数=("ticket_id", "count"),
    超时数=("sla_breach", lambda s: (s == "是").sum()),
    平均首次响应h=("first_response_h", "mean"),
    平均解决h=("resolve_h", "mean"),
).reset_index()
chan["超时率%"] = (chan["超时数"] / chan["工单数"] * 100).round(1)
chan.to_csv(os.path.join(OUT_MID, "渠道工时与超时率.csv"), index=False, encoding="utf-8-sig")

tickets_clean["policy_version"].value_counts().rename_axis("版本").reset_index(name="工单数").to_csv(
    os.path.join(OUT_MID, "工单版本分布.csv"), index=False, encoding="utf-8-sig")
reviews_all["policy_version"].value_counts().rename_axis("版本").reset_index(name="评价数").to_csv(
    os.path.join(OUT_MID, "评价版本分布.csv"), index=False, encoding="utf-8-sig")

summary = {
    "工单原始行数": n_ticket_raw, "工单清洗后行数": n_ticket_clean, "重复删除条数": n_ticket_raw - n_ticket_clean,
    "重复工单编号": dup_ids,
    "评价原始行数": len(reviews), "增量评价行数": len(ext), "评价合计行数": len(reviews_all),
    "空文本评价数": int((reviews_all["是否空文本"] == 1).sum()),
    "反讽差评数": int(((reviews_all["是否反讽"] == 1) & (reviews_all.star <= 2)).sum()),
    "疑似刷单评价数": int((reviews_all["is_fraud"] == 1).sum()),
    "其中强疑似": int((reviews_all.fraud_level == "强疑似").sum()),
    "其中弱疑似": int((reviews_all.fraud_level == "弱疑似").sum()),
    "差评(1-2星,非空文本)数": len(neg),
}
with open(os.path.join(OUT_MID, "清洗汇总.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print(json.dumps(summary, ensure_ascii=False, indent=2))
print("\n差评归因分布:\n", attr_dist.to_string(index=False))
