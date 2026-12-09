# -*- coding: utf-8 -*-
"""生成一页纸摘要 docx。"""
import os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

ROOT = r"C:\Users\郭滨\Doubao\chats\2026-12-09\new-chat\202471006_郭滨_H"
OUT = os.path.join(ROOT, "04_报告")
doc = Document()
for s in doc.sections:
    s.top_margin = Cm(1.8); s.bottom_margin = Cm(1.8); s.left_margin = Cm(2.0); s.right_margin = Cm(2.0)
st = doc.styles["Normal"]; st.font.name = "宋体"; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

def setf(run, name="宋体", size=10.5, bold=False):
    run.font.name = name; run.font.size = Pt(size); run.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("一页纸摘要 · 电商客服智能体与差评归因助手（题目H）"); setf(r, "黑体", 15, True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("学号 202471006 ｜ 郭滨 ｜ 24级电商（商务智能方向）班"); setf(r, "宋体", 10)

def h(t):
    p = doc.add_paragraph(); r = p.add_run(t); setf(r, "黑体", 11.5, True)
def b(t):
    p = doc.add_paragraph(); p.paragraph_format.line_spacing = 1.3
    r = p.add_run(t); setf(r, "宋体", 10.5)

h("一、问题")
b("云集市客服面临两类问题：一是政策由 v1 升级到 v2 后，坐席仍沿用旧口径答复，退货、换货、赔付标准易混用；"
  "二是评价中存在反讽、空文本、疑似刷单，人工逐条阅读难以覆盖。需要厘清差评真实原因，并交付一个会引用原文、能裁定版本、会拒答的问答助手。")

h("二、方法")
b("清洗工单 2734 条（去重 3 条）、评价合计 4090 条（含增量 500 条）；标记空文本、反讽、刷单强/弱疑似并按七类归因；"
  "政策按发生日期裁定 v1/v2/v2.1；政策与 FAQ 拆为 20 条结构化知识条目；构建本地单文件问答助手；设计 22 题评测集（正常 6、版本 5、冲突 4、拒答 7），"
  "并将 30 条人工标注与助手输出逐条对账。")

h("三、关键发现")
b("1. 差评（n=1512）归因：物流 26.8%、服务态度 26.2%、尺码/描述 25.6%、质量 21.4%，物流与服务响应合计约半。")
b("2. 反讽差评 579 条，按字面归类会明显抬高好评率；空文本 313 条单列；疑似刷单 886 条（强 262、弱 624）不计入真实满意度。")
b("3. 评测总体准确率 100%，拒答命中率 100%；30 条人工标注与规则输出归因误差 0%。")

h("四、建议")
b("优先补齐物流时效预警与客服排班/超时提醒；在满意度看板隔离疑似刷单；助手按日期裁定版本并标注现行/作废；"
  "对在线客服渠道增补快捷话术与超时升级机制。")

h("五、变更与稳定性")
b("纳入 v2.1（金卡非质量运费单笔封顶 20 元）、增量评价与“直播带货”渠道后：物流/服务主因、反讽识别、版本裁定三条结论加强，"
  "刷单剔除结论维持，在线客服超时率最高一条因渠道口径变化减弱为待观察，无方向反转。")

h("六、限制")
b("助手为本地关键词检索式规则助手，未接大模型，复杂口语提问需人工复核；刷单阈值为教学口径，需结合订单物流数据复核；"
  "全部数据为模拟教学数据，不构成真实经营结论；未采集或记录任何可识别个人信息。")

doc.save(os.path.join(OUT, "一页纸摘要.docx"))
print("摘要 docx 已生成")
