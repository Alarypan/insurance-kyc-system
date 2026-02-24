"""
生成KYC客户信息收集表Word文档
"""
import sys
sys.path.insert(0, "/Users/alarypan/Desktop/insurance-kyc-system")

from docx import Document
from docx.shared import Pt, RGBColor, Cm, Inches, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# 配色
BLUE = "003366"
LIGHT_BLUE = "D6E4F0"
WHITE = "FFFFFF"
GRAY_TEXT = RGBColor(128, 128, 128)
BLUE_RGB = RGBColor(0, 51, 102)
TEXT_RGB = RGBColor(51, 51, 51)


def set_cell_shading(cell, color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_styled_table(doc, title_num, title_text, headers, rows):
    """添加带样式的板块标题+表格"""
    # 板块标题
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(f"{title_num}、{title_text}")
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = BLUE_RGB

    # 表格
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 设置表格整体宽度
    tbl = table._tbl
    tbl_pr = tbl.tblPr if tbl.tblPr is not None else parse_xml(f'<w:tblPr {nsdecls("w")}/>')
    tbl_w = parse_xml(f'<w:tblW {nsdecls("w")} w:w="9360" w:type="dxa"/>')
    tbl_pr.append(tbl_w)

    # 列宽比例: 信息项20%, 填写内容45%, 提问话术35%
    col_widths = [1872, 4212, 3276]

    # 表头
    header_row = table.rows[0]
    for i, h in enumerate(headers):
        cell = header_row.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.size = Pt(10)
        run.font.bold = True
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, BLUE)
        cell.width = Emu(col_widths[i] * 914)

    # 数据行
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        bg = LIGHT_BLUE if r_idx % 2 == 0 else WHITE
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(9.5)
            run.font.color.rgb = TEXT_RGB
            cell.width = Emu(col_widths[c_idx] * 914)
            set_cell_shading(cell, bg)

            # 第一列加粗
            if c_idx == 0:
                run.font.bold = True

            # 第三列（提问话术）斜体
            if c_idx == 2:
                run.font.italic = True

    # 设置单元格边框和内边距
    for row in table.rows:
        for cell in row.cells:
            tc = cell._tc
            tcp = tc.get_or_add_tcPr()
            borders = parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                f'<w:top w:val="single" w:sz="4" w:color="B0B0B0"/>'
                f'<w:bottom w:val="single" w:sz="4" w:color="B0B0B0"/>'
                f'<w:left w:val="single" w:sz="4" w:color="B0B0B0"/>'
                f'<w:right w:val="single" w:sz="4" w:color="B0B0B0"/>'
                f'</w:tcBorders>'
            )
            tcp.append(borders)
            # 内边距
            mar = parse_xml(
                f'<w:tcMar {nsdecls("w")}>'
                f'<w:top w:w="60" w:type="dxa"/>'
                f'<w:bottom w:w="60" w:type="dxa"/>'
                f'<w:left w:w="100" w:type="dxa"/>'
                f'<w:right w:w="100" w:type="dxa"/>'
                f'</w:tcMar>'
            )
            tcp.append(mar)

    doc.add_paragraph()  # 间距


