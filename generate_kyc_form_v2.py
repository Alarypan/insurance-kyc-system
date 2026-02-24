"""
KYC客户信息收集表 V2 - 基于深度研究报告八维KYC框架重新设计
理论依据：《高净值人群家族财富管理深度研究报告》第十三章 13.1节
技术对接：insurance-kyc-system 三阶段AI分析引擎
"""
import sys
sys.path.insert(0, "/Users/alarypan/Desktop/insurance-kyc-system")

from docx import Document
from docx.shared import Pt, RGBColor, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# ====== 配色体系 ======
NAVY = "1B3A5C"
BLUE = "2E5D8C"
LIGHT_BLUE = "E8F0F8"
ACCENT = "C4A962"  # 金色点缀
WHITE = "FFFFFF"
WARM_GRAY = "F7F5F2"

NAVY_RGB = RGBColor(0x1B, 0x3A, 0x5C)
BLUE_RGB = RGBColor(0x2E, 0x5D, 0x8C)
TEXT_RGB = RGBColor(0x33, 0x33, 0x33)
GRAY_RGB = RGBColor(0x88, 0x88, 0x88)
ACCENT_RGB = RGBColor(0xC4, 0xA9, 0x62)
LIGHT_TEXT = RGBColor(0x66, 0x66, 0x66)


def set_shading(cell, color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_borders(cell, color="C0C0C0", style="single", sz="4"):
    tcp = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="{style}" w:sz="{sz}" w:color="{color}"/>'
        f'<w:bottom w:val="{style}" w:sz="{sz}" w:color="{color}"/>'
        f'<w:left w:val="{style}" w:sz="{sz}" w:color="{color}"/>'
        f'<w:right w:val="{style}" w:sz="{sz}" w:color="{color}"/>'
        f'</w:tcBorders>'
    )
    tcp.append(borders)
    mar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="60" w:type="dxa"/>'
        f'<w:bottom w:w="60" w:type="dxa"/>'
        f'<w:left w:w="100" w:type="dxa"/>'
        f'<w:right w:w="100" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcp.append(mar)


def add_section_title(doc, num, title, subtitle=None):
    """添加板块标题（带金色装饰线）"""
    # 金色装饰线
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run("━" * 60)
    run.font.size = Pt(6)
    run.font.color.rgb = ACCENT_RGB

    # 标题
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(f"维度{num}")
    run.font.size = Pt(10)
    run.font.color.rgb = ACCENT_RGB
    run.font.bold = True
    run2 = p.add_run(f"  {title}")
    run2.font.size = Pt(15)
    run2.font.color.rgb = NAVY_RGB
    run2.font.bold = True

    # 副标题/理论依据
    if subtitle:
        p2 = doc.add_paragraph()
        p2.paragraph_format.space_before = Pt(0)
        p2.paragraph_format.space_after = Pt(8)
        run = p2.add_run(subtitle)
        run.font.size = Pt(8.5)
        run.font.italic = True
        run.font.color.rgb = LIGHT_TEXT


