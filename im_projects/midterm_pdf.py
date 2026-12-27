"""Printable, versioned midterm application, including all three signatures."""
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape
import os
from . import _upload_dir
from .midterm import FIELDS, TRACKS, KEYS


def render(team, st, version):
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, Spacer, PageBreak, KeepTogether
    from reportlab.lib.utils import ImageReader
    font = "MidtermTC"
    if font not in pdfmetrics.getRegisteredFontNames():
        path = (os.environ.get("IM_PDF_FONT") or "C:/Windows/Fonts/msjh.ttc")
        if Path(path).is_file():
            pdfmetrics.registerFont(TTFont(font, path))
        else:
            from reportlab.pdfbase.cidfonts import UnicodeCIDFont
            font = "MSung-Light"
            pdfmetrics.registerFont(UnicodeCIDFont(font))
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=46, rightMargin=46,
                            topMargin=52, bottomMargin=52, title="資管科專題期中進度審查申請表")
    content = []
    def text(value, size=11, heading=False):
        style = ParagraphStyle("body", fontName=font, fontSize=size, leading=size*1.6,
                               textColor="#003977" if heading else "#162d46", spaceAfter=7,
                               wordWrap="CJK", keepWithNext=heading)
        return Paragraph(escape(str(value)).replace("\n","<br/>"), style)
    def footer(c, _doc):
        c.setFont(font, 9)
        c.drawString(46, 28, f"康寧大學 資訊管理科    案件 #{team['id']}    第 {version} 版")
        c.drawRightString(548, 28, f"第 {c.getPageNumber()} 頁")
    form = st["form"]
    content.extend([text(f"{form['year']} 級畢業班專題製作 · 期中進度審查申請表",19,True),
                    text(TRACKS[form["track"]] + "　" + form["date"]),
                    text(team["topic"],16,True), text(team["name"]+"　指導老師　"+team["advisor"]),
                    text("組員　"+"、".join(m["name"]+"（"+m["student_id"]+"）" for m in team["members"]))])
    for role, key in KEYS.items():
        sig = st[key]
        path = str(Path(_upload_dir()) / sig["image"])
        w,h = ImageReader(path).getSize()
        scale = min(148/w, 52/h)
        img = Image(path, width=w*scale, height=h*scale, hAlign="LEFT")
        score = f"　評分 {sig['score']} 分" if key=="signature" else ""
        content.append(KeepTogether([Spacer(1,8),text(role+"　"+sig["by"]+score,13,True),
                                     text(sig["at"]+"　"+(sig.get("comment") or "未填評語")), img]))
    if st.get("committee"):
        content.append(text("審查小組評分　"+str(st["committee"]["score"])))
    if st.get("paper"):
        content.append(text("紙本收件　"+st["paper"]["by"]+"　"+st["paper"]["at"]))
    content.append(PageBreak())
    for key,label in FIELDS[form["track"]]:
        content.extend([text(label,15,True),text(form[key])])
    content.append(text("組員 GitHub 活動" if form["track"]=="software" else "組員工作分配",15,True))
    for member in team["members"]:
        content.extend([text(member["name"],12,True),text(form["member_"+member["student_id"]])])
    doc.build(content,onFirstPage=footer,onLaterPages=footer)
    buf.seek(0)
    return buf