def main():
    doc = Document()

    # 页面设置
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.2)
        section.right_margin = Cm(2.2)

    # 设置默认样式
    style = doc.styles["Normal"]
    style.font.size = Pt(11)
    style.font.color.rgb = TEXT_RGB
    style.paragraph_format.line_spacing = 1.15

    # ============================================================
    # 封面区域
    # ============================================================
    # 主标题
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(40)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("家庭财务诊断 — 客户信息收集表")
    run.font.size = Pt(22)
    run.font.bold = True
    run.font.color.rgb = BLUE_RGB

    # 副标题
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(20)
    run = p.add_run("家庭财务医生专用 | 诊断式销售工具")
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(102, 102, 102)

    # 分隔线
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("━" * 50)
    run.font.color.rgb = RGBColor(180, 180, 180)
    run.font.size = Pt(8)

    # 代理人和客户信息
    info_lines = [
        "代理人姓名：__________________    日期：__________________",
        "客户姓名：__________________    面谈次数：第________次",
    ]
    for line in info_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(line)
        run.font.size = Pt(11)

    doc.add_paragraph()

    # 使用说明
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run(
        "使用说明：本表格配合「保险KYC客户分析系统」使用。代理人在与客户面谈时，"
        "按以下板块自然引导对话并记录关键信息。面谈结束后，将记录内容输入系统即可"
        "自动生成专业的家庭财务诊断报告。无需填满所有项目，记录越详细，AI分析越精准。"
    )
    run.font.size = Pt(9)
    run.font.italic = True
    run.font.color.rgb = GRAY_TEXT

    # ============================================================
    # 板块一：客户基本信息
    # ============================================================
    headers = ["信息项", "填写内容", "参考提问话术"]
    rows = [
        ["姓名", "", "\"方便告诉我怎么称呼您吗？\""],
        ["性别", "\u2610男  \u2610女", "（观察记录即可）"],
        ["年龄/出生年份", "____岁 / ______年", "\"您今年多大了？\" / \"您是哪年出生的？\""],
        ["职业/行业", "", "\"您目前主要从事什么工作呢？在哪个行业？\""],
        ["职位/角色", "", "\"您在公司里是什么角色呢？\""],
        ["企业类型", "\u2610私营 \u2610国企 \u2610外企 \u2610事业单位 \u2610自由职业 \u2610其他", "\"您是在体制内还是自己做生意呢？\""],
        ["是否企业主/股东", "\u2610是  \u2610否    持股比例：____%", "\"这个公司是您自己创办的吗？您占多少股份？\""],
        ["联系方式", "手机/微信：", "\"方便留一个微信或手机号吗？后续我把分析报告发给您\""],
    ]
    add_styled_table(doc, "一", "客户基本信息", headers, rows)

    # ============================================================
    # 板块二：家庭结构
    # ============================================================
    rows = [
        ["婚姻状况", "\u2610未婚  \u2610已婚  \u2610离异  \u2610丧偶", "\"您成家了吗？\""],
        ["配偶年龄", "____岁", "\"您太太/先生今年多大？\""],
        ["配偶职业及收入", "职业：________  年收入约____万", "\"您太太/先生在做什么工作呢？收入大概什么水平？\""],
        ["配偶社保情况", "\u2610有职工社保 \u2610居民医保 \u2610无", "\"她/他有交社保吗？\""],
        ["子女数量及年龄", "第1个：___岁  第2个：___岁  第3个：___岁", "\"您有几个孩子？分别多大了？\""],
        ["子女教育阶段", "\u2610学前 \u2610小学 \u2610初中 \u2610高中 \u2610大学 \u2610已工作", "\"孩子现在上几年级了？\""],
        ["子女教育规划", "\u2610国内公立 \u2610国内私立 \u2610将来出国 \u2610未定", "\"您对孩子将来的教育有什么打算？有考虑过送出去读书吗？\""],
        ["子女婚姻状况", "\u2610未婚  \u2610已婚  \u2610不适用", "\"孩子成家了吗？\""],
        ["父母年龄及健康", "父：___岁 健康：______\n母：___岁 健康：______", "\"父母身体还好吗？有什么慢性病吗？\""],
        ["父母是否需赡养", "\u2610需要  \u2610不需要  \u2610部分需要", "\"父母的养老您这边需要操心吗？他们有退休金吗？\""],
        ["父母医保情况", "\u2610有职工医保 \u2610新农合/居民医保 \u2610无", "\"父母有医保吗？\""],
    ]
    add_styled_table(doc, "二", "家庭结构", headers, rows)

    # ============================================================
    # 板块三：收入状况
    # ============================================================
    rows = [
        ["主要收入来源", "\u2610工资 \u2610经营收入 \u2610股权分红 \u2610其他：____", "\"您家庭的收入主要来自哪里？\""],
        ["客户本人年收入", "约________万元", "\"方便说一下大概的年收入水平吗？不需要精确，一个范围就行\""],
        ["配偶年收入", "约________万元", "\"您太太/先生一年大概能挣多少？\""],
        ["家庭年总收入", "约________万元", "\"这样算下来，你们家一年总收入大概在什么水平？\""],
        ["其他被动收入", "\u2610租金 \u2610投资收益 \u2610其他：____\n约________万/年", "\"除了工作收入，还有其他进项吗？比如房租、理财收益？\""],
        ["收入稳定性", "\u2610非常稳定 \u2610比较稳定 \u2610波动较大 \u2610不确定", "\"您这个收入是比较稳定的还是会有波动？\""],
        ["家庭年支出估算", "约________万元", "\"你们家一年大概花多少钱？包括日常生活、孩子教育这些\""],
        ["每月可支配结余", "约________元", "\"每个月除去各种花销，大概能剩下多少？\""],
    ]
    add_styled_table(doc, "三", "收入状况", headers, rows)

    # ============================================================
    # 板块四：资产状况
    # ============================================================
    rows = [
        ["房产数量", "________套", "\"你们家一共有几套房？\""],
        ["自住房产信息", "估值约____万\n贷款：\u2610有（月供____元，剩余____万） \u2610无", "\"你们住的这套房子大概值多少钱？还有贷款吗？\""],
        ["投资房产信息", "____套，估值约____万\n贷款：\u2610有 \u2610无", "\"除了自住的，还有投资的房产吗？大概什么行情？\""],
        ["车辆", "\u2610有（约____万） \u2610无\n贷款：\u2610有 \u2610无", "\"有车吗？还有车贷吗？\""],
        ["银行存款/现金", "约________万", "\"你们现在银行里大概有多少存款？活期定期都算上\""],
        ["理财产品", "\u2610银行理财 \u2610基金 \u2610股票 \u2610信托 \u2610其他\n合计约________万", "\"有买什么理财产品吗？基金、股票什么的？大概投了多少？\""],
        ["企业资产（如适用）", "企业估值约________万\n持股比例________%", "\"您的公司目前经营情况怎么样？估个值大概在什么水平？\""],
        ["其他资产", "如：古董、字画、贵金属等\n约________万", "\"还有什么其他值钱的东西吗？比如收藏品之类的？\""],
        ["净资产估算", "约________万元\n（资产总额 - 负债总额）", "（代理人自行计算）"],
    ]
    add_styled_table(doc, "四", "资产状况", headers, rows)

    # ============================================================
    # 板块五：负债状况
    # ============================================================
    rows = [
        ["房贷总额", "约____万  月供____元  剩余____年", "\"房贷还剩多少没还完？每个月月供多少？\""],
        ["车贷", "约________万  月供________元", "\"车贷还有吗？\""],
        ["经营贷款", "约________万", "\"做生意有贷过款吗？还欠着多少？\""],
        ["信用卡/消费贷", "约________万", "\"信用卡有大额的欠款吗？\""],
        ["民间借贷", "\u2610有（约____万） \u2610无", "\"有跟朋友或其他渠道借过钱吗？\""],
        ["对外担保", "\u2610有（约____万） \u2610无", "\"有给别人做过担保吗？\""],
        ["负债总额", "约________万元", "（代理人自行汇总）"],
        ["月还款总额", "约________元", "\"每个月固定要还的钱加起来大概多少？\""],
    ]
    add_styled_table(doc, "五", "负债状况", headers, rows)

    # ============================================================
    # 板块六：现有保险保障
    # ============================================================
    headers_ins = ["险种类型", "保障详情", "参考提问话术"]
    rows = [
        ["社保情况", "客户：\u2610职工社保 \u2610居民医保 \u2610无\n配偶：\u2610职工社保 \u2610居民医保 \u2610无", "\"你们夫妻俩都交社保了吗？是单位交的还是自己交的？\""],
        ["团体险（单位）", "\u2610有 \u2610无\n保障内容：__________", "\"单位有给你们买什么商业保险吗？\""],
        ["寿险", "\u2610有 保额____万 保至____岁\n\u2610无", "\"您有买过寿险吗？保额是多少？\""],
        ["重疾险", "\u2610有 保额________万\n\u2610无", "\"重疾险有吗？保多少万？\""],
        ["百万医疗", "\u2610有  \u2610无", "\"百万医疗险呢？就是住院能报销那种\""],
        ["意外险", "\u2610有 保额________万\n\u2610无", "\"意外险有吗？\""],
        ["年金险/教育金", "\u2610有 年缴________万\n\u2610无", "\"有给自己或孩子买过年金险、教育金之类的吗？\""],
        ["养老年金", "\u2610有 年缴________万\n\u2610无", "\"有专门准备养老的保险吗？\""],
        ["增额终身寿", "\u2610有 保额________万\n\u2610无", "\"有买过增额终身寿吗？\""],
        ["对保单满意度", "\u2610很满意 \u2610还行 \u2610不太了解 \u2610不满意", "\"您之前买的这些保险，自己觉得保障够吗？\""],
        ["每年保费支出", "约________万元", "\"你们家一年花在保险上的钱大概多少？\""],
    ]
    add_styled_table(doc, "六", "现有保险保障", headers_ins, rows)

    # ============================================================
    # 板块七：风险偏好与核心关切
    # ============================================================
    rows = [
        ["投资风格", "\u2610保守型（求稳，不能亏）\n\u2610稳健型（能接受小幅波动）\n\u2610积极型（追求高收益）", "\"如果做投资，您是偏稳妥的还是愿意冒一些风险？\""],
        ["对保险的态度", "\u2610非常认可 \u2610有一定认知\n\u2610觉得没必要 \u2610不太了解", "\"您平时对保险这个东西是怎么看的？\""],
        ["最担心的事情\n（可多选）", "\u2610自己或家人生大病 \u2610意外事故\n\u2610收入中断 \u2610子女教育费用\n\u2610养老 \u2610财富传承\n\u2610企业风险波及家庭 \u2610婚姻变故影响资产\n\u2610通货膨胀 \u2610税务问题\n\u2610其他：__________", "\"如果说有一件事让您最睡不好觉的，会是什么？\"\n\"您觉得目前家庭面临的最大的不确定性是什么？\""],
        ["近期规划或变化", "", "\"最近有什么大的打算吗？比如换工作、买房、孩子升学这些？\""],
        ["对传承的想法", "\u2610还没想过 \u2610有初步想法 \u2610已有安排", "\"您有想过将来怎么把财富留给下一代吗？\"\n\"有立过遗嘱或做过信托安排吗？\""],
        ["企业与家庭\n资产分离", "\u2610已分离 \u2610未分离 \u2610不确定 \u2610不适用", "\"您做生意的钱和家里的钱是分开的吗？有没有用过家里的房子做过抵押？\""],
    ]
    add_styled_table(doc, "七", "风险偏好与核心关切", headers, rows)

    # ============================================================
    # 板块八：补充记录区
    # ============================================================
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run("八、面谈记录与补充说明")
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = BLUE_RGB

    notes_sections = [
        ("1. 客户的原话记录", "尽量原文记录关键表述，有助于AI精准分析", 5),
        ("2. 客户的情绪/态度观察", "如：对某个话题特别敏感、回避某些问题等", 3),
        ("3. 本次未聊到的话题", "下次面谈需补充的信息", 3),
        ("4. 代理人初步判断与备注", "对客户需求的初步判断和后续跟进计划", 3),
    ]

    for title, hint, lines in notes_sections:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(title)
        run.font.size = Pt(11)
        run.font.bold = True
        run.font.color.rgb = BLUE_RGB

        p2 = doc.add_paragraph()
        p2.paragraph_format.space_after = Pt(2)
        run2 = p2.add_run(f"（{hint}）")
        run2.font.size = Pt(9)
        run2.font.italic = True
        run2.font.color.rgb = GRAY_TEXT

        # 用虚线框的表格模拟填写区
        table = doc.add_table(rows=1, cols=1)
        cell = table.rows[0].cells[0]
        cell.text = ""
        for i in range(lines):
            pp = cell.add_paragraph() if i > 0 else cell.paragraphs[0]
            pp.paragraph_format.space_after = Pt(6)
            rr = pp.add_run("_" * 85)
            rr.font.size = Pt(9)
            rr.font.color.rgb = RGBColor(200, 200, 200)

        # 虚线边框
        tc = cell._tc
        tcp = tc.get_or_add_tcPr()
        borders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="dashed" w:sz="4" w:color="B0B0B0"/>'
            f'<w:bottom w:val="dashed" w:sz="4" w:color="B0B0B0"/>'
            f'<w:left w:val="dashed" w:sz="4" w:color="B0B0B0"/>'
            f'<w:right w:val="dashed" w:sz="4" w:color="B0B0B0"/>'
            f'</w:tcBorders>'
        )
        tcp.append(borders)
        mar = parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            f'<w:top w:w="80" w:type="dxa"/>'
            f'<w:bottom w:w="80" w:type="dxa"/>'
            f'<w:left w:w="120" w:type="dxa"/>'
            f'<w:right w:w="120" w:type="dxa"/>'
            f'</w:tcMar>'
        )
        tcp.append(mar)

        doc.add_paragraph()

    # ============================================================
    # 页脚声明
    # ============================================================
    doc.add_paragraph()
    # 分隔线
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("━" * 50)
    run.font.color.rgb = RGBColor(200, 200, 200)
    run.font.size = Pt(8)

    footer_lines = [
        "本表格由「家庭财务医生」团队设计，配合保险KYC客户分析系统使用",
        "收集的客户信息仅用于家庭财务诊断分析，请妥善保管，保护客户隐私",
    ]
    for line in footer_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(line)
        run.font.size = Pt(8)
        run.font.color.rgb = GRAY_TEXT

    # 保存
    output_path = "/Users/alarypan/Desktop/insurance-kyc-system/KYC客户信息收集表.docx"
    doc.save(output_path)
    print(f"文档已生成: {output_path}")


if __name__ == "__main__":
    main()