def add_table(doc, headers, rows, col_widths_pct=None):
    """添加专业表格"""
    ncols = len(headers)
    table = doc.add_table(rows=1 + len(rows), cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 表头
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.size = Pt(9.5)
        run.font.bold = True
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_shading(cell, NAVY)
        set_borders(cell, NAVY)

    # 数据行
    for r_idx, row_data in enumerate(rows):
        bg = LIGHT_BLUE if r_idx % 2 == 0 else WHITE
        for c_idx, val in enumerate(row_data):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.size = Pt(9)
            run.font.color.rgb = TEXT_RGB
            set_shading(cell, bg)
            set_borders(cell)
            # 第一列加粗
            if c_idx == 0:
                run.font.bold = True
                run.font.color.rgb = NAVY_RGB
            # 最后一列（话术列）斜体灰色
            if c_idx == ncols - 1 and ncols >= 3:
                run.font.italic = True
                run.font.color.rgb = LIGHT_TEXT
                run.font.size = Pt(8.5)

    doc.add_paragraph()


def add_note_area(doc, title, hint, lines=4):
    """添加开放式记录区"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(title)
    run.font.size = Pt(10.5)
    run.font.bold = True
    run.font.color.rgb = BLUE_RGB

    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(2)
    run2 = p2.add_run(f"({hint})")
    run2.font.size = Pt(8)
    run2.font.italic = True
    run2.font.color.rgb = GRAY_RGB

    table = doc.add_table(rows=1, cols=1)
    cell = table.rows[0].cells[0]
    cell.text = ""
    for i in range(lines):
        pp = cell.add_paragraph() if i > 0 else cell.paragraphs[0]
        pp.paragraph_format.space_after = Pt(6)
        rr = pp.add_run("_" * 90)
        rr.font.size = Pt(8)
        rr.font.color.rgb = RGBColor(200, 200, 200)
    set_borders(cell, "B0B0B0", "dashed")
    doc.add_paragraph()


def main():
    doc = Document()

    # 页面设置
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(1.8)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    style = doc.styles["Normal"]
    style.font.size = Pt(10.5)
    style.font.color.rgb = TEXT_RGB
    style.paragraph_format.line_spacing = 1.15

    H = ["信息项", "填写内容", "沟通话术参考"]

    # ============================================================
    # 封面
    # ============================================================
    for _ in range(3):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("━" * 30)
    run.font.color.rgb = ACCENT_RGB
    run.font.size = Pt(8)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("KYC 客户深度信息收集表")
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = NAVY_RGB

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run("高净值客户家庭财务诊断专用")
    run.font.size = Pt(13)
    run.font.color.rgb = BLUE_RGB

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("━" * 30)
    run.font.color.rgb = ACCENT_RGB
    run.font.size = Pt(8)

    doc.add_paragraph()

    # 理论框架说明
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(16)
    run = p.add_run(
        "本表基于「八维KYC深度信息采集框架」设计\n"
        "理论依据：《高净值人群家族财富管理深度研究报告》第十三章\n"
        "数据对接：保险KYC客户分析系统（三阶段AI诊断引擎）"
    )
    run.font.size = Pt(9)
    run.font.color.rgb = LIGHT_TEXT
    run.font.italic = True

    doc.add_paragraph()

    # 代理人信息
    info_lines = [
        "顾问姓名：__________________    工号/团队：__________________",
        "客户姓名：__________________    面谈日期：______年______月______日",
        "面谈场景：\u2610 首次面谈  \u2610 第____次跟进  \u2610 年度回顾    面谈时长：约____分钟",
    ]
    for line in info_lines:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(line)
        run.font.size = Pt(10)

    doc.add_paragraph()

    # 使用说明
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    run = p.add_run(
        "【使用指引】本表依据深度KYC八维信息采集框架设计，覆盖客户画像提取、风险缺口测算、"
        "方案策略生成三阶段AI分析所需的全部信息维度。面谈中按维度自然引导对话，记录关键信息。"
        "面谈结束后将记录内容输入系统即可自动生成专业诊断报告。"
        "标注 [*] 的为核心必填项，其余根据面谈深度灵活采集。"
    )
    run.font.size = Pt(8.5)
    run.font.italic = True
    run.font.color.rgb = GRAY_RGB

    # ============================================================
    # 维度一：客户基本信息
    # ============================================================
    add_section_title(doc, "一", "客户基本信息",
                      "对应KYC框架第一板块 → AI Stage1: client_profile 字段提取")

    rows = [
        ["[*] 姓名", "", "\"方便告诉我怎么称呼您？\""],
        ["性别", "\u2610 男  \u2610 女", "（观察记录）"],
        ["[*] 年龄/出生年", "____岁 / ______年", "\"您是哪年出生的？\""],
        ["[*] 职业/行业", "", "\"您目前从事什么行业？具体做什么工作？\""],
        ["职位/角色", "\u2610 企业主 \u2610 高管 \u2610 专业人士\n\u2610 自由职业 \u2610 已退休 \u2610 其他", "\"您在公司里是什么角色？\""],
        ["企业类型", "\u2610 私营 \u2610 国企 \u2610 外企 \u2610 合伙\n\u2610 事业单位 \u2610 自由职业", "\"您是自己做还是在公司上班？\""],
        ["[*] 是否企业主/股东", "\u2610 是  \u2610 否\n持股比例：____%  企业员工数：____人", "\"公司是您创办的吗？占多少股份？\""],
        ["教育背景", "\u2610 高中及以下 \u2610 本科 \u2610 硕士 \u2610 博士\n\u2610 海外学历    院校：__________", "\"您是在哪儿读的大学？\""],
        ["健康状况", "\u2610 良好 \u2610 一般 \u2610 有慢性病：______\n近期是否住院：\u2610 否 \u2610 是", "\"您身体一直都还好吧？有定期体检的习惯吗？\""],
        ["国籍/身份", "\u2610 中国公民 \u2610 双重国籍 \u2610 永居身份\n国家/地区：__________", "\"您有海外身份吗？\""],
        ["联系方式", "手机/微信：__________", "\"方便留个微信吗？后续报告发给您\""],
    ]
    add_table(doc, H, rows)

    # ============================================================
    # 维度二：家庭结构与关系
    # ============================================================
    add_section_title(doc, "二", "家庭结构与关系",
                      "对应KYC框架第二板块 → AI Stage1: family_structure 字段提取")

    rows = [
        ["[*] 婚姻状况", "\u2610 未婚 \u2610 已婚（初婚）\u2610 再婚\n\u2610 离异 \u2610 丧偶", "\"您成家了吗？\""],
        ["婚前协议", "\u2610 有 \u2610 无 \u2610 不适用", "\"当时有签过婚前协议吗？\"（敏感话题，视关系深度决定是否询问）"],
        ["[*] 配偶年龄", "____岁", "\"您太太/先生今年多大？\""],
        ["配偶职业及收入", "职业：________\n年收入约____万", "\"她/他在做什么工作？收入大概什么水平？\""],
        ["配偶社保/保险", "\u2610 职工社保 \u2610 居民医保 \u2610 无\n商业保险：\u2610 有 \u2610 无", "\"她/他有社保吗？买过商业保险吗？\""],
        ["[*] 子女数量及年龄", "第1个：___岁（\u2610男 \u2610女）\n第2个：___岁（\u2610男 \u2610女）\n第3个：___岁（\u2610男 \u2610女）", "\"您有几个孩子？分别多大了？\""],
        ["子女教育阶段", "\u2610 学前 \u2610 小学 \u2610 初中 \u2610 高中\n\u2610 大学 \u2610 研究生 \u2610 已工作", "\"孩子现在上几年级了？\""],
        ["[*] 教育规划方向", "\u2610 国内公立 \u2610 国内私立/国际学校\n\u2610 计划出国留学（目标国家：______）\n\u2610 未定", "\"对孩子将来的教育有什么打算？有考虑出国吗？\""],
        ["子女婚姻状况", "\u2610 未婚 \u2610 已婚 \u2610 不适用", "\"孩子成家了吗？\""],
        ["父母年龄及健康", "父：___岁 健康：______\n母：___岁 健康：______", "\"父母身体还好吗？有什么慢性病吗？\""],
        ["父母赡养需求", "\u2610 需要（\u2610经济 \u2610照料 \u2610两者）\n\u2610 不需要 \u2610 部分需要", "\"父母养老您这边需要操心吗？有退休金吗？\""],
        ["父母医保", "\u2610 职工医保 \u2610 居民医保/新农合 \u2610 无", "\"父母有医保吗？\""],
        ["特殊家庭成员", "\u2610 无 \u2610 有（说明：__________）", "\"家里有需要特别照顾的人吗？\""],
    ]
    add_table(doc, H, rows)

    # ============================================================
    # 维度三：收入来源与财务状况
    # ============================================================
    add_section_title(doc, "三", "收入来源与财务状况",
                      "对应KYC框架第三板块 → AI Stage1: income_sources + Stage2: analysis_basis")

    rows = [
        ["[*] 主要收入来源", "\u2610 工资薪金 \u2610 企业经营利润\n\u2610 股权分红 \u2610 投资收益\n\u2610 其他：__________", "\"您家庭收入主要来自哪里？\""],
        ["[*] 客户本人年收入", "约________万元", "\"方便说一下大概年收入水平吗？一个范围就行\""],
        ["配偶年收入", "约________万元", "\"您太太/先生一年大概挣多少？\""],
        ["[*] 家庭年总收入", "约________万元", "\"这样算下来你们家年总收入大概什么水平？\""],
        ["被动收入", "\u2610 租金收入：约____万/年\n\u2610 理财/分红：约____万/年\n\u2610 其他：____万/年", "\"除了工作收入，还有其他进项吗？比如房租、分红？\""],
        ["[*] 收入稳定性", "\u2610 非常稳定（固定薪资为主）\n\u2610 较稳定（有一定波动）\n\u2610 波动较大（与经营/市场挂钩）", "\"您这个收入是比较稳定的还是会有波动？\""],
        ["家庭年支出估算", "约________万元\n其中教育支出约____万", "\"你们家一年大概花多少？包括日常、教育这些\""],
        ["年度结余/储蓄率", "约________万元\n储蓄率约____%", "\"每年大概能攒下多少钱？\""],
    ]
    add_table(doc, H, rows)

    # ============================================================
    # 维度四：资产全景
    # ============================================================
    add_section_title(doc, "四", "资产全景",
                      "对应KYC框架第四板块 → AI Stage1: assets_liabilities + Stage2: net_worth")

    rows = [
        ["[*] 房产（自住）", "估值约____万\n贷款：\u2610 有（月供____元，剩余____万）\u2610 无", "\"你们住的房子大概值多少钱？还有贷款吗？\""],
        ["房产（投资）", "____套，估值合计约____万\n租金收入约____万/年", "\"除了自住的，还有投资的房产吗？\""],
        ["车辆", "\u2610 有（约____万）\u2610 无\n车贷：\u2610 有 \u2610 无", "\"有车吗？还有车贷吗？\""],
        ["[*] 银行存款/现金", "约________万", "\"银行里大概有多少存款？活期定期都算\""],
        ["理财与投资", "\u2610 银行理财：约____万\n\u2610 基金：约____万\n\u2610 股票：约____万\n\u2610 信托/私募：约____万\n\u2610 其他：约____万", "\"有买什么理财产品吗？基金股票呢？\""],
        ["企业股权资产", "企业估值约________万\n持股____% ≈ ____万\n是否有变现/上市计划：\u2610 有 \u2610 无", "\"您的公司估个值大概什么水平？有上市或出售的打算吗？\""],
        ["海外资产", "\u2610 无\n\u2610 有：\u2610海外房产 \u2610海外金融账户\n  \u2610海外企业 \u2610其他\n  合计约____万", "\"有海外的资产吗？比如境外的房产、账户？\""],
        ["另类资产", "\u2610 无\n\u2610 有：\u2610艺术品/收藏 \u2610贵金属\n  \u2610加密货币 \u2610其他\n  合计约____万", "\"有什么收藏品之类的值钱东西吗？\""],
        ["净资产估算", "约________万元\n（总资产 - 总负债）", "（顾问自行计算汇总）"],
    ]
    add_table(doc, H, rows)

    # ============================================================
    # 维度四（续）：负债与或有负债
    # ============================================================
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run("  负债与或有负债明细")
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = BLUE_RGB

    rows = [
        ["房贷", "总额约____万  月供____元  剩余____年", "\"房贷还剩多少？月供多少？\""],
        ["车贷", "约____万  月供____元", "\"车贷还有吗？\""],
        ["经营贷款", "约________万\n抵押物：__________", "\"做生意有贷过款吗？用什么做的抵押？\""],
        ["信用卡/消费贷", "约________万", "\"信用卡有大额欠款吗？\""],
        ["民间借贷", "\u2610 有（约____万）\u2610 无", "\"有跟朋友借过钱吗？\""],
        ["[*] 对外担保", "\u2610 有（约____万 为谁：______）\n\u2610 无", "\"有给别人做过担保吗？这个很重要\""],
        ["负债合计", "约________万  月还款总额约________元", "（顾问汇总计算）"],
    ]
    add_table(doc, H, rows)

    # ============================================================
    # 维度五：现有保险与保障
    # ============================================================
    add_section_title(doc, "五", "现有保险与保障",
                      "对应KYC框架第五板块 → AI Stage1: existing_coverage + Stage2: Gap Analysis")

    H5 = ["险种", "保障详情", "沟通话术参考"]
    rows = [
        ["社保", "客户：\u2610 职工社保 \u2610 居民医保 \u2610 无\n配偶：\u2610 职工社保 \u2610 居民医保 \u2610 无", "\"你们夫妻都交社保了吗？\""],
        ["团体险（单位）", "\u2610 有（内容：________）\u2610 无 \u2610 不清楚", "\"单位有给你们买商业保险吗？\""],
        ["[*] 寿险", "\u2610 有 保额____万 类型：\u2610定期 \u2610终身\n  保至____岁 年缴____元\n\u2610 无", "\"您有买过寿险吗？保额多少？\""],
        ["[*] 重疾险", "\u2610 有 保额____万 年缴____元\n  是否含轻/中症：\u2610 是 \u2610 否\n\u2610 无", "\"重疾险有吗？保多少万？\""],
        ["百万医疗", "\u2610 有（保司：______）\u2610 无", "\"百万医疗险呢？住院能报销那种\""],
        ["意外险", "\u2610 有 保额____万 \u2610 无", "\"意外险有吗？\""],
        ["年金/教育金", "\u2610 有 年缴____万 已缴____年\n\u2610 无", "\"有给自己或孩子买过年金、教育金吗？\""],
        ["养老年金", "\u2610 有 年缴____万 预计领取____岁起\n\u2610 无", "\"有专门准备养老的保险吗？\""],
        ["增额终身寿", "\u2610 有 保额____万 年缴____万\n\u2610 无", "\"有买过增额终身寿吗？\""],
        ["财产/责任险", "\u2610 有（类型：______）\u2610 无", "\"房子、车以外，有其他财产险或责任险吗？\""],
        ["每年保费总支出", "约________万元", "\"你们家一年花在保险上的钱大概多少？\""],
        ["对现有保障满意度", "\u2610 很满意 \u2610 还行 \u2610 不太了解\n\u2610 觉得不够 \u2610 不满意", "\"您觉得目前的保障够吗？\""],
    ]
    add_table(doc, H5, rows)

    # ============================================================
    # 维度六：风险偏好与投资态度
    # ============================================================
    add_section_title(doc, "六", "风险偏好与投资态度",
                      "对应KYC框架第六板块 → AI Stage1: risk_preference")

    rows = [
        ["[*] 投资风格", "\u2610 保守型（绝不能亏，安全第一）\n\u2610 稳健型（能接受小幅波动）\n\u2610 平衡型（追求收益与风险平衡）\n\u2610 积极型（愿意承受较大波动）", "\"如果做投资，您是偏稳妥的还是愿意冒一些风险？\""],
        ["投资经验", "\u2610 很少投资 \u2610 只买理财/基金\n\u2610 有股票经验 \u2610 参与过私募/信托\n\u2610 有海外投资经验", "\"您平时会做些什么投资？\""],
        ["投资教训", "", "\"投资上有过什么印象深刻的经历吗？\"（了解风险认知深度）"],
        ["[*] 对保险的态度", "\u2610 非常认可（主动配置）\n\u2610 有一定认知（愿意了解）\n\u2610 觉得没必要（需要引导）\n\u2610 不太了解（需要教育）", "\"您对保险这个东西怎么看？\""],
        ["信息获取偏好", "\u2610 偏好面对面沟通\n\u2610 喜欢看数据报告\n\u2610 愿意听案例故事\n\u2610 希望简明扼要", "（观察判断客户沟通风格，调整后续沟通策略）"],
    ]
    add_table(doc, H, rows)

    # ============================================================
    # 维度七：核心关切与人生目标
    # ============================================================
    add_section_title(doc, "七", "核心关切与人生目标",
                      "对应KYC框架第七板块 → AI Stage1: core_concerns + Stage3: action_plan")

    rows = [
        ["[*] 最担心的事\n（可多选标序号）",
         "\u2610 自己或家人生大病\n\u2610 意外事故/突发状况\n\u2610 收入中断/企业经营风险\n\u2610 子女教育费用不足\n\u2610 养老生活质量下降\n\u2610 财富传承（留给下一代）\n\u2610 企业债务波及家庭资产\n\u2610 婚姻变故影响资产\n\u2610 通货膨胀/资产缩水\n\u2610 税务风险\n\u2610 其他：__________",
         "\"如果说有一件事让您最不安的，会是什么？\"\n\"目前家庭面临的最大不确定性是什么？\""],
        ["近期重大规划", "\u2610 购房/换房 \u2610 子女升学/出国\n\u2610 创业/扩大经营 \u2610 退休规划\n\u2610 移民/海外身份 \u2610 其他：______", "\"最近有什么大的打算吗？比如买房、孩子升学？\""],
        ["退休期望", "计划退休年龄：____岁\n退休后期望月支出：____万\n期望退休生活：__________", "\"您想什么时候退休？退休后想过什么样的生活？\""],
        ["[*] 企业与家庭\n资产隔离", "\u2610 已完全分离\n\u2610 基本分离\n\u2610 未分离（有混用）\n\u2610 不确定\n\u2610 不适用", "\"做生意的钱和家里的钱是分开的吗？\n有用家里房子做过抵押吗？\""],
    ]
    add_table(doc, H, rows)

    # ============================================================
    # 维度八：传承规划意愿
    # ============================================================
    add_section_title(doc, "八", "传承规划与法律安排",
                      "对应KYC框架第八板块 → AI Stage3: inheritance_planning + marriage_risk_protection")

    rows = [
        ["传承意识阶段", "\u2610 从未想过\n\u2610 有初步想法但未行动\n\u2610 正在考虑中\n\u2610 已有初步安排\n\u2610 已有完善体系", "\"您有想过将来怎么把财富留给下一代吗？\""],
        ["遗嘱", "\u2610 已立（\u2610自书 \u2610公证 \u2610律师见证）\n\u2610 未立", "\"方便问一下，您立过遗嘱吗？\"（敏感话题，视信任度）"],
        ["信托", "\u2610 已设立家族信托（管辖地：______）\n\u2610 了解但未设立\n\u2610 不了解", "\"有听说过家族信托吗？有考虑过吗？\""],
        ["保险金信托", "\u2610 已设立 \u2610 了解有兴趣\n\u2610 不了解", "\"保险金信托您听说过吗？\""],
        ["接班人安排", "\u2610 有明确安排\n\u2610 在培养中（子女在企业任职）\n\u2610 考虑聘请职业经理人\n\u2610 未考虑\n\u2610 不适用", "\"您有考虑过企业将来由谁来接手吗？\""],
        ["对子女财富观培养", "\u2610 很重视，有具体行动\n\u2610 有意识但还没开始\n\u2610 没特别想过", "\"您平时会跟孩子聊关于钱的话题吗？\""],
        ["慈善/公益意愿", "\u2610 有系统慈善活动\n\u2610 偶尔捐赠\n\u2610 暂无", "\"您有参与慈善活动的习惯吗？\""],
    ]
    add_table(doc, H, rows)

    # ============================================================
    # 附加模块：企业主专项（条件适用）
    # ============================================================
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run("━" * 60)
    run.font.size = Pt(6)
    run.font.color.rgb = ACCENT_RGB

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run("附加模块")
    run.font.size = Pt(10)
    run.font.color.rgb = ACCENT_RGB
    run.font.bold = True
    run2 = p.add_run("  企业主专项信息（仅企业主/股东填写）")
    run2.font.size = Pt(15)
    run2.font.color.rgb = NAVY_RGB
    run2.font.bold = True

    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(8)
    run = p2.add_run("对应 → AI Stage3: business_owner_advice 模块。若客户非企业主可跳过。")
    run.font.size = Pt(8.5)
    run.font.italic = True
    run.font.color.rgb = LIGHT_TEXT

    rows = [
        ["企业基本情况", "行业：________  成立____年\n年营收约____万  净利润约____万\n员工人数：____人", "\"公司经营几年了？大概什么规模？\""],
        ["股权结构", "股东人数：____人\n客户持股：____%\n有无股权代持：\u2610 有 \u2610 无", "\"公司股东有几个人？有代持的情况吗？\""],
        ["公司负债情况", "银行贷款：约____万\n客户个人担保：\u2610 有 \u2610 无\n用个人资产抵押：\u2610 有 \u2610 无", "\"公司有贷款吗？您个人有给公司做担保吗？\""],
        ["关键人风险", "\u2610 企业高度依赖本人\n\u2610 有核心管理团队\n\u2610 已培养接班团队", "\"如果您有一段时间不在公司，公司能正常运转吗？\""],
        ["企业/家庭资产混同", "\u2610 个人账户与公司账户有资金往来\n\u2610 个人房产为公司贷款做抵押\n\u2610 以个人名义为公司签担保\n\u2610 以上都无", "\"平时有用个人卡走公司的账吗？\n家里的房子有给公司做抵押吗？\""],
        ["企业传承计划", "\u2610 子女接班 \u2610 职业经理人\n\u2610 出售/上市退出 \u2610 未定", "\"您打算将来让孩子接手，还是有其他想法？\""],
    ]
    add_table(doc, H, rows)

    # ============================================================
    # 面谈观察与跟进计划
    # ============================================================
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(20)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run("━" * 60)
    run.font.size = Pt(6)
    run.font.color.rgb = ACCENT_RGB

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run("记录区")
    run.font.size = Pt(10)
    run.font.color.rgb = ACCENT_RGB
    run.font.bold = True
    run2 = p.add_run("  面谈观察与跟进计划")
    run2.font.size = Pt(15)
    run2.font.color.rgb = NAVY_RGB
    run2.font.bold = True

    add_note_area(doc, "1. 客户原话记录",
                  "记录客户的关键原话，有助于AI精准捕捉情感倾向和真实需求", 5)
    add_note_area(doc, "2. 情绪与态度观察",
                  "对话中客户对哪些话题特别敏感/回避/兴奋？决策风格是果断还是犹豫？", 3)
    add_note_area(doc, "3. 客户心理特征判断",
                  "控制欲强弱、风险感知方式、对财富的情感态度、信任建立进度", 3)
    add_note_area(doc, "4. 本次未涉及/需补充的话题",
                  "下次面谈需要深入的维度和话题", 3)
    add_note_area(doc, "5. 顾问初步判断与跟进计划",
                  "对客户核心需求的初步判断、建议的产品方向、下次面谈时间和议题", 4)

    # ============================================================
    # 信息完整度自评
    # ============================================================
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run("信息完整度自评（顾问填写）")
    run.font.size = Pt(11)
    run.font.bold = True
    run.font.color.rgb = NAVY_RGB

    dims = [
        "维度一 客户基本信息", "维度二 家庭结构", "维度三 收入财务",
        "维度四 资产负债", "维度五 保险保障", "维度六 风险偏好",
        "维度七 核心关切", "维度八 传承规划"
    ]
    table = doc.add_table(rows=len(dims) + 1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    headers_eval = ["信息维度", "完整度", "缺失关键项", "补充计划"]
    for i, h in enumerate(headers_eval):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.size = Pt(9)
        run.font.bold = True
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_shading(cell, NAVY)
        set_borders(cell, NAVY)

    for r_idx, dim in enumerate(dims):
        bg = LIGHT_BLUE if r_idx % 2 == 0 else WHITE
        row = table.rows[r_idx + 1]
        vals = [dim, "\u2610充分 \u2610一般 \u2610不足", "", ""]
        for c_idx, val in enumerate(vals):
            cell = row.cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(val)
            run.font.size = Pt(8.5)
            run.font.color.rgb = TEXT_RGB
            if c_idx == 0:
                run.font.bold = True
                run.font.color.rgb = NAVY_RGB
            set_shading(cell, bg)
            set_borders(cell)

    doc.add_paragraph()

    # ============================================================
    # 页脚
    # ============================================================
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("━" * 50)
    run.font.color.rgb = RGBColor(200, 200, 200)
    run.font.size = Pt(6)

    footer_lines = [
        "本表基于「八维KYC深度信息采集框架」设计，配合保险KYC客户分析系统使用",
        "理论依据：《高净值人群家族财富管理深度研究报告》第十三章",
        "收集的客户信息仅用于家庭财务诊断分析，请严格保护客户隐私",
    ]
    for line in footer_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(1)
        run = p.add_run(line)
        run.font.size = Pt(7.5)
        run.font.color.rgb = GRAY_RGB

    # 保存
    output = "/Users/alarypan/Desktop/insurance-kyc-system/KYC客户深度信息收集表_V2.docx"
    doc.save(output)
    print(f"文档已生成: {output}")


if __name__ == "__main__":
    main()
