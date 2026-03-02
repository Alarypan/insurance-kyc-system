"""
Word 报告生成器（增强版）
生成专业排版的家庭财富健康诊断报告
包含可视化图表、风险预警和改善建议
"""

import io
from datetime import datetime
from typing import Dict, List, Any, Optional

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm, Emu, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

from .visualization_engine import VisualizationEngine
from .risk_predictor import RiskPredictor
from .data_references import DATA_SOURCES_SUMMARY, LEGAL_REFERENCES, HNW_ASSET_BENCHMARK
from .static_content import (
    HEALTH_DIMENSIONS, KYC_METHODOLOGY_TEXT, KYC_THREE_STAGES,
    RJQS_DIMENSIONS, RJQS_INTRO_TEXT, ENTERPRISE_RISK_INTRO, ENTERPRISE_RISK_PATHS,
    INSURANCE_TOOL_COMPARISON, TRUST_TOOL_COMPARISON, TRUST_INTRO_TEXT,
    RISK_METHODOLOGY, SERVICE_COMMITMENT, PRIVACY_STATEMENT, REPORT_VALIDITY,
    INDUSTRY_BENCHMARK_INTRO, BENCHMARK_COMPARISON_NOTE,
    # 新增导入
    COMPLIANCE_STATEMENT, ADVISOR_INFO_TEMPLATE, REPORT_VALIDITY_EXTENDED,
    HEALTH_OVERVIEW_INTRO, TOP5_FINDINGS_TITLE, TOP3_RISKS_TITLE, 
    TOP3_RECOMMENDATIONS_TITLE, OVERALL_ASSESSMENT_TITLE,
    FINANCIAL_STATUS_INTRO, ASSET_ALLOCATION_DESC, INCOME_EXPENSE_DESC,
    FAMILY_MEMBERS_INTRO, MEMBER_SECTION_TITLES,
    RISK_WARNING_INTRO, RISK_DASHBOARD_DESC, IMPROVEMENT_SUGGESTIONS_INTRO
)


# ==================== 标准报告配色方案 ====================
COLOR_PRIMARY = RGBColor(0, 51, 102)      # 深蓝
COLOR_SECONDARY = RGBColor(51, 102, 153)  # 中蓝
COLOR_TEXT = RGBColor(51, 51, 51)         # 深灰正文
COLOR_LIGHT_BG = "D6E4F0"                 # 浅蓝背景
COLOR_WHITE = "FFFFFF"
COLOR_RED = RGBColor(204, 0, 0)
COLOR_WARNING = RGBColor(231, 76, 60)     # 警告红
COLOR_SUCCESS = RGBColor(39, 174, 96)     # 成功绿
COLOR_ACCENT = RGBColor(0, 102, 153)
COLOR_GOLD = RGBColor(243, 156, 18)       # 金色

# 标准报告字体设置
FONT_NAME_CN = "楷体"  # 中文楷体
FONT_NAME_EN = "Times New Roman"  # 英文字体
FONT_SIZE_NORMAL = Pt(12)  # 正文字号
FONT_SIZE_SMALL = Pt(10.5)  # 小字号
FONT_SIZE_TABLE = Pt(11)  # 表格字号

# 统一内容宽度（英寸）
CONTENT_WIDTH = 5.5

# ==================== UHNWI高端报告配置 ====================
# UHNWI配色方案
UHNWI_COLOR_PRIMARY = RGBColor(0, 51, 102)     # 深蓝 #003366
UHNWI_COLOR_RED = RGBColor(204, 0, 0)           # 红色 #CC0000（绝密标识）
UHNWI_COLOR_GRAY = RGBColor(102, 102, 102)      # 灰色
UHNWI_COLOR_LIGHT_BG = "F5F5F5"                 # 浅灰背景
UHNWI_COLOR_TEXT = RGBColor(51, 51, 51)         # 深灰正文

# UHNWI字体设置
UHNWI_FONT_TITLE_CN = "微软雅黑"     # 中文标题字体（微软雅黑黑体）
UHNWI_FONT_BODY_CN = "宋体"          # 中文正文字体
UHNWI_FONT_EN = "Arial"              # 英文/数字字体
UHNWI_FONT_SIZE_COVER_TITLE = Pt(26)  # 封面主标题（一号）
UHNWI_FONT_SIZE_CONFIDENTIAL = Pt(18) # 绝密标识（小二）
UHNWI_FONT_SIZE_H1 = Pt(16)           # 一级标题（三号）
UHNWI_FONT_SIZE_H2 = Pt(14)           # 二级标题（四号）
UHNWI_FONT_SIZE_BODY = Pt(10.5)       # 正文（五号/10.5pt）
UHNWI_FONT_SIZE_TABLE = Pt(10)        # 表格内容
UHNWI_FONT_SIZE_FOOTER = Pt(8)        # 页脚

# UHNWI页面设置
UHNWI_MARGIN = Cm(1.27)               # 窄边距1.27cm
UHNWI_LINE_SPACING = 1.5              # 1.5倍行距
UHNWI_PARA_SPACING = Pt(6)            # 段落间距6pt


def safe_get(d, *keys, default="—"):
    """安全取嵌套dict值"""
    current = d
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key)
        else:
            return default
        if current is None:
            return default
    if current == "null" or current == "":
        return default
    return current


def safe_float(val, default=0):
    """安全转换浮点数"""
    if val is None or val == "" or val == "—" or val == "null":
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def format_val(val, suffix=""):
    """格式化值显示"""
    if val is None or val == "null" or val == "" or val == "—":
        return "—"
    return f"{val}{suffix}"


class ReportGenerator:
    """Word诊断报告生成器（增强版）"""

    def __init__(self, analyst_name: str = "专业财务顾问"):
        self.analyst_name = analyst_name
        self.viz_engine = VisualizationEngine()
        self.risk_predictor = RiskPredictor()

    def generate(self, stage1: dict, stage2: dict, stage3: dict, 
                 agent_info: dict = None, report_style: str = "standard") -> bytes:
        """
        生成完整的Word诊断报告

        Args:
            stage1: 客户画像
            stage2: 缺口分析
            stage3: 策略建议
            agent_info: 代理人信息（可选）
            report_style: 报告风格，"standard"（标准）或 "uhnwi"（高净值私密）

        Returns:
            Word文档的bytes内容
        """
        # 根据报告风格选择不同的生成方法
        if report_style == "uhnwi":
            return self._generate_uhnwi_report(stage1, stage2, stage3, agent_info)
        else:
            return self._generate_standard_report(stage1, stage2, stage3, agent_info)

    def _generate_standard_report(self, stage1: dict, stage2: dict, stage3: dict,
                                   agent_info: dict = None) -> bytes:
        """生成标准版报告（原有逻辑）"""
        doc = Document()
        self._setup_styles(doc)

        # 预计算风险预测数据
        risk_data = self.risk_predictor.predict_all_scenarios(stage1, stage2)

        # ==================== 新版5章结构 ====================
        
        # 封面
        self._add_cover(doc, stage1, risk_data, agent_info)
        doc.add_page_break()

        # 目录页
        self._add_table_of_contents(doc)
        doc.add_page_break()

        # 第一章：财富健康快速诊断
        self._add_chapter1_health_overview(doc, stage1, stage2, stage3, risk_data)
        doc.add_page_break()

        # 第二章：合规声明与顾问信息
        self._add_chapter2_compliance(doc, agent_info)
        doc.add_page_break()

        # 第三章：财务状况分析（含资产饼图、收入饼图）
        self._add_chapter3_financial_status(doc, stage1, stage2)
        doc.add_page_break()

        # 第四章：家庭成员逐一分析
        self._add_chapter4_family_members(doc, stage1)
        doc.add_page_break()

        # 第五章：风险预警与优化建议（含风险仪表盘）
        self._add_chapter5_risks_and_suggestions(doc, stage2, stage3, risk_data)
        doc.add_page_break()

        # ==================== 附录与补充内容 ====================
        
        # 【企业主专属】人家企社四维总览（条件展示）
        if self._is_business_owner(stage1):
            self._add_section_rjqs_overview(doc, stage1, stage2)
            doc.add_page_break()

        # 行业参考与对标分析
        self._add_section_industry_benchmark(doc, stage1)
        doc.add_page_break()

        # 保障工具知识库
        self._add_section_tool_knowledge(doc, stage2, stage3)
        doc.add_page_break()

        # 信托与传承规划（高净值专属，条件展示）
        if self._has_trust_or_succession_content(stage3, stage2):
            self._add_section_trust_succession(doc, stage3, stage1, stage2)
            doc.add_page_break()

        # 风险情景分析方法论
        self._add_section_risk_methodology(doc)
        doc.add_page_break()

        # 附录
        self._add_appendix(doc, stage3, agent_info)

        # 添加页眉页脚（留空供后期加Logo和页码）
        self._add_header_footer(doc, stage1)

        # 输出为bytes
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    # ==================== UHNWI高端报告生成 ====================

    def _generate_uhnwi_report(self, stage1: dict, stage2: dict, stage3: dict,
                                agent_info: dict = None) -> bytes:
        """
        生成UHNWI高端私密报告
        
        特点：
        - 直接坦率的语言风格，针对敏感家庭财富问题
        - 6章结构：执行摘要、家庭风险矩阵、资产隔离、行动计划、承诺
        - 专业排版：窄边距、微软雅黑/宋体、深蓝配色
        - 绝密标识、隐私保护声明
        """
        doc = Document()
        self._setup_uhnwi_styles(doc)
        
        # 预计算风险数据
        risk_data = self.risk_predictor.predict_all_scenarios(stage1, stage2)
        
        # 提取客户信息
        profile = safe_get(stage1, "client_profile", default={})
        family_name = safe_get(profile, "name", default="贵族家族")
        if family_name != "—" and len(family_name) > 0:
            family_name = f"{family_name[0]}氏家族"
        else:
            family_name = "贵族家族"
        
        # ==================== UHNWI报告结构 ====================
        
        # 封面
        self._add_uhnwi_cover(doc, family_name, stage1, agent_info)
        doc.add_page_break()
        
        # 第一章：执行摘要
        self._add_uhnwi_chapter1_executive_summary(doc, stage1, stage2, stage3, risk_data)
        doc.add_page_break()
        
        # 第二章：家庭成员风险矩阵
        self._add_uhnwi_chapter2_family_risk_matrix(doc, stage1, stage2)
        doc.add_page_break()
        
        # 第三章：资产隔离与债务风险
        self._add_uhnwi_chapter3_asset_isolation(doc, stage1, stage2, stage3)
        doc.add_page_break()
        
        # 第四章：传承规划策略
        self._add_uhnwi_chapter4_succession_planning(doc, stage1, stage2, stage3)
        doc.add_page_break()
        
        # 第五章：30天行动计划
        self._add_uhnwi_chapter5_action_plan(doc, stage3, family_name)
        doc.add_page_break()
        
        # 第六章：结论与承诺
        self._add_uhnwi_chapter6_conclusion(doc, family_name, agent_info)
        
        # 添加UHNWI专用页眉页脚
        self._add_uhnwi_header_footer(doc, family_name)
        
        # 输出为bytes
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    def _setup_uhnwi_styles(self, doc: Document):
        """设置UHNWI报告样式（窄边距、1.5倍行距、专用字体）"""
        # 设置默认字体为宋体
        style = doc.styles["Normal"]
        font = style.font
        font.name = UHNWI_FONT_EN
        font.size = UHNWI_FONT_SIZE_BODY
        font.color.rgb = UHNWI_COLOR_TEXT
        # 设置中文字体
        style._element.rPr.rFonts.set(qn('w:eastAsia'), UHNWI_FONT_BODY_CN)
        
        # 段落格式
        pf = style.paragraph_format
        pf.space_after = UHNWI_PARA_SPACING
        pf.line_spacing = UHNWI_LINE_SPACING
        
        # 设置页面边距（窄边距1.27cm）
        for section in doc.sections:
            section.top_margin = UHNWI_MARGIN
            section.bottom_margin = UHNWI_MARGIN
            section.left_margin = UHNWI_MARGIN
            section.right_margin = UHNWI_MARGIN
            section.header_distance = Cm(0.5)
            section.footer_distance = Cm(0.5)
        
        # 设置标题样式
        for level in range(1, 4):
            try:
                heading_style = doc.styles[f'Heading {level}']
                heading_style.font.name = UHNWI_FONT_EN
                heading_style._element.rPr.rFonts.set(qn('w:eastAsia'), UHNWI_FONT_TITLE_CN)
            except Exception:
                pass

    def _set_uhnwi_run_font(self, run, is_title=False):
        """设置UHNWI报告字体"""
        run.font.name = UHNWI_FONT_EN
        cn_font = UHNWI_FONT_TITLE_CN if is_title else UHNWI_FONT_BODY_CN
        run._element.rPr.rFonts.set(qn('w:eastAsia'), cn_font)

    def _add_uhnwi_heading(self, doc, text, level=1, number=None):
        """添加UHNWI样式标题（深蓝色，微软雅黑）"""
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12) if level == 1 else Pt(8)
        p.paragraph_format.space_after = Pt(8) if level == 1 else Pt(6)
        p.paragraph_format.keep_with_next = True
        
        # 添加章节编号
        if number:
            text = f"{number}. {text}"
        
        run = p.add_run(text)
        run.font.bold = True
        run.font.color.rgb = UHNWI_COLOR_PRIMARY
        run.font.size = UHNWI_FONT_SIZE_H1 if level == 1 else UHNWI_FONT_SIZE_H2
        self._set_uhnwi_run_font(run, is_title=True)
        
        # 一级标题添加下划线装饰
        if level == 1:
            line = doc.add_paragraph()
            line_run = line.add_run("━" * 60)
            line_run.font.color.rgb = UHNWI_COLOR_PRIMARY
            line_run.font.size = Pt(6)
            line.paragraph_format.space_after = Pt(12)
        
        return p

    def _add_uhnwi_paragraph(self, doc, text, bold_prefix=None, indent=False):
        """添加UHNWI样式段落"""
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = UHNWI_LINE_SPACING
        p.paragraph_format.space_after = UHNWI_PARA_SPACING
        
        if indent:
            p.paragraph_format.first_line_indent = Cm(0.74)  # 两个汉字缩进
        
        if bold_prefix:
            run = p.add_run(bold_prefix)
            run.font.bold = True
            run.font.size = UHNWI_FONT_SIZE_BODY
            self._set_uhnwi_run_font(run)
        
        run = p.add_run(str(text))
        run.font.size = UHNWI_FONT_SIZE_BODY
        self._set_uhnwi_run_font(run)
        return p

    def _add_uhnwi_table(self, doc, headers, rows, highlight_column=None):
        """添加UHNWI样式表格（深蓝表头、网格样式）"""
        table = doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # 计算列宽（全页宽平均分配）
        section = doc.sections[-1]
        page_content_width = section.page_width - section.left_margin - section.right_margin
        col_width_each = page_content_width / len(headers)
        
        # 表头样式
        header_cells = table.rows[0].cells
        for i, header in enumerate(headers):
            header_cells[i].text = header
            header_cells[i].width = col_width_each
            for paragraph in header_cells[i].paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in paragraph.runs:
                    run.font.bold = True
                    run.font.size = UHNWI_FONT_SIZE_TABLE
                    run.font.color.rgb = RGBColor(255, 255, 255)
                    self._set_uhnwi_run_font(run, is_title=True)
            # 深蓝背景
            shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="003366"/>')
            header_cells[i]._tc.get_or_add_tcPr().append(shading)
        
        # 数据行
        for row_idx, row_data in enumerate(rows):
            cells = table.rows[row_idx + 1].cells
            bg_color = UHNWI_COLOR_LIGHT_BG if row_idx % 2 == 0 else COLOR_WHITE
            
            for col_idx, val in enumerate(row_data):
                cells[col_idx].text = str(val) if val is not None else "—"
                cells[col_idx].width = col_width_each
                
                for paragraph in cells[col_idx].paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in paragraph.runs:
                        run.font.size = UHNWI_FONT_SIZE_TABLE
                        self._set_uhnwi_run_font(run)
                        
                        # 高亮列特殊处理（如风险等级列）
                        if highlight_column is not None and col_idx == highlight_column:
                            val_str = str(val).lower()
                            if "高" in val_str or "紧急" in val_str or "严重" in val_str:
                                run.font.color.rgb = UHNWI_COLOR_RED
                                run.font.bold = True
                            elif "中" in val_str:
                                run.font.color.rgb = COLOR_GOLD
                
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_color}"/>')
                cells[col_idx]._tc.get_or_add_tcPr().append(shading)
        
        doc.add_paragraph()
        return table

    def _add_uhnwi_cover(self, doc, family_name, stage1, agent_info):
        """添加UHNWI报告封面"""
        # 空行留白
        for _ in range(4):
            doc.add_paragraph()
        
        # 绝密标识
        conf = doc.add_paragraph()
        conf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = conf.add_run("【绝密 | CONFIDENTIAL】")
        run.font.size = UHNWI_FONT_SIZE_CONFIDENTIAL
        run.font.bold = True
        run.font.color.rgb = UHNWI_COLOR_RED
        self._set_uhnwi_run_font(run, is_title=True)
        
        doc.add_paragraph()
        
        # 主标题
        title = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run(f"{family_name}")
        run.font.size = UHNWI_FONT_SIZE_COVER_TITLE
        run.font.bold = True
        run.font.color.rgb = UHNWI_COLOR_PRIMARY
        self._set_uhnwi_run_font(run, is_title=True)
        
        # 副标题
        subtitle = doc.add_paragraph()
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = subtitle.add_run("财富安全与传承战略规划书")
        run.font.size = Pt(20)
        run.font.color.rgb = UHNWI_COLOR_PRIMARY
        self._set_uhnwi_run_font(run, is_title=True)
        
        doc.add_paragraph()
        
        # 深蓝色分隔线
        line = doc.add_paragraph()
        line.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = line.add_run("━" * 50)
        run.font.color.rgb = UHNWI_COLOR_PRIMARY
        run.font.size = Pt(8)
        
        doc.add_paragraph()
        doc.add_paragraph()
        
        # 客户信息
        profile = safe_get(stage1, "client_profile", default={})
        
        info_items = [
            f"委托方：{family_name}",
            f"报告日期：{datetime.now().strftime('%Y年%m月%d日')}",
        ]
        
        if agent_info and agent_info.get("name"):
            info_items.append(f"规划顾问：{agent_info.get('name')}")
            if agent_info.get("org"):
                info_items.append(f"服务机构：{agent_info.get('org')}")
        
        for item in info_items:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(item)
            run.font.size = Pt(12)
            run.font.color.rgb = UHNWI_COLOR_TEXT
            self._set_uhnwi_run_font(run)
        
        doc.add_paragraph()
        doc.add_paragraph()
        doc.add_paragraph()
        
        # 保密声明
        disclaimer = doc.add_paragraph()
        disclaimer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = disclaimer.add_run("本规划书包含高度敏感的家庭财务信息")
        run.font.size = Pt(9)
        run.font.color.rgb = UHNWI_COLOR_GRAY
        self._set_uhnwi_run_font(run)
        
        disc2 = doc.add_paragraph()
        disc2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = disc2.add_run("仅限家族核心成员及授权顾问查阅，禁止复制或转发")
        run.font.size = Pt(9)
        run.font.color.rgb = UHNWI_COLOR_GRAY
        self._set_uhnwi_run_font(run)

    def _add_uhnwi_chapter1_executive_summary(self, doc, stage1, stage2, stage3, risk_data):
        """第一章：执行摘要"""
        self._add_uhnwi_heading(doc, "执行摘要", level=1, number="01")
        
        # 开场白
        profile = safe_get(stage1, "client_profile", default={})
        client_name = safe_get(profile, "name", default="阁下")
        
        self._add_uhnwi_paragraph(
            doc,
            f"尊敬的{client_name}，基于深度访谈与财务数据分析，我们为您呈现家族财富安全的核心诊断结论。"
            "以下内容直面问题本质，旨在帮助您快速把握关键风险与行动方向。",
            indent=True
        )
        
        # 核心发现
        self._add_uhnwi_heading(doc, "核心发现", level=2)
        
        top_issues = safe_get(stage2, "key_findings", "top_3_issues", default=[])
        if isinstance(top_issues, list) and top_issues:
            for i, issue in enumerate(top_issues[:5], 1):
                if isinstance(issue, dict):
                    issue_text = safe_get(issue, "issue", default="")
                    urgency = safe_get(issue, "urgency", default="")
                    urgency_mark = "【紧急】" if urgency == "高" else ("【关注】" if urgency == "中" else "")
                    self._add_uhnwi_paragraph(doc, f"{issue_text}", bold_prefix=f"{i}. {urgency_mark}")
        else:
            # 从risk_priority_ranking提取
            ranking = safe_get(stage2, "risk_priority_ranking", default=[])
            if isinstance(ranking, list):
                for i, r in enumerate(ranking[:5], 1):
                    if isinstance(r, dict):
                        risk_name = safe_get(r, "risk_name", default="")
                        reason = safe_get(r, "reason", default="")
                        self._add_uhnwi_paragraph(doc, f"{reason}", bold_prefix=f"{i}. {risk_name}：")
        
        # 风险等级评估
        self._add_uhnwi_heading(doc, "风险等级评估", level=2)
        
        health_scores = risk_data.get('health_scores', {})
        if health_scores:
            headers = ["评估维度", "评分", "风险等级"]
            rows = []
            for dim, score in health_scores.items():
                if score >= 4:
                    level = "低风险"
                elif score >= 2.5:
                    level = "中等风险"
                else:
                    level = "高风险"
                rows.append([dim, f"{score:.1f}/5", level])
            self._add_uhnwi_table(doc, headers, rows, highlight_column=2)
        
        # 总体评估
        assessment = safe_get(stage2, "key_findings", "overall_assessment")
        if assessment and assessment != "—":
            self._add_uhnwi_paragraph(doc, assessment, bold_prefix="总体评估：")

    def _add_uhnwi_chapter2_family_risk_matrix(self, doc, stage1, stage2):
        """第二章：家庭成员风险矩阵"""
        self._add_uhnwi_heading(doc, "家庭成员风险矩阵", level=1, number="02")
        
        self._add_uhnwi_paragraph(
            doc,
            "每位家庭成员都面临不同的风险敞口，以下矩阵帮助您识别各成员的关键风险点与优先保障需求。",
            indent=True
        )
        
        # 从stage1提取家庭成员信息
        family_members = safe_get(stage1, "family_structure", "family_members_extended", default=[])
        
        if isinstance(family_members, list) and len(family_members) > 0:
            headers = ["成员", "角色", "核心风险", "风险等级", "优先行动"]
            rows = []
            
            for member in family_members[:6]:
                if not isinstance(member, dict):
                    continue
                
                member_type = safe_get(member, "member_type", default="")
                name = safe_get(member, "name", default="")
                risk_concerns = safe_get(member, "risk_concerns", default="—")
                
                # 简化风险等级判断
                if "高" in str(risk_concerns) or "紧急" in str(risk_concerns) or "严重" in str(risk_concerns):
                    risk_level = "高"
                elif "中" in str(risk_concerns):
                    risk_level = "中"
                else:
                    risk_level = "一般"
                
                # 根据成员类型推断优先行动
                if "家主" in member_type:
                    priority_action = "完善寿险重疾保障"
                elif "配偶" in member_type:
                    priority_action = "补充医疗与重疾保障"
                elif "子女" in member_type:
                    priority_action = "教育金规划"
                elif "父" in member_type or "母" in member_type:
                    priority_action = "医疗与养老保障"
                else:
                    priority_action = "评估保障需求"
                
                display_name = name if name and name != "—" else member_type
                rows.append([display_name, member_type, str(risk_concerns)[:20], risk_level, priority_action])
            
            if rows:
                self._add_uhnwi_table(doc, headers, rows, highlight_column=3)
        else:
            # 从基础家庭结构提取
            family = safe_get(stage1, "family_structure", default={})
            profile = safe_get(stage1, "client_profile", default={})
            
            headers = ["成员", "角色", "核心风险", "风险等级", "优先行动"]
            rows = []
            
            # 家主
            client_name = safe_get(profile, "name", default="家主")
            rows.append([client_name, "家庭经济支柱", "收入中断风险", "高", "寿险+重疾配置"])
            
            # 配偶
            spouse = safe_get(family, "spouse", default={})
            if isinstance(spouse, dict) and spouse:
                rows.append(["配偶", "家庭成员", "医疗费用风险", "中", "医疗+重疾保障"])
            
            # 子女
            children = safe_get(family, "children", default=[])
            if isinstance(children, list):
                for i, child in enumerate(children, 1):
                    if isinstance(child, dict):
                        age = safe_get(child, "age", default="—")
                        rows.append([f"子女{i}", f"未成年({age}岁)", "教育资金风险", "中", "教育金规划"])
            
            # 父母
            parents = safe_get(family, "parents", default={})
            if isinstance(parents, dict) and safe_get(parents, "need_support") is True:
                rows.append(["父母", "被赡养人", "医疗养老风险", "高", "医疗养老保障"])
            
            if rows:
                self._add_uhnwi_table(doc, headers, rows, highlight_column=3)

    def _add_uhnwi_chapter3_asset_isolation(self, doc, stage1, stage2, stage3):
        """第三章：资产隔离与债务风险"""
        self._add_uhnwi_heading(doc, "资产隔离与债务风险", level=1, number="03")
        
        profile = safe_get(stage1, "client_profile", default={})
        is_business_owner = safe_get(profile, "is_business_owner") is True
        
        if is_business_owner:
            self._add_uhnwi_paragraph(
                doc,
                "作为企业主，您的个人资产与企业资产存在混同风险。一旦企业经营出现问题，"
                "连带责任可能波及家庭财产。以下是我们识别的关键风险点与隔离策略。",
                indent=True
            )
        else:
            self._add_uhnwi_paragraph(
                doc,
                "资产隔离是保护家庭财富的重要手段，确保特定风险不会波及全部家庭资产。"
                "以下是针对您家庭情况的资产保护策略建议。",
                indent=True
            )
        
        # 资产混同风险评估
        self._add_uhnwi_heading(doc, "资产混同风险评估", level=2)
        
        hnw_risk = safe_get(stage2, "hnw_risk_assessment", default={})
        isolation = safe_get(hnw_risk, "asset_isolation_analysis", default={})
        
        if isinstance(isolation, dict) and isolation:
            severity = safe_get(isolation, "asset_mixing_severity", default="待评估")
            recommendation = safe_get(isolation, "recommendation", default="")
            
            headers = ["评估项目", "当前状态", "风险等级"]
            rows = [
                ["资产混同程度", severity, "高" if "高" in str(severity) or "严重" in str(severity) else "中"],
            ]
            self._add_uhnwi_table(doc, headers, rows, highlight_column=2)
            
            if recommendation and recommendation != "—":
                self._add_uhnwi_paragraph(doc, recommendation, bold_prefix="建议措施：")
        
        # 隔离策略建议
        self._add_uhnwi_heading(doc, "隔离策略建议", level=2)
        
        isolation_strategy = safe_get(stage3, "asset_isolation_strategy", default={})
        if isinstance(isolation_strategy, dict) and isolation_strategy.get("applicable") is True:
            # 企业与个人分离
            ent_sep = safe_get(isolation_strategy, "enterprise_personal_separation", default={})
            if isinstance(ent_sep, dict) and ent_sep.get("applicable") is True:
                steps = safe_get(ent_sep, "separation_steps", default=[])
                if isinstance(steps, list) and steps:
                    for i, step in enumerate(steps[:5], 1):
                        self._add_uhnwi_paragraph(doc, str(step), bold_prefix=f"步骤{i}：")
            
            # 保险防火墙
            ins_firewall = safe_get(isolation_strategy, "insurance_firewall", default={})
            if isinstance(ins_firewall, dict):
                strategy = safe_get(ins_firewall, "strategy")
                if strategy and strategy != "—":
                    self._add_uhnwi_paragraph(doc, strategy, bold_prefix="保险防火墙：")
        else:
            # 提供通用建议
            self._add_uhnwi_paragraph(doc, "建立独立的家庭保障账户，与经营性资产分开管理", bold_prefix="策略1：")
            self._add_uhnwi_paragraph(doc, "通过保险金信托实现保险理赔金的独立保护", bold_prefix="策略2：")
            self._add_uhnwi_paragraph(doc, "考虑家族信托架构，实现资产的法律隔离", bold_prefix="策略3：")

    def _add_uhnwi_chapter4_succession_planning(self, doc, stage1, stage2, stage3):
        """第四章：传承规划策略"""
        self._add_uhnwi_heading(doc, "传承规划策略", level=1, number="04")
        
        self._add_uhnwi_paragraph(
            doc,
            "财富传承不仅是资产的转移，更是家族价值观与治理智慧的延续。"
            "以下规划旨在确保财富在代际间有序、安全地传递。",
            indent=True
        )
        
        # 传承风险评估
        self._add_uhnwi_heading(doc, "传承风险评估", level=2)
        
        hnw_risk = safe_get(stage2, "hnw_risk_assessment", default={})
        inheritance = safe_get(hnw_risk, "inheritance_risk_analysis", default={})
        
        if isinstance(inheritance, dict) and inheritance:
            headers = ["风险类型", "当前状态", "风险等级"]
            rows = []
            
            gen_loss = safe_get(inheritance, "generation_loss_risk", default="待评估")
            maturity = safe_get(inheritance, "inheritance_planning_maturity", default="待评估")
            
            rows.append(["代际流失风险", str(gen_loss), "高" if "高" in str(gen_loss) else "中"])
            rows.append(["传承规划成熟度", str(maturity), "低" if "低" in str(maturity) or "无" in str(maturity) else "中"])
            
            self._add_uhnwi_table(doc, headers, rows, highlight_column=2)
        
        # 信托规划建议
        trust = safe_get(stage3, "trust_planning", default={})
        if isinstance(trust, dict) and trust.get("applicable") is True:
            self._add_uhnwi_heading(doc, "信托架构建议", level=2)
            
            # 保险金信托
            ins_trust = safe_get(trust, "insurance_trust_plan", default={})
            if isinstance(ins_trust, dict) and ins_trust.get("applicable") is True:
                purpose = safe_get(ins_trust, "purpose", default="")
                if purpose and purpose != "—":
                    self._add_uhnwi_paragraph(doc, purpose, bold_prefix="保险金信托：")
                
                beneficiary = safe_get(ins_trust, "beneficiary_arrangement")
                if beneficiary and beneficiary != "—":
                    self._add_uhnwi_paragraph(doc, beneficiary, bold_prefix="受益人安排：")
            
            # 家族信托
            fam_trust = safe_get(trust, "family_trust_plan", default={})
            if isinstance(fam_trust, dict) and fam_trust.get("applicable") is True:
                purpose = safe_get(fam_trust, "purpose", default="")
                scale = safe_get(fam_trust, "recommended_scale", default="")
                if purpose and purpose != "—":
                    self._add_uhnwi_paragraph(doc, f"{purpose}（建议规模：{scale}万元）", bold_prefix="家族信托：")
        
        # 婚姻财产保护
        inheritance_plan = safe_get(stage3, "inheritance_planning", default={})
        marriage = safe_get(inheritance_plan, "marriage_risk_mitigation", default={})
        if isinstance(marriage, dict) and marriage.get("applicable") is True:
            self._add_uhnwi_heading(doc, "婚姻财产保护", level=2)
            
            risk_desc = safe_get(marriage, "risk_description")
            if risk_desc and risk_desc != "—":
                self._add_uhnwi_paragraph(doc, risk_desc, bold_prefix="风险说明：")
            
            mitigation = safe_get(marriage, "mitigation_strategies", default=[])
            if isinstance(mitigation, list) and mitigation:
                for m in mitigation[:3]:
                    if isinstance(m, dict):
                        strategy = safe_get(m, "strategy", default="")
                        mechanism = safe_get(m, "mechanism", default="")
                        self._add_uhnwi_paragraph(doc, mechanism, bold_prefix=f"{strategy}：")

    def _add_uhnwi_chapter5_action_plan(self, doc, stage3, family_name):
        """第五章：30天行动计划"""
        self._add_uhnwi_heading(doc, "30天行动计划", level=1, number="05")
        
        self._add_uhnwi_paragraph(
            doc,
            f"以下是为{family_name}制定的30天优先行动清单，按时间节点明确执行任务，确保规划落地。",
            indent=True
        )
        
        # 构建行动计划表
        action = safe_get(stage3, "action_plan", default={})
        immediate = safe_get(action, "immediate", default=[])
        short_term = safe_get(action, "short_term", default=[])
        
        headers = ["时间节点", "行动事项", "负责人", "状态"]
        rows = []
        
        # T+3 天
        if isinstance(immediate, list) and len(immediate) > 0:
            first_action = immediate[0] if isinstance(immediate[0], dict) else {}
            rows.append(["T+3天", safe_get(first_action, "action", default="确认规划方案"), "家主", "待启动"])
        else:
            rows.append(["T+3天", "确认规划方案并签署委托书", "家主", "待启动"])
        
        # T+7 天
        if isinstance(immediate, list) and len(immediate) > 1:
            second_action = immediate[1] if isinstance(immediate[1], dict) else {}
            rows.append(["T+7天", safe_get(second_action, "action", default="收集资料"), "顾问", "待启动"])
        else:
            rows.append(["T+7天", "完成资料收集与核保准备", "顾问", "待启动"])
        
        # T+15 天
        if isinstance(immediate, list) and len(immediate) > 2:
            third_action = immediate[2] if isinstance(immediate[2], dict) else {}
            rows.append(["T+15天", safe_get(third_action, "action", default="提交投保"), "顾问", "待启动"])
        else:
            rows.append(["T+15天", "提交投保申请/信托设立申请", "顾问", "待启动"])
        
        # T+20 天
        if isinstance(short_term, list) and len(short_term) > 0:
            fourth_action = short_term[0] if isinstance(short_term[0], dict) else {}
            rows.append(["T+20天", safe_get(fourth_action, "action", default="核保跟进"), "顾问", "待启动"])
        else:
            rows.append(["T+20天", "跟进核保进度/签署信托合同", "顾问", "待启动"])
        
        # T+30 天
        rows.append(["T+30天", "保单/信托生效确认，阶段性复盘", "家主+顾问", "待启动"])
        
        self._add_uhnwi_table(doc, headers, rows)
        
        # 关键里程碑
        self._add_uhnwi_heading(doc, "关键里程碑", level=2)
        
        milestones = [
            "第一阶段（T+7）：完成家庭保障缺口的初步填补方案确认",
            "第二阶段（T+15）：启动核心保障产品的投保流程",
            "第三阶段（T+30）：基础保障架构搭建完成，进入优化阶段",
        ]
        
        for milestone in milestones:
            self._add_uhnwi_paragraph(doc, "", bold_prefix=milestone)

    def _add_uhnwi_chapter6_conclusion(self, doc, family_name, agent_info):
        """第六章：结论与承诺"""
        self._add_uhnwi_heading(doc, "结论与承诺", level=1, number="06")
        
        # 结论
        self._add_uhnwi_paragraph(
            doc,
            f"本规划书为{family_name}的财富安全与传承提供了系统性的诊断与建议。"
            "我们深知每一个建议都关系到家族的长远利益，因此我们承诺：",
            indent=True
        )
        
        commitments = [
            "以家族利益最大化为唯一导向，不受任何第三方利益干扰",
            "严格保护家族隐私，所有信息仅限授权人员知悉",
            "提供持续的规划跟踪与优化服务，确保方案与时俱进",
            "建立紧急响应机制，在家族需要时第一时间提供支持",
        ]
        
        for i, commitment in enumerate(commitments, 1):
            self._add_uhnwi_paragraph(doc, commitment, bold_prefix=f"{i}. ")
        
        doc.add_paragraph()
        
        # 签署区
        self._add_uhnwi_heading(doc, "确认与签署", level=2)
        
        p = doc.add_paragraph()
        run = p.add_run("本人已阅读并理解本规划书的全部内容，同意按照规划方案推进实施。")
        run.font.size = UHNWI_FONT_SIZE_BODY
        self._set_uhnwi_run_font(run)
        
        doc.add_paragraph()
        doc.add_paragraph()
        
        # 签名栏
        sign_table = doc.add_table(rows=2, cols=2)
        sign_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        cells = sign_table.rows[0].cells
        cells[0].text = f"委托方签字：_________________"
        cells[1].text = f"规划顾问签字：_________________"
        
        cells = sign_table.rows[1].cells
        cells[0].text = f"日期：{datetime.now().strftime('%Y年    月    日')}"
        cells[1].text = f"日期：{datetime.now().strftime('%Y年    月    日')}"
        
        for row in sign_table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in para.runs:
                        run.font.size = Pt(11)
                        self._set_uhnwi_run_font(run)

    def _add_uhnwi_header_footer(self, doc, family_name):
        """添加UHNWI报告页眉页脚"""
        for section in doc.sections:
            # 页眉
            header = section.header
            header_para = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
            header_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = header_para.add_run(f"{family_name}·财富安全与传承战略规划书【绝密】")
            run.font.size = UHNWI_FONT_SIZE_FOOTER
            run.font.color.rgb = UHNWI_COLOR_GRAY
            self._set_uhnwi_run_font(run)
            
            # 页脚
            footer = section.footer
            footer_para = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
            footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = footer_para.add_run("本文件包含敏感信息，仅限授权人员查阅 | CONFIDENTIAL")
            run.font.size = UHNWI_FONT_SIZE_FOOTER
            run.font.color.rgb = UHNWI_COLOR_GRAY
            self._set_uhnwi_run_font(run)

    # ==================== 标准报告章节方法 ====================

    def _add_table_of_contents(self, doc: Document):
        """添加目录页"""
        # 目录标题
        title = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run("目    录")
        run.font.size = Pt(22)
        run.font.bold = True
        run.font.color.rgb = COLOR_PRIMARY
        self._set_run_font(run)
        
        doc.add_paragraph()
        
        # 目录内容（手动创建，Word打开后可更新）
        # 新版5章结构 + 附录
        toc_items = [
            ("第一章  家庭财务健康状况概览", "1"),
            ("    1.1 核心发现", "1"),
            ("    1.2 风险预警", "2"),
            ("    1.3 优先事项", "2"),
            ("    1.4 综合评估", "3"),
            ("第二章  合规声明与顾问信息", "4"),
            ("    2.1 合规声明", "4"),
            ("    2.2 顾问执业信息", "4"),
            ("    2.3 报告有效期", "5"),
            ("    2.4 隐私保护声明", "5"),
            ("第三章  家庭财务现状全面分析", "6"),
            ("    3.1 资产负债结构", "6"),
            ("    3.2 资产配置分析", "7"),
            ("    3.3 收入与支出结构", "8"),
            ("第四章  家庭成员信息档案", "10"),
            ("    4.1 成员基本状况", "10"),
            ("    4.2 个人特质与发展需求", "11"),
            ("    4.3 财务规划安排", "13"),
            ("第五章  风险预警与优化建议", "15"),
            ("    5.1 风险预警", "15"),
            ("    5.2 优化建议", "17"),
            ("附录A  人-家-企-社四维分析", "20"),
            ("附录B  行业参考与对标数据", "22"),
            ("附录C  保障工具知识库", "24"),
            ("附录D  信托与传承规划", "26"),
            ("附录E  风险分析方法论", "28"),
            ("附录F  数据来源与声明", "30"),
        ]
        
        for item, page in toc_items:
            p = doc.add_paragraph()
            # 标题
            run = p.add_run(item)
            run.font.size = Pt(12)
            self._set_run_font(run)
            if not item.startswith("    "):
                run.font.bold = True
            # 点线填充
            run = p.add_run("  " + "." * (50 - len(item)))
            run.font.size = Pt(12)
            run.font.color.rgb = RGBColor(180, 180, 180)
            # 页码
            run = p.add_run(f"  {page}")
            run.font.size = Pt(12)
            self._set_run_font(run)
        
        doc.add_paragraph()
        note = doc.add_paragraph()
        note.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = note.add_run("（提示：在Word中按Ctrl+A全选后按F9可更新页码）")
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(150, 150, 150)
        run.font.italic = True

    def _add_header_footer(self, doc: Document, stage1: dict):
        """添加页眉页脚（留空供后期添加Logo和页码）"""
        profile = safe_get(stage1, "client_profile", default={})
        client_name = safe_get(profile, "name", default="")
        
        for section in doc.sections:
            # 页眉（留空，可后期添加Logo）
            header = section.header
            header_para = header.paragraphs[0] if header.paragraphs else header.add_paragraph()
            header_para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            # 添加浅色分隔线文字
            run = header_para.add_run("家庭财富健康诊断报告")
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(150, 150, 150)
            self._set_run_font(run)
            
            # 页脚（留空，可后期添加页码）
            footer = section.footer
            footer_para = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
            footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = footer_para.add_run("— 本报告仅供参考，不构成投资建议 —")
            run.font.size = Pt(8)
            run.font.color.rgb = RGBColor(150, 150, 150)
            self._set_run_font(run)

    def _set_run_font(self, run):
        """设置run的中文字体为楷体"""
        run.font.name = FONT_NAME_EN
        run._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_NAME_CN)

    def _setup_styles(self, doc: Document):
        """设置文档样式（楷体、页眉页脚边距）"""
        # 设置默认字体为楷体
        style = doc.styles["Normal"]
        font = style.font
        font.name = FONT_NAME_EN
        font.size = FONT_SIZE_NORMAL
        font.color.rgb = COLOR_TEXT
        # 设置中文字体
        style._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_NAME_CN)
        
        pf = style.paragraph_format
        pf.space_after = Pt(8)
        pf.line_spacing = 1.35  # 增加行距提高可读性

        # 设置页面边距（留出页眉页脚空间）
        for section in doc.sections:
            section.top_margin = Cm(3.5)      # 顶部留空供页眉
            section.bottom_margin = Cm(3)     # 底部留空供页脚
            section.left_margin = Cm(2.8)
            section.right_margin = Cm(2.8)
            section.header_distance = Cm(1.5)  # 页眉距离
            section.footer_distance = Cm(1.5)  # 页脚距离
            
        # 设置标题样式
        for level in range(1, 4):
            try:
                heading_style = doc.styles[f'Heading {level}']
                heading_style.font.name = FONT_NAME_EN
                heading_style._element.rPr.rFonts.set(qn('w:eastAsia'), FONT_NAME_CN)
            except Exception:
                pass

    def _add_heading(self, doc, text, level=1):
        """添加自定义标题（楷体，防止标题与后续内容分离）"""
        h = doc.add_heading(text, level=level)
        for run in h.runs:
            run.font.color.rgb = COLOR_PRIMARY if level <= 2 else COLOR_SECONDARY
            run.font.size = Pt(16) if level == 1 else (Pt(14) if level == 2 else Pt(12))
            self._set_run_font(run)
        # 设置keep_with_next防止标题与正文分页
        h.paragraph_format.keep_with_next = True
        h.paragraph_format.page_break_before = False
        h.paragraph_format.space_before = Pt(12)
        h.paragraph_format.space_after = Pt(8)
        return h

    def _add_bullet_point(self, doc, text, indent_level=0):
        """添加点列式条目（楷体）"""
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(str(text))
        run.font.size = FONT_SIZE_NORMAL
        self._set_run_font(run)
        if indent_level > 0:
            p.paragraph_format.left_indent = Cm(indent_level * 0.8)
        return p

    def _add_paragraph(self, doc, text, bold_prefix=None):
        """添加段落（楷体，支持加粗前缀）"""
        p = doc.add_paragraph()
        if bold_prefix:
            run = p.add_run(bold_prefix)
            run.font.bold = True
            run.font.size = FONT_SIZE_NORMAL
            self._set_run_font(run)
        run = p.add_run(str(text))
        run.font.size = FONT_SIZE_NORMAL
        self._set_run_font(run)
        return p

    def _add_styled_table(self, doc, headers, rows, col_widths=None, keep_together=True, full_width=False):
        """添加带样式的表格（楷体，支持防分页控制，支持全页宽）
        
        Args:
            doc: Document对象
            headers: 表头列表
            rows: 数据行列表
            col_widths: 列宽列表（cm），如果full_width=True则忽略
            keep_together: 是否防止表格跨页
            full_width: 是否全页宽（True时表格宽度等于页面内容宽度）
        """
        table = doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # 如果是全页宽，计算并设置表格宽度
        if full_width:
            section = doc.sections[-1]
            # 计算页面内容宽度 = 页面宽度 - 左边距 - 右边距
            page_content_width = section.page_width - section.left_margin - section.right_margin
            # 平均分配列宽
            col_width_each = page_content_width / len(headers)
            for row in table.rows:
                for cell in row.cells:
                    cell.width = col_width_each

        # 表头
        header_cells = table.rows[0].cells
        for i, header in enumerate(headers):
            header_cells[i].text = header
            for paragraph in header_cells[i].paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in paragraph.runs:
                    run.font.bold = True
                    run.font.size = FONT_SIZE_TABLE
                    run.font.color.rgb = RGBColor(255, 255, 255)
                    self._set_run_font(run)
            # 深蓝背景
            shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="003366"/>')
            header_cells[i]._tc.get_or_add_tcPr().append(shading)

        # 数据行
        for row_idx, row_data in enumerate(rows):
            cells = table.rows[row_idx + 1].cells
            bg_color = COLOR_LIGHT_BG if row_idx % 2 == 0 else COLOR_WHITE
            for col_idx, val in enumerate(row_data):
                cells[col_idx].text = str(val) if val is not None else "—"
                for paragraph in cells[col_idx].paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in paragraph.runs:
                        run.font.size = FONT_SIZE_TABLE
                        self._set_run_font(run)
                shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_color}"/>')
                cells[col_idx]._tc.get_or_add_tcPr().append(shading)

        # 设置列宽（仅当不是全页宽时使用col_widths参数）
        if col_widths and not full_width:
            for row in table.rows:
                for i, width in enumerate(col_widths):
                    if i < len(row.cells):
                        row.cells[i].width = Cm(width)

        # 防止表格跨页（对于小表格）
        if keep_together and len(rows) <= 8:
            try:
                tbl_pr = table._tbl.get_or_add_tblPr()
                cant_split = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
                tbl_pr.append(cant_split)
                for row in table.rows:
                    tr = row._tr
                    tr_pr = tr.get_or_add_trPr()
                    cant_split_row = parse_xml(f'<w:cantSplit {nsdecls("w")}/>')
                    tr_pr.append(cant_split_row)
            except Exception:
                pass

        doc.add_paragraph()
        return table

    def _add_image(self, doc, img_buffer, width_inches=CONTENT_WIDTH):
        """添加图片到文档（统一宽度）"""
        try:
            doc.add_picture(img_buffer, width=Inches(width_inches))
            # 图片居中
            last_paragraph = doc.paragraphs[-1]
            last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            doc.add_paragraph()
        except Exception as e:
            p = doc.add_paragraph()
            run = p.add_run(f"[图表加载失败]")
            self._set_run_font(run)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # ========== 新增章节：第一章 家庭财务健康度概览 ==========
    def _add_chapter1_health_overview(self, doc, stage1, stage2, stage3, risk_data):
        """第一章：家庭财务健康度概览"""
        self._add_heading(doc, "第一章  家庭财务健康状况概览", level=1)
        
        self._add_paragraph(doc, HEALTH_OVERVIEW_INTRO)
        
        # 1. 健康度雷达图
        health_scores = risk_data.get('health_scores', {})
        if health_scores:
            radar_img = self.viz_engine.generate_health_radar(health_scores)
            self._add_image(doc, radar_img, width_inches=5)
        
        # 2. 五大关键发现
        self._add_heading(doc, f"1.1 {TOP5_FINDINGS_TITLE}", level=2)
        key_findings = safe_get(stage2, "key_findings", "top_3_issues", default=[])
        if isinstance(key_findings, list) and len(key_findings) > 0:
            for i, finding in enumerate(key_findings[:5], 1):
                issue = safe_get(finding, 'issue') if isinstance(finding, dict) else str(finding)
                impact = safe_get(finding, 'impact') if isinstance(finding, dict) else ""
                text = f"发现{i}：{issue}"
                if impact and impact != "—":
                    text += f" — {impact}"
                self._add_bullet_point(doc, text)
        else:
            self._add_paragraph(doc, "相关数据尚待收集，完善后将自动生成分析结论。")
        
        # 3. 三大核心风险
        self._add_heading(doc, f"1.2 {TOP3_RISKS_TITLE}", level=2)
        ranking = safe_get(stage2, "risk_priority_ranking", default=[])
        if isinstance(ranking, list) and len(ranking) > 0:
            for r in ranking[:3]:
                if isinstance(r, dict):
                    risk_name = safe_get(r, 'risk_name')
                    urgency = safe_get(r, 'urgency')
                    reason = safe_get(r, 'reason')
                    urgency_icon = "【紧急】" if urgency == "高" else ("【关注】" if urgency == "中" else "【提示】")
                    self._add_bullet_point(doc, f"{urgency_icon} {risk_name}：{reason}")
        else:
            self._add_paragraph(doc, "风险优先级数据尚待生成。")
        
        # 4. 优先改善建议
        self._add_heading(doc, f"1.3 {TOP3_RECOMMENDATIONS_TITLE}", level=2)
        immediate = safe_get(stage3, "action_plan", "immediate", default=[])
        if isinstance(immediate, list) and len(immediate) > 0:
            for action in immediate[:3]:
                if isinstance(action, dict):
                    action_text = safe_get(action, 'action')
                    reason = safe_get(action, 'reason')
                    self._add_bullet_point(doc, f"{action_text} — {reason}")
        else:
            self._add_paragraph(doc, "请完成完整分析后查看改善建议。")
        
        # 5. 总体评估
        self._add_heading(doc, f"1.4 {OVERALL_ASSESSMENT_TITLE}", level=2)
        assessment = safe_get(stage2, "key_findings", "overall_assessment")
        if assessment and assessment != "—":
            self._add_paragraph(doc, assessment)
        else:
            self._add_paragraph(doc, "综合评估将在收集完整数据后自动生成。")

    # ========== 新增章节：第二章 合规声明与顾问信息 ==========
    def _add_chapter2_compliance(self, doc, agent_info):
        """第二章：合规声明与顾问信息"""
        self._add_heading(doc, "第二章  合规声明与顾问信息", level=1)
        
        # 2.1 合规声明
        self._add_heading(doc, "2.1 合规声明", level=2)
        self._add_paragraph(doc, COMPLIANCE_STATEMENT)
        
        # 2.2 顾问信息（如果有）
        if agent_info and agent_info.get("name"):
            self._add_heading(doc, "2.2 顾问执业信息", level=2)
            info_text = ADVISOR_INFO_TEMPLATE.format(
                name=agent_info.get("name", "—"),
                cert_no=agent_info.get("cert_no", "—"),
                org=agent_info.get("org", "—"),
                phone=agent_info.get("phone", "—"),
                email=agent_info.get("email", "—")
            )
            self._add_paragraph(doc, info_text)
        
        # 2.3 报告有效期
        self._add_heading(doc, "2.3 报告有效期", level=2)
        self._add_paragraph(doc, REPORT_VALIDITY_EXTENDED)
        
        # 2.4 隐私声明
        self._add_heading(doc, "2.4 隐私保护声明", level=2)
        self._add_paragraph(doc, PRIVACY_STATEMENT)

    # ========== 新增章节：第三章 家庭财务现状全面分析 ==========
    def _add_chapter3_financial_status(self, doc, stage1, stage2):
        """第三章：家庭财务现状全面分析"""
        self._add_heading(doc, "第三章  家庭财务现状全面分析", level=1)
        
        self._add_paragraph(doc, FINANCIAL_STATUS_INTRO)
        
        # 3.1 资产负债结构
        self._add_heading(doc, "3.1 资产负债结构", level=2)
        
        # 构建资产负债表数据
        assets = safe_get(stage1, "assets_liabilities", default={})
        
        # 资产表
        asset_headers = ["资产类别", "明细项目", "估值（万元）"]
        asset_rows = []
        
        # 房产
        real_estate = safe_get(assets, "real_estate", default=[])
        if isinstance(real_estate, list):
            for i, prop in enumerate(real_estate, 1):
                prop_type = safe_get(prop, "type") if isinstance(prop, dict) else "房产"
                prop_val = safe_get(prop, "estimated_value") if isinstance(prop, dict) else "—"
                asset_rows.append(["不动产", f"{prop_type}{i}", format_val(prop_val)])
        
        # 金融资产
        financial = safe_get(assets, "financial_assets", default={})
        if isinstance(financial, dict):
            savings = safe_get(financial, "savings")
            investments = safe_get(financial, "investments")
            if savings and savings != "—":
                asset_rows.append(["金融资产", "银行存款", savings])
            if investments and investments != "—":
                asset_rows.append(["金融资产", "理财/投资", investments])
        
        # 净资产
        net_worth = safe_get(assets, "net_worth_estimate")
        if net_worth and net_worth != "—":
            asset_rows.append(["净资产", "合计", format_val(net_worth, "万元")])
        
        if asset_rows:
            self._add_styled_table(doc, asset_headers, asset_rows, full_width=True)
        else:
            self._add_paragraph(doc, "资产负债数据尚待收集整理。")
        
        # 3.2 资产配置分析
        self._add_heading(doc, "3.2 资产配置分析", level=2)
        self._add_paragraph(doc, ASSET_ALLOCATION_DESC)
        
        # 生成资产配置饼图
        asset_pie_data = self._extract_asset_pie_data(stage1)
        if asset_pie_data and sum(asset_pie_data.values()) > 0:
            asset_pie_img = self.viz_engine.generate_large_asset_pie(asset_pie_data)
            self._add_image(doc, asset_pie_img, width_inches=5.5)
        
        # 3.3 收入与支出结构
        self._add_heading(doc, "3.3 收入与支出结构", level=2)
        self._add_paragraph(doc, INCOME_EXPENSE_DESC)
        
        # 收入数据
        income_sources = safe_get(stage1, "income_sources", default={})
        income_pie_data = {}
        
        primary = safe_get(income_sources, "primary_income")
        if primary and primary != "—":
            income_pie_data["主业收入"] = safe_float(safe_get(income_sources, "annual_income_estimate"), 100)
        
        secondary = safe_get(income_sources, "secondary_income")
        if secondary and secondary != "—":
            income_pie_data["其他收入"] = safe_float(secondary, 20)
        
        if not income_pie_data:
            annual_est = safe_float(safe_get(income_sources, "annual_income_estimate"), 0)
            if annual_est > 0:
                income_pie_data["家庭总收入"] = annual_est
        
        if income_pie_data and sum(income_pie_data.values()) > 0:
            income_pie_img = self.viz_engine.generate_income_source_pie(income_pie_data)
            self._add_image(doc, income_pie_img, width_inches=5.5)
        
        # 收入表格
        income_headers = ["收入类别", "年收入估算", "稳定性"]
        income_rows = []
        if primary and primary != "—":
            income_rows.append(["主业收入", primary, safe_get(income_sources, "income_stability")])
        if secondary and secondary != "—":
            income_rows.append(["其他收入", secondary, "—"])
        
        if income_rows:
            self._add_styled_table(doc, income_headers, income_rows, full_width=True)

    def _extract_asset_pie_data(self, stage1):
        """从stage1数据中提取资产配置饼图数据"""
        assets = safe_get(stage1, "assets_liabilities", default={})
        pie_data = {}
        
        # 房产
        real_estate = safe_get(assets, "real_estate", default=[])
        total_real_estate = 0
        if isinstance(real_estate, list):
            for prop in real_estate:
                val = safe_float(safe_get(prop, "estimated_value") if isinstance(prop, dict) else 0)
                total_real_estate += val
        if total_real_estate > 0:
            pie_data["不动产"] = total_real_estate
        
        # 金融资产
        financial = safe_get(assets, "financial_assets", default={})
        total_financial = 0
        if isinstance(financial, dict):
            for key in ["savings", "investments"]:
                val_str = safe_get(financial, key)
                # 尝试提取数字
                if val_str and val_str != "—":
                    val = safe_float(val_str)
                    total_financial += val
        if total_financial > 0:
            pie_data["金融资产"] = total_financial
        
        # 如果有净资产估算但没有详细数据，使用净资产
        if not pie_data:
            net_worth = safe_float(safe_get(assets, "net_worth_estimate"))
            if net_worth > 0:
                pie_data["总资产"] = net_worth
        
        return pie_data

    # ========== 新增章节：第四章 家庭成员信息档案 ==========
    def _add_chapter4_family_members(self, doc, stage1):
        """第四章：家庭成员信息档案"""
        self._add_heading(doc, "第四章  家庭成员信息档案", level=1)
        
        self._add_paragraph(doc, FAMILY_MEMBERS_INTRO)
        
        family_members = safe_get(stage1, "family_structure", "family_members_extended", default=[])
        
        if not isinstance(family_members, list) or len(family_members) == 0:
            self._add_paragraph(doc, "家庭成员详细信息尚待收集，将在后续访谈中完善。")
            return
        
        # 按成员类型排序：家主本人 → 配偶 → 子女 → 父母
        member_order = {
            "家主本人": 1, "家主": 1,
            "配偶": 2,
            "子女1": 3, "子女2": 4, "子女3": 5, "子女": 3,
            "父亲": 6, "母亲": 7, "父母": 6,
            "其他": 8, "其他亲属": 8
        }
        
        sorted_members = sorted(
            family_members, 
            key=lambda m: member_order.get(safe_get(m, "member_type") if isinstance(m, dict) else "", 99)
        )
        
        for i, member in enumerate(sorted_members, 1):
            if not isinstance(member, dict):
                continue
                
            member_type = safe_get(member, "member_type", default="家庭成员")
            name = safe_get(member, "name", default="")
            
            # 成员标题
            if name and name != "—":
                title = f"{i}. {name}（{member_type}）"
            else:
                title = f"{i}. {member_type}"
            self._add_heading(doc, title, level=2)
            
            # 基本信息
            basic_info = safe_get(member, "basic_info")
            if basic_info and basic_info != "—":
                self._add_paragraph(doc, basic_info, bold_prefix="基本信息：")
            
            # 性格与价值观
            personality = safe_get(member, "personality_values")
            if personality and personality != "—":
                self._add_paragraph(doc, personality, bold_prefix="性格与价值观：")
            
            # 发展需求
            needs = safe_get(member, "development_needs")
            if needs and needs != "—":
                self._add_paragraph(doc, needs, bold_prefix="发展需求：")
            
            # 家主期望
            expectations = safe_get(member, "client_expectations")
            if expectations and expectations != "—":
                self._add_paragraph(doc, expectations, bold_prefix="家主期望：")
            
            # 规划中的财务安排
            planned = safe_get(member, "financial_arrangement_planned")
            if planned and planned != "—":
                self._add_paragraph(doc, planned, bold_prefix="规划中的财务安排：")
            
            # 已完成的财务安排
            completed = safe_get(member, "financial_arrangement_completed")
            if completed and completed != "—":
                self._add_paragraph(doc, completed, bold_prefix="已完成的财务安排：")
            
            # 相关风险关切
            risk_concerns = safe_get(member, "risk_concerns")
            if risk_concerns and risk_concerns != "—":
                self._add_paragraph(doc, risk_concerns, bold_prefix="相关风险关切：")
            
            # 空行分隔
            doc.add_paragraph()

    # ========== 新增章节：第五章 风险预警与优化建议 ==========
    def _add_chapter5_risks_and_suggestions(self, doc, stage2, stage3, risk_data):
        """第五章：风险预警与优化建议"""
        self._add_heading(doc, "第五章  风险预警与优化建议", level=1)
        
        self._add_paragraph(doc, RISK_WARNING_INTRO)
        
        # 5.1 风险预警
        self._add_heading(doc, "5.1 风险预警", level=2)
        self._add_paragraph(doc, RISK_DASHBOARD_DESC)
        
        # 风险仪表盘
        risk_scores = self._calculate_risk_scores(stage2, risk_data)
        if risk_scores:
            dashboard_img = self.viz_engine.generate_risk_dashboard(risk_scores)
            self._add_image(doc, dashboard_img, width_inches=5.5)
        
        # 风险详细说明
        hnw_risk = safe_get(stage2, "hnw_risk_assessment", default={})
        
        # 资产混同风险
        isolation = safe_get(hnw_risk, "asset_isolation_analysis", default={})
        if isinstance(isolation, dict) and isolation:
            severity = safe_get(isolation, "asset_mixing_severity")
            if severity and severity != "—":
                self._add_paragraph(doc, f"资产混同评估：{severity}", bold_prefix="风险说明：")
                recommendation = safe_get(isolation, "recommendation")
                if recommendation and recommendation != "—":
                    self._add_paragraph(doc, recommendation, bold_prefix="建议措施：")
        
        # 传承风险
        inheritance = safe_get(hnw_risk, "inheritance_risk_analysis", default={})
        if isinstance(inheritance, dict) and inheritance:
            loss_risk = safe_get(inheritance, "generation_loss_risk")
            if loss_risk and loss_risk != "—":
                self._add_paragraph(doc, f"代际流失风险：{loss_risk}", bold_prefix="传承风险：")
        
        # 5.2 优化建议
        self._add_heading(doc, "5.2 优化建议", level=2)
        self._add_paragraph(doc, IMPROVEMENT_SUGGESTIONS_INTRO)
        
        # 保障规划建议
        plan = safe_get(stage3, "protection_plan", default={})
        priority_seq = safe_get(plan, "priority_sequence", default=[])
        
        if isinstance(priority_seq, list) and len(priority_seq) > 0:
            self._add_heading(doc, "5.2.1 保障规划建议", level=3)
            
            headers = ["优先级", "保险类型", "建议保额", "年保费估算"]
            rows = []
            for item in priority_seq[:5]:
                if isinstance(item, dict):
                    rows.append([
                        safe_get(item, "priority"),
                        safe_get(item, "insurance_type"),
                        safe_get(item, "recommended_coverage"),
                        safe_get(item, "annual_premium_estimate")
                    ])
            
            if rows:
                self._add_styled_table(doc, headers, rows, full_width=True)
        
        # 信托规划建议（如适用）
        trust = safe_get(stage3, "trust_planning", default={})
        if isinstance(trust, dict):
            insurance_trust = safe_get(trust, "insurance_trust_plan", default={})
            if isinstance(insurance_trust, dict) and safe_get(insurance_trust, "applicable") in [True, "true", "是"]:
                self._add_heading(doc, "5.2.2 信托规划建议", level=3)
                purpose = safe_get(insurance_trust, "purpose")
                if purpose and purpose != "—":
                    self._add_paragraph(doc, purpose, bold_prefix="保险金信托目的：")
                arrangement = safe_get(insurance_trust, "beneficiary_arrangement")
                if arrangement and arrangement != "—":
                    self._add_paragraph(doc, arrangement, bold_prefix="受益人安排：")

    def _calculate_risk_scores(self, stage2, risk_data):
        """计算风险仪表盘所需的评分"""
        scores = {}
        
        hnw_risk = safe_get(stage2, "hnw_risk_assessment", default={})
        
        # 资产混同风险
        isolation = safe_get(hnw_risk, "asset_isolation_analysis", default={})
        if isinstance(isolation, dict):
            severity = safe_get(isolation, "asset_mixing_severity")
            if severity == "高" or severity == "严重":
                scores["资产混同风险"] = 85
            elif severity == "中" or severity == "中等":
                scores["资产混同风险"] = 55
            else:
                scores["资产混同风险"] = 25
        else:
            scores["资产混同风险"] = 50
        
        # 传承风险
        inheritance = safe_get(hnw_risk, "inheritance_risk_analysis", default={})
        if isinstance(inheritance, dict):
            maturity = safe_get(inheritance, "inheritance_planning_maturity")
            if maturity == "高" or maturity == "完善":
                scores["传承风险"] = 20
            elif maturity == "中" or maturity == "部分":
                scores["传承风险"] = 55
            else:
                scores["传承风险"] = 75
        else:
            scores["传承风险"] = 60
        
        # 流动性风险（从health_scores提取）
        health_scores = risk_data.get('health_scores', {})
        liquidity_score = health_scores.get('流动性', 3)
        scores["流动性风险"] = max(0, min(100, (5 - liquidity_score) * 20))
        
        # 保障缺口风险
        risk_mgmt_score = health_scores.get('风险管理', 3)
        scores["保障缺口风险"] = max(0, min(100, (5 - risk_mgmt_score) * 20))
        
        return scores

    # ========== 封面 ==========
    def _add_cover(self, doc: Document, stage1: dict, risk_data: dict, 
                   agent_info: dict = None):
        """添加封面"""
        # 空行留白
        for _ in range(5):
            doc.add_paragraph()

        # 主标题
        title = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run("家庭财富健康诊断报告")
        run.font.size = Pt(28)
        run.font.bold = True
        run.font.color.rgb = COLOR_PRIMARY

        # 副标题
        subtitle = doc.add_paragraph()
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = subtitle.add_run("Family Wealth Health Diagnostic Report")
        run.font.size = Pt(14)
        run.font.color.rgb = COLOR_SECONDARY

        doc.add_paragraph()

        # 分隔线
        line = doc.add_paragraph()
        line.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = line.add_run("━" * 40)
        run.font.color.rgb = COLOR_SECONDARY
        run.font.size = Pt(10)

        doc.add_paragraph()

        # 健康度总分
        health_scores = risk_data.get('health_scores', {})
        total_score = sum(health_scores.values())
        max_score = len(health_scores) * 5 if health_scores else 30

        score_p = doc.add_paragraph()
        score_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = score_p.add_run(f"财富健康度评分：{total_score:.1f} / {max_score}")
        run.font.size = Pt(16)
        run.font.bold = True
        if total_score / max_score >= 0.7:
            run.font.color.rgb = COLOR_SUCCESS
        elif total_score / max_score >= 0.5:
            run.font.color.rgb = COLOR_GOLD
        else:
            run.font.color.rgb = COLOR_WARNING

        doc.add_paragraph()

        # 客户信息
        profile = safe_get(stage1, "client_profile", default={})
        client_name = safe_get(profile, "name", default="尊敬的客户")

        info_items = [
            f"客户姓名：{client_name}",
        ]
        
        # 代理人信息（如果有）
        if agent_info and agent_info.get("name"):
            info_items.append(f"分 析 师：{agent_info.get('name')}")
            if agent_info.get("org"):
                info_items.append(f"所属机构：{agent_info.get('org')}")
            if agent_info.get("cert_no"):
                info_items.append(f"执业证号：{agent_info.get('cert_no')}")
        else:
            info_items.append(f"分 析 师：{self.analyst_name}")
        
        info_items.append(f"报告日期：{datetime.now().strftime('%Y年%m月%d日')}")

        for item in info_items:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(item)
            run.font.size = Pt(12)
            run.font.color.rgb = COLOR_TEXT

        doc.add_paragraph()
        doc.add_paragraph()

        # 声明（移除AI字样）
        disclaimer = doc.add_paragraph()
        disclaimer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = disclaimer.add_run("本报告基于专业分析模型，仅供参考，不构成任何投资或保险购买建议")
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(153, 153, 153)
        run.font.italic = True
        self._set_run_font(run)

    # ========== 一页纸核心结论 ==========
    def _add_one_page_conclusion(self, doc: Document, stage1: dict, stage2: dict,
                                  stage3: dict, risk_data: dict):
        """一页纸核心结论页面（封面后第一页，确保不跨页）"""
        # 标题
        title = doc.add_paragraph()
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = title.add_run("核 心 结 论")
        run.font.size = Pt(22)
        run.font.bold = True
        run.font.color.rgb = COLOR_PRIMARY
        title.paragraph_format.keep_with_next = True
        title.paragraph_format.space_after = Pt(6)

        # ===== 健康度评分卡片 =====
        health_scores = risk_data.get('health_scores', {})
        total_score = sum(health_scores.values())
        max_score = len(health_scores) * 5 if health_scores else 30
        percentage = int(total_score / max_score * 100) if max_score > 0 else 0

        # 评分总览表格（紧凑布局）
        score_table = doc.add_table(rows=1, cols=3)
        score_table.alignment = WD_TABLE_ALIGNMENT.CENTER

        # 左列：总分
        cell_score = score_table.rows[0].cells[0]
        p = cell_score.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(f"{total_score:.1f}")
        run.font.size = Pt(32)
        run.font.bold = True
        if percentage >= 70:
            run.font.color.rgb = COLOR_SUCCESS
        elif percentage >= 50:
            run.font.color.rgb = COLOR_GOLD
        else:
            run.font.color.rgb = COLOR_WARNING
        p2 = cell_score.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run2 = p2.add_run(f"/ {max_score} 分")
        run2.font.size = Pt(11)
        run2.font.color.rgb = COLOR_TEXT

        # 中列：健康度等级
        cell_level = score_table.rows[0].cells[1]
        p = cell_level.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if percentage >= 70:
            level_text, level_color = "良好", COLOR_SUCCESS
        elif percentage >= 50:
            level_text, level_color = "需改善", COLOR_GOLD
        else:
            level_text, level_color = "需关注", COLOR_WARNING
        run = p.add_run(level_text)
        run.font.size = Pt(20)
        run.font.bold = True
        run.font.color.rgb = level_color
        p2 = cell_level.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run2 = p2.add_run(f"健康度 {percentage}%")
        run2.font.size = Pt(11)
        run2.font.color.rgb = COLOR_TEXT

        # 右列：六维分级统计
        cell_dims = score_table.rows[0].cells[2]
        p = cell_dims.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        excellent, medium, weak = [], [], []
        dim_names = {
            '资产配置': '资产', '法律架构': '法律', '风险管理': '风险',
            '家族治理': '治理', '教育传承': '教育', '社会责任': '责任',
            '资产隔离': '隔离'
        }
        for dim, score in health_scores.items():
            short_name = dim_names.get(dim, dim[:2])
            if score >= 4:
                excellent.append(short_name)
            elif score >= 2.5:
                medium.append(short_name)
            else:
                weak.append(short_name)
        
        if excellent:
            run = p.add_run(f"优秀: {', '.join(excellent)}\n")
            run.font.size = Pt(9)
            run.font.color.rgb = COLOR_SUCCESS
        if medium:
            run = p.add_run(f"中等: {', '.join(medium)}\n")
            run.font.size = Pt(9)
            run.font.color.rgb = COLOR_GOLD
        if weak:
            run = p.add_run(f"薄弱: {', '.join(weak)}")
            run.font.size = Pt(9)
            run.font.color.rgb = COLOR_WARNING

        # 空行（紧凑）
        spacer = doc.add_paragraph()
        spacer.paragraph_format.space_before = Pt(4)
        spacer.paragraph_format.space_after = Pt(4)

        # ===== 三大核心问题 =====
        section_title = doc.add_paragraph()
        run = section_title.add_run("▎三大核心问题")
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = COLOR_PRIMARY
        section_title.paragraph_format.keep_with_next = True
        section_title.paragraph_format.space_after = Pt(4)

        top_issues = safe_get(stage2, "key_findings", "top_3_issues", default=[])
        if isinstance(top_issues, list) and top_issues:
            for i, issue in enumerate(top_issues[:3], 1):
                if isinstance(issue, dict):
                    # 问题框（紧凑单行格式）
                    issue_p = doc.add_paragraph()
                    issue_p.paragraph_format.left_indent = Cm(0.3)
                    issue_p.paragraph_format.space_after = Pt(2)
                    
                    # 序号+问题
                    urgency = safe_get(issue, "urgency", default="")
                    urgency_icon = "🔴" if urgency == "高" else ("🟡" if urgency == "中" else "🟢")
                    run = issue_p.add_run(f"{urgency_icon} ")
                    run.font.size = Pt(10)
                    
                    issue_text = safe_get(issue, "issue", default="")
                    run = issue_p.add_run(str(issue_text)[:50])  # 限制长度
                    run.font.size = Pt(10)
                    
                    # 影响（同行显示）
                    impact = safe_get(issue, "impact", default="")
                    if impact and impact != "—":
                        run = issue_p.add_run(f" → {str(impact)[:30]}")
                        run.font.size = Pt(9)
                        run.font.color.rgb = RGBColor(100, 100, 100)
                    
                    if i < 3:
                        issue_p.paragraph_format.keep_with_next = True
        else:
            # 从risk_priority_ranking提取
            ranking = safe_get(stage2, "risk_priority_ranking", default=[])
            if isinstance(ranking, list):
                for i, r in enumerate(ranking[:3], 1):
                    if isinstance(r, dict):
                        issue_p = doc.add_paragraph()
                        issue_p.paragraph_format.left_indent = Cm(0.3)
                        issue_p.paragraph_format.space_after = Pt(2)
                        run = issue_p.add_run(f"问题{i} ")
                        run.font.bold = True
                        run.font.size = Pt(10)
                        run.font.color.rgb = COLOR_WARNING
                        run = issue_p.add_run(f"{safe_get(r, 'risk_name')}: {safe_get(r, 'reason')[:40]}")
                        run.font.size = Pt(10)
                        if i < 3:
                            issue_p.paragraph_format.keep_with_next = True

        # 空行（紧凑）
        spacer2 = doc.add_paragraph()
        spacer2.paragraph_format.space_before = Pt(4)
        spacer2.paragraph_format.space_after = Pt(4)

        # ===== 改善优先级 TOP3 =====
        priority_title = doc.add_paragraph()
        run = priority_title.add_run("▎改善优先级")
        run.font.size = Pt(13)
        run.font.bold = True
        run.font.color.rgb = COLOR_PRIMARY
        priority_title.paragraph_format.keep_with_next = True
        priority_title.paragraph_format.space_after = Pt(4)

        # 从stage3的action_plan提取
        action_plan = safe_get(stage3, "action_plan", default={})
        immediate_actions = safe_get(action_plan, "immediate", default=[])
        short_term_actions = safe_get(action_plan, "short_term", default=[])
        
        priority_items = []
        if isinstance(immediate_actions, list):
            for action in immediate_actions[:2]:
                if isinstance(action, dict):
                    priority_items.append({
                        'action': safe_get(action, "action"),
                        'timeframe': safe_get(action, "timeframe"),
                        'reason': safe_get(action, "reason"),
                    })
        if isinstance(short_term_actions, list):
            for action in short_term_actions[:1]:
                if isinstance(action, dict):
                    priority_items.append({
                        'action': safe_get(action, "action"),
                        'timeframe': safe_get(action, "timeframe"),
                        'reason': safe_get(action, "reason"),
                    })

        medals = ["🥇", "🥈", "🥉"]
        for i, item in enumerate(priority_items[:3]):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.3)
            p.paragraph_format.space_after = Pt(2)
            
            run = p.add_run(f"{medals[i]} ")
            run.font.size = Pt(10)
            
            action_text = item.get('action', '—')
            run = p.add_run(f"{str(action_text)[:40]}")
            run.font.size = Pt(10)
            
            if item.get('timeframe') and item.get('timeframe') != "—":
                run = p.add_run(f" 【{item.get('timeframe')}】")
                run.font.size = Pt(9)
                run.font.color.rgb = COLOR_SECONDARY
            
            if i < 2:
                p.paragraph_format.keep_with_next = True

        # 空行
        spacer3 = doc.add_paragraph()
        spacer3.paragraph_format.space_before = Pt(8)
        spacer3.paragraph_format.space_after = Pt(4)

        # ===== 简要合规声明 =====
        disclaimer_box = doc.add_paragraph()
        disclaimer_box.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = disclaimer_box.add_run("━" * 45)
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(200, 200, 200)
        disclaimer_box.paragraph_format.space_after = Pt(2)

        disclaimer_title = doc.add_paragraph()
        disclaimer_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = disclaimer_title.add_run("【合规声明】")
        run.font.size = Pt(9)
        run.font.bold = True
        run.font.color.rgb = COLOR_TEXT
        disclaimer_title.paragraph_format.space_after = Pt(2)

        # 获取数据完整度
        data_completeness = safe_get(stage2, "analysis_basis", "data_completeness", default="一般")
        
        # 合并为紧凑的两行
        disclaimer_text = (
            f"本报告基于客户口述信息和专业分析模型，仅供参考，不构成投资或保险购买建议。"
            f"信息完整度：{data_completeness}。具体产品配置需由持证顾问提供专业指导。报告有效期：6个月。"
        )
        
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(disclaimer_text)
        run.font.size = Pt(8)
        run.font.color.rgb = RGBColor(120, 120, 120)

    # ========== 第一部分：执行摘要 ==========
    def _add_executive_summary(self, doc: Document, stage1: dict, stage2: dict, 
                               stage3: dict, risk_data: dict):
        """第一部分：执行摘要"""
        self._add_heading(doc, "第一部分  执行摘要", level=1)

        # 总体诊断结论
        self._add_heading(doc, "1.1 诊断总结", level=2)
        
        # 优先使用stage2的key_findings
        overall = safe_get(stage2, "key_findings", "overall_assessment")
        if overall == "—":
            overall = safe_get(stage3, "executive_summary")
        
        if overall and overall != "—":
            p = doc.add_paragraph()
            p.add_run(str(overall))
            p.paragraph_format.left_indent = Cm(0.5)
        else:
            p = doc.add_paragraph()
            p.add_run("基于您提供的信息，我们对您的家庭财务状况进行了全面分析。"
                     "报告将从资产配置、风险保障、教育规划、养老准备等维度，"
                     "为您提供客观的诊断结果和改善建议。")

        # 健康度雷达图
        self._add_heading(doc, "1.2 财富健康度评估", level=2)
        health_scores = risk_data.get('health_scores', {})
        if health_scores:
            radar_img = self.viz_engine.generate_health_radar(health_scores)
            self._add_image(doc, radar_img, width_inches=4.5)

        # 三大核心问题
        self._add_heading(doc, "1.3 需要关注的核心问题", level=2)
        
        top_issues = safe_get(stage2, "key_findings", "top_3_issues", default=[])
        if isinstance(top_issues, list) and top_issues:
            headers = ["问题", "紧迫度", "潜在影响"]
            rows = []
            for issue in top_issues[:3]:
                if isinstance(issue, dict):
                    rows.append([
                        safe_get(issue, "issue"),
                        safe_get(issue, "urgency"),
                        safe_get(issue, "impact"),
                    ])
            if rows:
                self._add_styled_table(doc, headers, rows, col_widths=[6, 2, 6])
        else:
            # 从risk_priority_ranking提取
            ranking = safe_get(stage2, "risk_priority_ranking", default=[])
            if isinstance(ranking, list) and ranking:
                for i, r in enumerate(ranking[:3], 1):
                    if isinstance(r, dict):
                        p = doc.add_paragraph(style="List Bullet")
                        run = p.add_run(f"{safe_get(r, 'risk_name')}")
                        run.font.bold = True
                        p.add_run(f"：{safe_get(r, 'reason')}")

    # ========== 第二部分：客户画像与现状分析 ==========
    def _add_section_profile(self, doc: Document, stage1: dict, stage2: dict, risk_data: dict):
        """第二部分：客户画像与现状分析"""
        self._add_heading(doc, "第二部分  客户画像与现状分析", level=1)

        # 2.1 基本信息
        self._add_heading(doc, "2.1 客户基本信息", level=2)
        profile = safe_get(stage1, "client_profile", default={})
        rows = [
            ["姓名", safe_get(profile, "name"), "年龄", format_val(safe_get(profile, "age"), "岁")],
            ["性别", safe_get(profile, "gender"), "职业", safe_get(profile, "occupation")],
            ["企业类型", safe_get(profile, "company_type"), "是否企业主",
             "是" if safe_get(profile, "is_business_owner") is True else ("否" if safe_get(profile, "is_business_owner") is False else "—")],
        ]

        table = doc.add_table(rows=len(rows), cols=4)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for r_idx, row_data in enumerate(rows):
            cells = table.rows[r_idx].cells
            for c_idx, val in enumerate(row_data):
                cells[c_idx].text = str(val) if val else "—"
                for p in cells[c_idx].paragraphs:
                    for run in p.runs:
                        run.font.size = Pt(10)
                    if c_idx % 2 == 0:
                        for run in p.runs:
                            run.font.bold = True
                        shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{COLOR_LIGHT_BG}"/>')
                        cells[c_idx]._tc.get_or_add_tcPr().append(shading)
        doc.add_paragraph()

        # 2.2 家庭结构
        self._add_heading(doc, "2.2 家庭结构", level=2)
        family = safe_get(stage1, "family_structure", default={})

        p = doc.add_paragraph()
        p.add_run("婚姻状况：").bold = True
        p.add_run(safe_get(family, "marital_status"))

        spouse = safe_get(family, "spouse", default={})
        if isinstance(spouse, dict) and spouse:
            p = doc.add_paragraph()
            p.add_run("配偶信息：").bold = True
            p.add_run(f"年龄 {format_val(safe_get(spouse, 'age'))}，"
                     f"职业 {safe_get(spouse, 'occupation', default='—')}，"
                     f"收入 {safe_get(spouse, 'income', default='—')}")

        children = safe_get(family, "children", default=[])
        if isinstance(children, list) and children:
            p = doc.add_paragraph()
            p.add_run("子女信息：").bold = True
            for i, child in enumerate(children, 1):
                if isinstance(child, dict):
                    doc.add_paragraph(
                        f"  第{i}个孩子：年龄 {format_val(safe_get(child, 'age'))}，"
                        f"教育阶段 {safe_get(child, 'education_stage', default='—')}，"
                        f"教育规划 {safe_get(child, 'education_plan', default='—')}",
                        style="List Bullet",
                    )

        parents = safe_get(family, "parents", default={})
        if isinstance(parents, dict) and parents:
            p = doc.add_paragraph()
            p.add_run("父母赡养：").bold = True
            need = safe_get(parents, "need_support")
            p.add_run(f"{'需要赡养' if need is True else ('不需要' if need is False else '—')}，"
                     f"健康状况 {safe_get(parents, 'health_status', default='—')}")

        # 家庭成员关系图
        family_data = {
            'client_name': safe_get(profile, "name", default="客户"),
            'client_age': safe_get(profile, "age"),
            'client_occupation': safe_get(profile, "occupation"),
            'spouse': spouse if isinstance(spouse, dict) else {},
            'children': children if isinstance(children, list) else [],
            'parents': parents if isinstance(parents, dict) else {},
        }
        try:
            family_img = self.viz_engine.generate_family_structure(family_data)
            self._add_image(doc, family_img, width_inches=5)
        except Exception:
            pass  # 图表生成失败时跳过

        # 2.3 收入与资产结构
        self._add_heading(doc, "2.3 收入与资产状况", level=2)
        income = safe_get(stage1, "income_sources", default={})
        
        p = doc.add_paragraph()
        p.add_run("主要收入：").bold = True
        p.add_run(safe_get(income, "primary_income"))

        annual = safe_get(income, "annual_income_estimate")
        if annual and annual != "—":
            p = doc.add_paragraph()
            p.add_run("年收入估算：").bold = True
            run = p.add_run(f"{annual}万元")
            run.font.bold = True
            run.font.color.rgb = COLOR_ACCENT

        # 收入结构饼图
        income_data = {}
        primary = safe_get(income, "primary_income")
        secondary = safe_get(income, "secondary_income")
        annual_val = safe_float(annual, 50)
        
        if primary and primary != "—":
            if secondary and secondary != "—":
                income_data["主要收入"] = annual_val * 0.8
                income_data["其他收入"] = annual_val * 0.2
            else:
                income_data["主要收入"] = annual_val
        
        if income_data and len(income_data) > 0:
            try:
                income_pie = self.viz_engine.generate_income_pie(income_data)
                self._add_image(doc, income_pie, width_inches=4)
            except Exception:
                pass

        # 资产负债
        assets = safe_get(stage1, "assets_liabilities", default={})
        real_estate = safe_get(assets, "real_estate", default=[])
        if isinstance(real_estate, list) and real_estate:
            headers = ["类型", "估值（万元）", "贷款情况", "月供"]
            rows = []
            for prop in real_estate:
                if isinstance(prop, dict):
                    mortgage = "有贷款" if safe_get(prop, "has_mortgage") is True else ("无贷款" if safe_get(prop, "has_mortgage") is False else "—")
                    rows.append([
                        safe_get(prop, "type"),
                        safe_get(prop, "estimated_value"),
                        mortgage,
                        safe_get(prop, "monthly_payment"),
                    ])
            if rows:
                p = doc.add_paragraph()
                p.add_run("房产信息：").bold = True
                self._add_styled_table(doc, headers, rows, col_widths=[3, 3, 3, 3])

        net = safe_get(assets, "net_worth_estimate")
        if net and net != "—":
            p = doc.add_paragraph()
            p.add_run("净资产估算：").bold = True
            run = p.add_run(f"{net}万元")
            run.font.bold = True
            run.font.color.rgb = COLOR_ACCENT

        # 资产配置图
        asset_data = {}
        if real_estate:
            total_re = sum(safe_float(p.get('estimated_value', 0)) for p in real_estate if isinstance(p, dict))
            if total_re > 0:
                asset_data["不动产"] = total_re
        
        financial = safe_get(assets, "financial_assets", default={})
        if isinstance(financial, dict):
            savings = safe_float(safe_get(financial, "savings"), 0)
            investments = safe_float(safe_get(financial, "investments"), 0)
            if savings > 0:
                asset_data["存款储蓄"] = savings
            if investments > 0:
                asset_data["投资理财"] = investments
        
        if asset_data and len(asset_data) > 1:
            try:
                asset_img = self.viz_engine.generate_asset_allocation(asset_data)
                self._add_image(doc, asset_img, width_inches=5)
            except Exception:
                pass

        # 2.4 风险偏好与核心关切
        self._add_heading(doc, "2.4 风险偏好与核心关切", level=2)
        
        risk_pref = safe_get(stage1, "risk_preference", default={})
        if isinstance(risk_pref, dict):
            p = doc.add_paragraph()
            p.add_run("投资态度：").bold = True
            p.add_run(safe_get(risk_pref, "investment_attitude"))
            
            p = doc.add_paragraph()
            p.add_run("保险意识：").bold = True
            p.add_run(safe_get(risk_pref, "insurance_awareness"))

        concerns = safe_get(stage1, "core_concerns", default=[])
        if isinstance(concerns, list) and concerns:
            headers = ["关切内容", "类型", "紧迫度", "来源"]
            rows = []
            for c in concerns:
                if isinstance(c, dict):
                    rows.append([
                        safe_get(c, "concern"),
                        safe_get(c, "type"),
                        safe_get(c, "urgency"),
                        safe_get(c, "source"),
                    ])
            self._add_styled_table(doc, headers, rows, col_widths=[5, 3, 2, 2])

            # 核心关切矩阵图
            concern_data = []
            for c in concerns[:8]:
                if isinstance(c, dict):
                    concern_data.append({
                        'concern': safe_get(c, 'concern'),
                        'urgency': safe_get(c, 'urgency'),
                        'importance': safe_get(c, 'urgency'),  # 简化处理
                    })
            if concern_data:
                try:
                    concern_img = self.viz_engine.generate_concern_matrix(concern_data)
                    self._add_image(doc, concern_img, width_inches=4.5)
                except Exception:
                    pass

    # ========== 第三部分：问题诊断与风险预警 ==========
    def _add_section_diagnosis(self, doc: Document, stage2: dict, risk_data: dict):
        """第三部分：问题诊断与风险预警"""
        self._add_heading(doc, "第三部分  问题诊断与风险预警", level=1)

        # 3.1 分析基础
        basis = safe_get(stage2, "analysis_basis", default={})
        self._add_heading(doc, "3.1 分析基础", level=2)
        headers = ["年收入（万元）", "年支出（万元）", "总负债（万元）", "数据完整度"]
        rows = [[
            safe_get(basis, "annual_income"),
            safe_get(basis, "annual_expense"),
            safe_get(basis, "total_liabilities"),
            safe_get(basis, "data_completeness"),
        ]]
        self._add_styled_table(doc, headers, rows)

        assumptions = safe_get(basis, "assumptions", default=[])
        if isinstance(assumptions, list) and assumptions:
            p = doc.add_paragraph()
            p.add_run("分析假设条件：").bold = True
            for a in assumptions[:5]:
                doc.add_paragraph(str(a), style="List Bullet")

        # 3.2 保障缺口汇总
        self._add_heading(doc, "3.2 保障缺口诊断", level=2)
        
        # 缺口汇总表
        gap_headers = ["风险类型", "现有保额", "建议保额", "缺口", "紧迫度"]
        gap_rows = []
        gap_chart_data = []

        for gap_key, gap_name in [
            ("life_insurance_gap", "寿险保障"),
            ("critical_illness_gap", "重疾险保障"),
        ]:
            g = safe_get(stage2, gap_key, default={})
            if isinstance(g, dict):
                current = safe_get(g, "current_coverage", default=0)
                recommended = safe_get(g, "recommended_coverage", default=0)
                gap = safe_get(g, "gap", default=0)
                gap_rows.append([
                    gap_name,
                    format_val(current, "万"),
                    format_val(recommended, "万"),
                    format_val(gap, "万"),
                    safe_get(g, "urgency"),
                ])
                gap_chart_data.append({
                    'name': gap_name,
                    'current': safe_float(current),
                    'recommended': safe_float(recommended),
                })

        # 教育金
        edu = safe_get(stage2, "education_fund_gap", default={})
        if isinstance(edu, dict) and safe_get(edu, "applicable") not in [False, "false"]:
            total_gap = safe_get(edu, "total_gap", default=0)
            gap_rows.append([
                "教育金",
                "—",
                "—",
                format_val(total_gap, "万"),
                safe_get(edu, "urgency"),
            ])

        # 养老金
        ret = safe_get(stage2, "retirement_fund_gap", default={})
        if isinstance(ret, dict):
            current = safe_get(ret, "current_retirement_savings", default=0)
            need = safe_get(ret, "total_retirement_need", default=0)
            gap = safe_get(ret, "gap", default=0)
            gap_rows.append([
                "养老金",
                format_val(current, "万"),
                format_val(need, "万"),
                format_val(gap, "万"),
                safe_get(ret, "urgency"),
            ])
            gap_chart_data.append({
                'name': '养老金',
                'current': safe_float(current),
                'recommended': safe_float(need),
            })

        self._add_styled_table(doc, gap_headers, gap_rows, col_widths=[3, 2.5, 2.5, 2.5, 2])

        # 保障缺口对比图
        if gap_chart_data:
            try:
                gap_img = self.viz_engine.generate_gap_comparison(gap_chart_data)
                self._add_image(doc, gap_img, width_inches=5.5)
            except Exception:
                pass

        # 各缺口详细说明
        for gap_key, title in [
            ("life_insurance_gap", "寿险保障缺口"),
            ("critical_illness_gap", "重疾险保障缺口"),
        ]:
            g = safe_get(stage2, gap_key, default={})
            if not isinstance(g, dict):
                continue

            p = doc.add_paragraph()
            run = p.add_run(f"{title}：")
            run.font.bold = True
            
            calc = safe_get(g, "calculation", default={})
            formula = safe_get(calc, "formula", default="—")
            if formula and formula != "—":
                p.add_run(str(formula))

            impact = safe_get(g, "potential_impact")
            if impact and impact != "—":
                p = doc.add_paragraph()
                p.add_run("潜在影响：").bold = True
                run = p.add_run(str(impact))
                run.font.color.rgb = COLOR_WARNING

        # 教育金详情
        if isinstance(edu, dict) and safe_get(edu, "applicable") not in [False, "false"]:
            children_plans = safe_get(edu, "children_plans", default=[])
            if isinstance(children_plans, list) and children_plans:
                try:
                    edu_img = self.viz_engine.generate_education_progress(children_plans)
                    self._add_image(doc, edu_img, width_inches=5)
                except Exception:
                    pass

        # 养老金详情
        if isinstance(ret, dict):
            try:
                ret_img = self.viz_engine.generate_retirement_waterfall(ret)
                self._add_image(doc, ret_img, width_inches=5)
            except Exception:
                pass

        # 3.3 风险情景分析（核心）
        self._add_heading(doc, "3.3 风险情景分析", level=2)
        
        p = doc.add_paragraph()
        p.add_run("以下情景分析帮助您理解潜在风险的影响程度，以便更好地进行财务规划：")
        p.paragraph_format.space_after = Pt(12)

        # 情景1：身故
        scenario_death = risk_data.get('scenario_death', {})
        self._add_scenario_box(doc, "情景一：家庭经济支柱意外身故",
                             scenario_death.get('scenario_description', ''),
                             [
                                 f"月收入缺口：{scenario_death.get('monthly_income_loss', 0):.1f}万元",
                                 f"可支撑时间：约{scenario_death.get('family_financial_sustainability', 0)}个月",
                                 f"生活水平影响：预计下降{scenario_death.get('living_standard_decline', 0)}%",
                             ])

        # 情景2：重疾
        scenario_illness = risk_data.get('scenario_critical_illness', {})
        self._add_scenario_box(doc, "情景二：主要收入者罹患重大疾病",
                             scenario_illness.get('scenario_description', ''),
                             [
                                 f"治疗费用估算：{scenario_illness.get('treatment_cost_estimate', 0):.0f}万元",
                                 f"康复期收入损失：{scenario_illness.get('income_loss_during_recovery', 0):.0f}万元",
                                 f"储蓄可支撑：约{scenario_illness.get('savings_depletion_months', 0):.0f}个月",
                             ])

        # 情景3：不改善
        scenario_no_action = risk_data.get('scenario_no_action', {})
        self._add_scenario_box(doc, "情景三：不采取改善措施的10年后",
                             scenario_no_action.get('scenario_description', ''),
                             [
                                 f"缺口扩大：约{scenario_no_action.get('gap_expansion_rate', 0):.0f}%",
                                 f"退休生活：{scenario_no_action.get('retirement_living_standard', '待评估')}",
                             ])

        # 情景4：企业债务危机（高净值企业主专属）
        scenario_enterprise = risk_data.get('scenario_enterprise_crisis', {})
        if scenario_enterprise.get('applicable'):
            self._add_scenario_box(doc, "情景四：企业债务危机与资产追索",
                                 scenario_enterprise.get('scenario_description', ''),
                                 [
                                     f"风险资产：约{scenario_enterprise.get('asset_at_risk', 0):.0f}万元",
                                     f"企业债务暴露：{scenario_enterprise.get('enterprise_debt_exposure', 0):.0f}万元",
                                     f"现有保护措施：{scenario_enterprise.get('protection_status', '无')}",
                                 ])

        # 情景5：财富传承失败（高净值家庭专属）
        scenario_inheritance = risk_data.get('scenario_inheritance_failure', {})
        if scenario_inheritance.get('applicable'):
            self._add_scenario_box(doc, "情景五：财富传承失败与家族纠纷",
                                 scenario_inheritance.get('scenario_description', ''),
                                 [
                                     f"面临风险的财富：约{scenario_inheritance.get('wealth_at_risk', 0):.0f}万元",
                                     f"传承规划成熟度：{scenario_inheritance.get('inheritance_planning_maturity', 0):.0f}/5分",
                                     f"婚姻财产风险评分：{scenario_inheritance.get('marriage_property_risk_score', 0):.0f}/10分",
                                 ])

        # 风险情景影响雷达图
        risk_matrix = risk_data.get('risk_impact_matrix', {})
        if risk_matrix:
            try:
                radar_img = self.viz_engine.generate_risk_scenario_radar(risk_matrix)
                self._add_image(doc, radar_img, width_inches=4.5)
            except Exception:
                pass

        # 现金流压力测试图
        cashflow = risk_data.get('cashflow_projection', {})
        if cashflow:
            try:
                cashflow_img = self.viz_engine.generate_cashflow_stress_test(
                    cashflow.get('normal_flow', []),
                    cashflow.get('stress_flow', []),
                    cashflow.get('years', [])
                )
                self._add_image(doc, cashflow_img, width_inches=5.5)
            except Exception:
                pass

        # 3.4 其他风险识别
        additional_risks = safe_get(stage2, "additional_risks", default=[])
        applicable_risks = [r for r in additional_risks if isinstance(r, dict) and r.get('applicable') is True]
        
        if applicable_risks:
            self._add_heading(doc, "3.4 其他需关注的风险", level=2)
            for risk in applicable_risks:
                p = doc.add_paragraph()
                run = p.add_run(f"• {safe_get(risk, 'risk_type')}：")
                run.font.bold = True
                p.add_run(safe_get(risk, 'description'))
                
                suggestion = safe_get(risk, 'suggestion')
                if suggestion and suggestion != "—":
                    p = doc.add_paragraph()
                    p.add_run("  建议：").bold = True
                    p.add_run(str(suggestion))

        # 3.5 风险优先级
        ranking = safe_get(stage2, "risk_priority_ranking", default=[])
        if isinstance(ranking, list) and ranking:
            self._add_heading(doc, "3.5 风险处理优先级", level=2)
            headers = ["优先级", "风险名称", "理由", "不处理的后果"]
            rows = []
            for r in ranking[:5]:
                if isinstance(r, dict):
                    rows.append([
                        safe_get(r, "rank"),
                        safe_get(r, "risk_name"),
                        safe_get(r, "reason"),
                        safe_get(r, "potential_consequence", default="—"),
                    ])
            self._add_styled_table(doc, headers, rows, col_widths=[1.5, 3, 4.5, 4.5])

    def _add_scenario_box(self, doc, title, description, key_points):
        """添加情景分析框（防止分页割裂）"""
        # 标题（与下文保持在同一页）
        p = doc.add_paragraph()
        run = p.add_run(f"▎{title}")
        run.font.bold = True
        run.font.color.rgb = COLOR_SECONDARY
        run.font.size = Pt(12)
        p.paragraph_format.keep_with_next = True

        # 描述
        if description:
            p = doc.add_paragraph()
            p.add_run(str(description))
            p.paragraph_format.left_indent = Cm(0.5)
            p.paragraph_format.keep_with_next = True if key_points else False

        # 关键数据
        for i, point in enumerate(key_points):
            p = doc.add_paragraph(style="List Bullet")
            p.add_run(str(point))
            p.paragraph_format.left_indent = Cm(1)
            # 除最后一个外，都与下一个保持同页
            if i < len(key_points) - 1:
                p.paragraph_format.keep_with_next = True

        doc.add_paragraph()  # 空行

    # ========== 第四部分：信托与传承规划 ==========
    def _has_trust_or_succession_content(self, stage3: dict, stage2: dict) -> bool:
        """判断是否需要展示信托与传承规划章节"""
        trust_planning = safe_get(stage3, "trust_planning", default={})
        inheritance = safe_get(stage3, "inheritance_planning", default={})
        isolation = safe_get(stage3, "asset_isolation_strategy", default={})
        
        if isinstance(trust_planning, dict) and trust_planning.get("applicable") is True:
            return True
        if isinstance(inheritance, dict) and inheritance.get("applicable") is True:
            return True
        if isinstance(isolation, dict) and isolation.get("applicable") is True:
            return True
        
        # 检查Stage2中的HNW评估是否有显著发现
        hnw = safe_get(stage2, "hnw_risk_assessment", default={})
        if isinstance(hnw, dict):
            trust_suit = safe_get(hnw, "trust_suitability", default={})
            if isinstance(trust_suit, dict):
                for key in ("family_trust", "insurance_trust"):
                    sub = safe_get(trust_suit, key, default={})
                    if isinstance(sub, dict) and sub.get("applicable") is True:
                        return True
        return False

    def _add_section_trust_succession(self, doc: Document, stage3: dict, stage1: dict, stage2: dict):
        """第四部分：信托与传承规划（高净值客户专属）"""
        self._add_heading(doc, "第四部分  信托与传承规划", level=1)

        p = doc.add_paragraph()
        p.add_run("基于您的资产规模和家庭情况，我们为您提供以下信托与传承规划建议。"
                  "信托工具可有效实现资产隔离、定向传承和长期管理，是高净值家庭财富规划的核心组成部分。")
        p.paragraph_format.space_after = Pt(12)

        # 4.1 信托规划总体策略
        trust = safe_get(stage3, "trust_planning", default={})
        if isinstance(trust, dict) and trust.get("applicable") is True:
            self._add_heading(doc, "4.1 信托规划总体策略", level=2)
            
            strategy = safe_get(trust, "overall_strategy")
            if strategy and strategy != "—":
                p = doc.add_paragraph()
                p.add_run(str(strategy))
                p.paragraph_format.left_indent = Cm(0.5)

            # 保险金信托方案
            ins_trust = safe_get(trust, "insurance_trust_plan", default={})
            if isinstance(ins_trust, dict) and ins_trust.get("applicable") is True:
                p = doc.add_paragraph()
                run = p.add_run("▎保险金信托方案")
                run.font.bold = True
                run.font.color.rgb = COLOR_SECONDARY
                run.font.size = Pt(12)

                purpose = safe_get(ins_trust, "purpose")
                if purpose and purpose != "—":
                    p = doc.add_paragraph()
                    p.add_run("核心目的：").bold = True
                    p.add_run(str(purpose))

                linked = safe_get(ins_trust, "linked_policies", default=[])
                if isinstance(linked, list) and linked:
                    p = doc.add_paragraph()
                    p.add_run("建议对接保单：").bold = True
                    for policy in linked:
                        doc.add_paragraph(str(policy), style="List Bullet")

                beneficiary = safe_get(ins_trust, "beneficiary_arrangement")
                if beneficiary and beneficiary != "—":
                    p = doc.add_paragraph()
                    p.add_run("受益人安排：").bold = True
                    p.add_run(str(beneficiary))

                dist_rules = safe_get(ins_trust, "distribution_rules")
                if dist_rules and dist_rules != "—":
                    p = doc.add_paragraph()
                    p.add_run("分配规则：").bold = True
                    p.add_run(str(dist_rules))

                cost = safe_get(ins_trust, "estimated_annual_cost")
                if cost and cost != "—":
                    p = doc.add_paragraph()
                    p.add_run("预估年管理费：").bold = True
                    p.add_run(f"{cost}万元")

                legal = safe_get(ins_trust, "legal_basis")
                if legal and legal != "—":
                    p = doc.add_paragraph()
                    p.add_run("法律依据：").bold = True
                    run = p.add_run(str(legal))
                    run.font.size = Pt(9)
                    run.font.color.rgb = RGBColor(102, 102, 102)

                warnings = safe_get(ins_trust, "warnings", default=[])
                if isinstance(warnings, list) and warnings:
                    p = doc.add_paragraph()
                    p.add_run("注意事项：").bold = True
                    for w in warnings:
                        doc.add_paragraph(str(w), style="List Bullet")

                doc.add_paragraph()

            # 家族信托方案
            fam_trust = safe_get(trust, "family_trust_plan", default={})
            if isinstance(fam_trust, dict) and fam_trust.get("applicable") is True:
                p = doc.add_paragraph()
                run = p.add_run("▎家族信托方案")
                run.font.bold = True
                run.font.color.rgb = COLOR_SECONDARY
                run.font.size = Pt(12)

                purpose = safe_get(fam_trust, "purpose")
                if purpose and purpose != "—":
                    p = doc.add_paragraph()
                    p.add_run("核心目的：").bold = True
                    p.add_run(str(purpose))

                scale = safe_get(fam_trust, "recommended_scale")
                if scale and scale != "—":
                    p = doc.add_paragraph()
                    p.add_run("建议信托规模：").bold = True
                    run = p.add_run(f"{scale}万元")
                    run.font.bold = True
                    run.font.color.rgb = COLOR_ACCENT

                asset_types = safe_get(fam_trust, "asset_types", default=[])
                if isinstance(asset_types, list) and asset_types:
                    p = doc.add_paragraph()
                    p.add_run("建议装入资产：").bold = True
                    p.add_run("、".join(str(a) for a in asset_types))

                governance = safe_get(fam_trust, "governance_structure")
                if governance and governance != "—":
                    p = doc.add_paragraph()
                    p.add_run("治理结构：").bold = True
                    p.add_run(str(governance))

                dist_plan = safe_get(fam_trust, "distribution_plan")
                if dist_plan and dist_plan != "—":
                    p = doc.add_paragraph()
                    p.add_run("分配方案：").bold = True
                    p.add_run(str(dist_plan))

                # 费用信息表
                setup_cost = safe_get(fam_trust, "estimated_setup_cost")
                annual_cost = safe_get(fam_trust, "estimated_annual_cost")
                if (setup_cost and setup_cost != "—") or (annual_cost and annual_cost != "—"):
                    headers = ["费用项目", "金额"]
                    rows = []
                    if setup_cost and setup_cost != "—":
                        rows.append(["设立费用", f"{setup_cost}万元"])
                    if annual_cost and annual_cost != "—":
                        rows.append(["年管理费", f"{annual_cost}万元"])
                    self._add_styled_table(doc, headers, rows, col_widths=[4, 4])

                legal = safe_get(fam_trust, "legal_basis")
                if legal and legal != "—":
                    p = doc.add_paragraph()
                    p.add_run("法律依据：").bold = True
                    run = p.add_run(str(legal))
                    run.font.size = Pt(9)
                    run.font.color.rgb = RGBColor(102, 102, 102)

                warnings = safe_get(fam_trust, "warnings", default=[])
                if isinstance(warnings, list) and warnings:
                    p = doc.add_paragraph()
                    p.add_run("注意事项：").bold = True
                    for w in warnings:
                        doc.add_paragraph(str(w), style="List Bullet")

                doc.add_paragraph()

            # 家庭服务信托方案
            svc_trust = safe_get(trust, "family_service_trust_plan", default={})
            if isinstance(svc_trust, dict) and svc_trust.get("applicable") is True:
                p = doc.add_paragraph()
                run = p.add_run("▎家庭服务信托方案")
                run.font.bold = True
                run.font.color.rgb = COLOR_SECONDARY
                run.font.size = Pt(12)

                purpose = safe_get(svc_trust, "purpose")
                if purpose and purpose != "—":
                    p = doc.add_paragraph()
                    p.add_run("核心目的：").bold = True
                    p.add_run(str(purpose))

                scope = safe_get(svc_trust, "service_scope", default=[])
                if isinstance(scope, list) and scope:
                    p = doc.add_paragraph()
                    p.add_run("服务范围：").bold = True
                    p.add_run("、".join(str(s) for s in scope))

                cost = safe_get(svc_trust, "estimated_annual_cost")
                if cost and cost != "—":
                    p = doc.add_paragraph()
                    p.add_run("预估年管理费：").bold = True
                    p.add_run(f"{cost}万元")

                doc.add_paragraph()

            # 整体信托架构说明
            arch = safe_get(trust, "recommended_architecture")
            if arch and arch != "—":
                p = doc.add_paragraph()
                run = p.add_run("▎推荐整体信托架构")
                run.font.bold = True
                run.font.color.rgb = COLOR_SECONDARY
                run.font.size = Pt(12)
                
                p = doc.add_paragraph()
                p.add_run(str(arch))
                p.paragraph_format.left_indent = Cm(0.5)

            # 信托架构可视化
            try:
                trust_viz_data = self._prepare_trust_architecture_data(trust)
                if trust_viz_data:
                    trust_img = self.viz_engine.generate_trust_architecture(trust_viz_data)
                    self._add_image(doc, trust_img, width_inches=5.5)
            except Exception:
                pass

            # 实施步骤
            impl_seq = safe_get(trust, "implementation_sequence", default=[])
            if isinstance(impl_seq, list) and impl_seq:
                p = doc.add_paragraph()
                run = p.add_run("▎信托实施步骤")
                run.font.bold = True
                run.font.color.rgb = COLOR_SECONDARY
                run.font.size = Pt(12)

                headers = ["步骤", "行动", "产品类型", "优先原因"]
                rows = []
                for step in impl_seq:
                    if isinstance(step, dict):
                        rows.append([
                            safe_get(step, "step"),
                            safe_get(step, "action"),
                            safe_get(step, "product_type"),
                            safe_get(step, "reason"),
                        ])
                if rows:
                    self._add_styled_table(doc, headers, rows, col_widths=[1.5, 4, 3, 4])

        # 4.2 资产隔离策略
        isolation = safe_get(stage3, "asset_isolation_strategy", default={})
        if isinstance(isolation, dict) and isolation.get("applicable") is True:
            self._add_heading(doc, "4.2 资产隔离策略", level=2)

            urgency = safe_get(isolation, "urgency_level")
            if urgency and urgency != "—":
                p = doc.add_paragraph()
                p.add_run("隔离紧迫度：").bold = True
                run = p.add_run(str(urgency))
                run.font.bold = True
                if urgency == "高":
                    run.font.color.rgb = COLOR_WARNING
                elif urgency == "中":
                    run.font.color.rgb = COLOR_GOLD

            # 企业与个人资产分离
            ent_sep = safe_get(isolation, "enterprise_personal_separation", default={})
            if isinstance(ent_sep, dict) and ent_sep.get("applicable") is True:
                p = doc.add_paragraph()
                run = p.add_run("▎企业与个人资产分离")
                run.font.bold = True
                run.font.color.rgb = COLOR_SECONDARY

                risk = safe_get(ent_sep, "current_risk")
                if risk and risk != "—":
                    p = doc.add_paragraph()
                    p.add_run("当前风险：").bold = True
                    run = p.add_run(str(risk))
                    run.font.color.rgb = COLOR_WARNING

                steps = safe_get(ent_sep, "separation_steps", default=[])
                if isinstance(steps, list) and steps:
                    p = doc.add_paragraph()
                    p.add_run("分离步骤：").bold = True
                    for s in steps:
                        doc.add_paragraph(str(s), style="List Bullet")

            # 保险防火墙
            ins_firewall = safe_get(isolation, "insurance_firewall", default={})
            if isinstance(ins_firewall, dict):
                strategy = safe_get(ins_firewall, "strategy")
                if strategy and strategy != "—":
                    p = doc.add_paragraph()
                    run = p.add_run("▎保险防火墙策略")
                    run.font.bold = True
                    run.font.color.rgb = COLOR_SECONDARY

                    p = doc.add_paragraph()
                    p.add_run(str(strategy))

                    products = safe_get(ins_firewall, "recommended_products", default=[])
                    if isinstance(products, list) and products:
                        headers = ["险种类型", "保额（万元）", "隔离目的"]
                        rows = []
                        for prod in products:
                            if isinstance(prod, dict):
                                rows.append([
                                    safe_get(prod, "insurance_type"),
                                    safe_get(prod, "coverage"),
                                    safe_get(prod, "purpose"),
                                ])
                        if rows:
                            self._add_styled_table(doc, headers, rows, col_widths=[3, 3, 7])

            # 信托隔离策略
            trust_iso = safe_get(isolation, "trust_based_isolation", default={})
            if isinstance(trust_iso, dict):
                strategy = safe_get(trust_iso, "strategy")
                if strategy and strategy != "—":
                    p = doc.add_paragraph()
                    run = p.add_run("▎信托隔离策略")
                    run.font.bold = True
                    run.font.color.rgb = COLOR_SECONDARY

                    p = doc.add_paragraph()
                    p.add_run(str(strategy))

                    conditions = safe_get(trust_iso, "effectiveness_conditions", default=[])
                    if isinstance(conditions, list) and conditions:
                        p = doc.add_paragraph()
                        p.add_run("隔离生效条件：").bold = True
                        for c in conditions:
                            doc.add_paragraph(str(c), style="List Bullet")

            # 时机提醒
            timing = safe_get(isolation, "timing_warnings", default=[])
            if isinstance(timing, list) and timing:
                p = doc.add_paragraph()
                run = p.add_run("重要时机提醒：")
                run.font.bold = True
                run.font.color.rgb = COLOR_WARNING
                for t in timing:
                    doc.add_paragraph(str(t), style="List Bullet")

        # 4.3 传承规划
        inheritance = safe_get(stage3, "inheritance_planning", default={})
        if isinstance(inheritance, dict) and inheritance.get("applicable") is True:
            self._add_heading(doc, "4.3 财富传承规划", level=2)

            overall = safe_get(inheritance, "overall_assessment")
            if overall and overall != "—":
                p = doc.add_paragraph()
                p.add_run(str(overall))
                p.paragraph_format.left_indent = Cm(0.5)

            # 代际规划
            gen_plans = safe_get(inheritance, "generation_plans", default=[])
            if isinstance(gen_plans, list) and gen_plans:
                for gen in gen_plans:
                    if not isinstance(gen, dict):
                        continue
                    p = doc.add_paragraph()
                    run = p.add_run(f"▎{safe_get(gen, 'generation')}")
                    run.font.bold = True
                    run.font.color.rgb = COLOR_SECONDARY

                    objectives = safe_get(gen, "objectives", default=[])
                    if isinstance(objectives, list) and objectives:
                        p = doc.add_paragraph()
                        p.add_run("核心目标：").bold = True
                        for obj in objectives:
                            doc.add_paragraph(str(obj), style="List Bullet")

                    strategies = safe_get(gen, "strategies", default=[])
                    if isinstance(strategies, list) and strategies:
                        p = doc.add_paragraph()
                        p.add_run("策略：").bold = True
                        for s in strategies:
                            doc.add_paragraph(str(s), style="List Bullet")

                    tools = safe_get(gen, "tools", default=[])
                    if isinstance(tools, list) and tools:
                        p = doc.add_paragraph()
                        p.add_run("使用工具：").bold = True
                        p.add_run("、".join(str(t) for t in tools))

            # 传承时间线可视化
            try:
                timeline_data = self._prepare_succession_timeline_data(inheritance, stage1)
                if timeline_data:
                    timeline_img = self.viz_engine.generate_succession_timeline(timeline_data)
                    self._add_image(doc, timeline_img, width_inches=5.5)
            except Exception:
                pass

            # 婚姻财产风险防护
            marriage = safe_get(inheritance, "marriage_risk_mitigation", default={})
            if isinstance(marriage, dict) and marriage.get("applicable") is True:
                p = doc.add_paragraph()
                run = p.add_run("▎婚姻财产风险防护")
                run.font.bold = True
                run.font.color.rgb = COLOR_SECONDARY

                risk_desc = safe_get(marriage, "risk_description")
                if risk_desc and risk_desc != "—":
                    p = doc.add_paragraph()
                    p.add_run("风险说明：").bold = True
                    p.add_run(str(risk_desc))

                mitigation = safe_get(marriage, "mitigation_strategies", default=[])
                if isinstance(mitigation, list) and mitigation:
                    for m in mitigation:
                        if isinstance(m, dict):
                            p = doc.add_paragraph()
                            p.add_run(f"• {safe_get(m, 'strategy')}：").bold = True
                            p.add_run(safe_get(m, "mechanism"))
                            legal = safe_get(m, "legal_basis")
                            if legal and legal != "—":
                                run = p.add_run(f"（{legal}）")
                                run.font.size = Pt(9)
                                run.font.color.rgb = RGBColor(102, 102, 102)

            # 家族治理
            governance = safe_get(inheritance, "family_governance", default={})
            if isinstance(governance, dict) and governance.get("applicable") is True:
                p = doc.add_paragraph()
                run = p.add_run("▎家族治理建议")
                run.font.bold = True
                run.font.color.rgb = COLOR_SECONDARY

                suggestions = safe_get(governance, "suggestions", default=[])
                if isinstance(suggestions, list) and suggestions:
                    for s in suggestions:
                        doc.add_paragraph(str(s), style="List Bullet")

    def _prepare_trust_architecture_data(self, trust: dict) -> list:
        """准备信托架构可视化数据"""
        components = []
        
        ins_trust = safe_get(trust, "insurance_trust_plan", default={})
        if isinstance(ins_trust, dict) and ins_trust.get("applicable") is True:
            components.append({
                'name': '保险金信托',
                'type': 'insurance_trust',
                'purpose': safe_get(ins_trust, "purpose", default=""),
                'cost': safe_get(ins_trust, "estimated_annual_cost", default="—"),
            })

        fam_trust = safe_get(trust, "family_trust_plan", default={})
        if isinstance(fam_trust, dict) and fam_trust.get("applicable") is True:
            components.append({
                'name': '家族信托',
                'type': 'family_trust',
                'purpose': safe_get(fam_trust, "purpose", default=""),
                'scale': safe_get(fam_trust, "recommended_scale", default="—"),
            })

        svc_trust = safe_get(trust, "family_service_trust_plan", default={})
        if isinstance(svc_trust, dict) and svc_trust.get("applicable") is True:
            components.append({
                'name': '家庭服务信托',
                'type': 'service_trust',
                'purpose': safe_get(svc_trust, "purpose", default=""),
                'cost': safe_get(svc_trust, "estimated_annual_cost", default="—"),
            })

        return components if components else None

    def _prepare_succession_timeline_data(self, inheritance: dict, stage1: dict) -> list:
        """准备传承时间线可视化数据"""
        events = []
        
        gen_plans = safe_get(inheritance, "generation_plans", default=[])
        if not isinstance(gen_plans, list):
            return None

        profile = safe_get(stage1, "client_profile", default={})
        client_age = safe_float(safe_get(profile, "age", default=45))
        
        family = safe_get(stage1, "family_structure", default={})
        children = safe_get(family, "children", default=[])

        # 当前阶段
        events.append({
            'year_offset': 0,
            'label': '当前',
            'description': '启动传承规划',
            'category': 'milestone',
        })

        # 基于子女年龄的关键事件
        if isinstance(children, list):
            for i, child in enumerate(children):
                if isinstance(child, dict):
                    child_age = safe_float(safe_get(child, "age", default=10))
                    name = f"子女{i+1}"
                    
                    years_to_18 = max(0, 18 - child_age)
                    if years_to_18 > 0:
                        events.append({
                            'year_offset': years_to_18,
                            'label': f'{name}成年',
                            'description': f'{name}年满18岁',
                            'category': 'children',
                        })
                    
                    years_to_marriage = max(0, 28 - child_age)
                    events.append({
                        'year_offset': years_to_marriage,
                        'label': f'{name}婚姻期',
                        'description': '婚姻财产风险防护启动',
                        'category': 'risk',
                    })

        # 退休阶段
        years_to_retire = max(0, 60 - client_age)
        if years_to_retire > 0:
            events.append({
                'year_offset': years_to_retire,
                'label': '退休',
                'description': '养老金信托分配启动',
                'category': 'milestone',
            })

        return events if len(events) > 1 else None

    # ========== 第五部分：改善建议与行动方案 ==========
    def _add_section_recommendations(self, doc: Document, stage3: dict, stage1: dict, stage2: dict):
        """第五部分：改善建议与行动方案"""
        self._add_heading(doc, "第五部分  改善建议与行动方案", level=1)

        # 5.1 保障规划建议
        self._add_heading(doc, "5.1 保障规划建议", level=2)
        plan = safe_get(stage3, "protection_plan", default={})
        priority_seq = safe_get(plan, "priority_sequence", default=[])
        
        if isinstance(priority_seq, list) and priority_seq:
            headers = ["优先级", "险种类型", "建议保额", "保障期限", "年保费估算", "保障对象"]
            rows = []
            premium_data = {}
            
            for item in priority_seq:
                if isinstance(item, dict):
                    insurance_type = safe_get(item, "insurance_type")
                    premium = safe_get(item, "annual_premium_estimate")
                    
                    rows.append([
                        safe_get(item, "priority"),
                        insurance_type,
                        format_val(safe_get(item, "recommended_coverage"), "万"),
                        safe_get(item, "coverage_period"),
                        format_val(premium, "万"),
                        safe_get(item, "for_whom"),
                    ])
                    
                    if premium and premium != "—":
                        premium_data[insurance_type[:6]] = safe_float(premium)
            
            self._add_styled_table(doc, headers, rows, col_widths=[1.5, 3, 2.5, 2.5, 2.5, 2])

            # 各险种理由
            p = doc.add_paragraph()
            p.add_run("配置理由说明：").bold = True
            
            for item in priority_seq[:5]:
                if isinstance(item, dict):
                    reason = safe_get(item, "reason")
                    if reason and reason != "—":
                        p = doc.add_paragraph(style="List Bullet")
                        run = p.add_run(f"{safe_get(item, 'insurance_type')}：")
                        run.font.bold = True
                        p.add_run(str(reason))

            # 保费预算饼图
            if premium_data and len(premium_data) > 1:
                try:
                    premium_img = self.viz_engine.generate_premium_allocation(premium_data)
                    self._add_image(doc, premium_img, width_inches=4)
                except Exception:
                    pass

            # 总保费
            total_prem = safe_get(plan, "total_annual_premium")
            ratio = safe_get(plan, "budget_ratio")
            if total_prem:
                p = doc.add_paragraph()
                p.add_run("方案总年保费：").bold = True
                run = p.add_run(f"{total_prem}万元")
                run.font.bold = True
                run.font.color.rgb = COLOR_ACCENT
                if ratio and ratio != "—":
                    p.add_run(f"，占家庭年收入 {ratio}")

        # 5.2 资产配置建议
        self._add_heading(doc, "5.2 资产配置优化建议", level=2)
        alloc = safe_get(stage3, "asset_allocation_advice", default={})
        assessment = safe_get(alloc, "current_assessment")
        if assessment and assessment != "—":
            doc.add_paragraph(str(assessment))

        suggested = safe_get(alloc, "suggested_allocation", default={})
        if isinstance(suggested, dict) and suggested:
            headers = ["保障类", "储蓄类", "投资类", "流动性"]
            rows = [[
                safe_get(suggested, "protection"),
                safe_get(suggested, "savings"),
                safe_get(suggested, "investment"),
                safe_get(suggested, "liquidity"),
            ]]
            self._add_styled_table(doc, headers, rows)

            # 配置对比图
            current_alloc = self._extract_current_allocation(stage1)
            target_alloc = {
                '保障类': self._parse_percentage(safe_get(suggested, "protection")),
                '储蓄类': self._parse_percentage(safe_get(suggested, "savings")),
                '投资类': self._parse_percentage(safe_get(suggested, "investment")),
                '流动性': self._parse_percentage(safe_get(suggested, "liquidity")),
            }
            
            if any(v > 0 for v in target_alloc.values()):
                try:
                    alloc_img = self.viz_engine.generate_allocation_comparison(current_alloc, target_alloc)
                    self._add_image(doc, alloc_img, width_inches=5)
                except Exception:
                    pass

        key_advice = safe_get(alloc, "key_advice")
        if key_advice and key_advice != "—":
            p = doc.add_paragraph()
            p.add_run("核心建议：").bold = True
            p.add_run(str(key_advice))

        # 5.3 企业主专属建议（条件展示）
        biz = safe_get(stage3, "business_owner_advice", default={})
        if isinstance(biz, dict) and safe_get(biz, "applicable") is True:
            self._add_heading(doc, "5.3 企业主专属建议", level=2)
            
            risks = safe_get(biz, "risk_points", default=[])
            if isinstance(risks, list) and risks:
                for r in risks:
                    doc.add_paragraph(str(r), style="List Bullet")
            
            suggestions = safe_get(biz, "suggestions", default=[])
            if isinstance(suggestions, list) and suggestions:
                p = doc.add_paragraph()
                p.add_run("建议措施：").bold = True
                for s in suggestions:
                    if isinstance(s, dict):
                        p = doc.add_paragraph()
                        p.add_run(f"• {safe_get(s, 'strategy')}：").bold = True
                        p.add_run(safe_get(s, "description"))
                        tool = safe_get(s, "tool")
                        if tool and tool != "—":
                            run = p.add_run(f"（工具：{tool}）")
                            run.font.size = Pt(9)
                            run.font.color.rgb = RGBColor(102, 102, 102)

            # 关键人保障
            key_person = safe_get(biz, "key_person_protection", default={})
            if isinstance(key_person, dict) and key_person.get("applicable") is True:
                strategy = safe_get(key_person, "strategy")
                if strategy and strategy != "—":
                    p = doc.add_paragraph()
                    p.add_run("关键人保障策略：").bold = True
                    p.add_run(str(strategy))

        # 5.4 行动路径
        self._add_heading(doc, "5.4 行动计划与时间表", level=2)
        action = safe_get(stage3, "action_plan", default={})
        
        action_list = []
        for phase_key, phase_name in [
            ("immediate", "近期"),
            ("short_term", "中期"),
            ("long_term", "长期"),
        ]:
            items = safe_get(action, phase_key, default=[])
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict):
                        action_list.append({
                            'phase': phase_name,
                            'action': safe_get(item, "action"),
                            'timeframe': safe_get(item, "timeframe"),
                            'reason': safe_get(item, "reason"),
                        })

        if action_list:
            headers = ["阶段", "行动事项", "时间框架", "原因"]
            rows = [[a['phase'], a['action'], a['timeframe'], a['reason']] for a in action_list]
            self._add_styled_table(doc, headers, rows, col_widths=[2, 5, 2.5, 4.5])

            # 行动甘特图
            try:
                gantt_img = self.viz_engine.generate_action_gantt(action_list)
                self._add_image(doc, gantt_img, width_inches=6)
            except Exception:
                pass

        # 结束语
        closing = safe_get(stage3, "closing_message")
        if closing and closing != "—":
            doc.add_paragraph()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(closing))
            run.font.italic = True
            run.font.color.rgb = COLOR_SECONDARY

    def _extract_current_allocation(self, stage1: dict) -> dict:
        """从stage1提取当前资产配置比例"""
        assets = safe_get(stage1, "assets_liabilities", default={})
        
        # 简化估算
        real_estate = safe_get(assets, "real_estate", default=[])
        financial = safe_get(assets, "financial_assets", default={})
        existing_insurance = safe_get(financial, "existing_insurance")
        
        # 默认估算
        return {
            '保障类': 5 if existing_insurance else 0,
            '储蓄类': 20,
            '投资类': 25,
            '流动性': 10,
        }

    def _parse_percentage(self, text) -> float:
        """从文本中解析百分比"""
        if not text or text == "—":
            return 0
        import re
        match = re.search(r'(\d+)', str(text))
        if match:
            return float(match.group(1))
        return 0

    # ========== 第六部分：附录 ==========
    def _add_appendix(self, doc: Document, stage3: dict = None, agent_info: dict = None):
        """附录（增强版：含信托产品参考与数据来源）"""
        self._add_heading(doc, "第六部分  附录", level=1)

        self._add_heading(doc, "分析依据说明", level=2)
        doc.add_paragraph("本报告基于客户访谈记录，通过专业分析模型生成。分析中使用的行业标准参数包括：")
        standards = [
            "寿险保额建议：家庭年收入的10-20倍，或覆盖全部负债+子女教育至成年+5年家庭支出",
            "重疾保额建议：年收入的3-5倍，最低50万元",
            "教育金估算：国内本科约40-60万元，国际教育约150-300万元（含生活费）",
            "养老金估算：退休后月支出按当前70-80%，预期寿命按85岁计算",
            "年度保费预算：家庭年收入的10-15%",
            "重疾治疗费用估算：50-100万元（含后续康复费用）",
        ]
        for s in standards:
            doc.add_paragraph(s, style="List Bullet")

        # 信托产品参考信息（条件展示）
        trust_planning = safe_get(stage3, "trust_planning", default={}) if stage3 else {}
        if isinstance(trust_planning, dict) and trust_planning.get("applicable") is True:
            self._add_heading(doc, "信托产品参考信息", level=2)
            doc.add_paragraph("以下为当前市场上主流信托产品的参考信息，仅供规划参考：")

            headers = ["产品类型", "设立门槛", "年管理费率", "备注"]
            rows = [
                ["保险金信托", "100-300万元", "0.1%-0.3%", "对接人寿保单，实现保险金的定向分配与长期管理"],
                ["家族信托", "1000万元起", "0.3%-0.8%", "实现家族资产整体隔离与代际传承，可装入多类资产"],
                ["家庭服务信托", "500万元起（部分100万起）", "0.2%-0.5%", "侧重家庭日常财务管理，如养老金、教育金的定期发放"],
            ]
            self._add_styled_table(doc, headers, rows, col_widths=[3, 3, 3, 5])

            # 关键法律条款引用
            self._add_heading(doc, "关键法律条款参考", level=2)
            legal_items = [
                LEGAL_REFERENCES['trust_law_15'],
                LEGAL_REFERENCES['trust_law_16'],
                LEGAL_REFERENCES['insurance_law_42'],
                LEGAL_REFERENCES['civil_code_1062'],
            ]
            for ref in legal_items:
                p = doc.add_paragraph()
                run = p.add_run(f"{ref['title']}：")
                run.font.bold = True
                run.font.size = Pt(10)
                run = p.add_run(str(ref['content']))
                run.font.size = Pt(9)
                run.font.color.rgb = RGBColor(80, 80, 80)

        # 数据来源说明（增强版）
        self._add_heading(doc, "数据来源说明", level=2)
        
        if DATA_SOURCES_SUMMARY:
            headers = ["数据来源", "发布机构", "发布时间", "引用内容"]
            rows = []
            for src in DATA_SOURCES_SUMMARY:
                rows.append([
                    src.get("name", "—"),
                    src.get("publisher", "—"),
                    src.get("date", "—"),
                    src.get("usage", "—"),
                ])
            self._add_styled_table(doc, headers, rows, col_widths=[4, 3, 2.5, 4.5])
        
        additional_sources = [
            "客户个人数据均基于客户提供的信息，实际情况可能有所差异",
            "风险情景分析基于行业通用假设模型，仅供参考",
        ]
        for s in additional_sources:
            doc.add_paragraph(s, style="List Bullet")

        self._add_heading(doc, "免责声明", level=2)
        disclaimers = [
            "本报告仅供参考，不构成任何投资建议或保险产品购买建议。",
            "报告中的数据基于客户口述信息和行业通用假设，可能与实际情况存在偏差。",
            "具体保险产品的选择需结合客户实际情况，由持证保险顾问提供专业指导。",
            "信托产品的选择需结合客户实际资产状况和法律环境，建议咨询专业信托顾问。",
            "本报告中涉及的金额均为估算值，实际保费和保额以保险公司核保结果为准。",
            "风险情景分析旨在帮助理解潜在风险，并非预测未来一定会发生的情况。",
            "报告中引用的法律条款仅供参考，具体法律适用以最新法律法规为准。",
        ]
        for d in disclaimers:
            doc.add_paragraph(d, style="List Bullet")

        doc.add_paragraph()
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.add_run(f"分析师：{self.analyst_name}")
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.add_run(f"报告日期：{datetime.now().strftime('%Y年%m月%d日')}")

        # 页脚说明
        doc.add_paragraph()
        footer = doc.add_paragraph()
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = footer.add_run("— 报告结束 —")
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(153, 153, 153)

    # ========== 新增制式章节 ==========

    def _is_business_owner(self, stage1: dict) -> bool:
        """判断客户是否为企业主"""
        profile = safe_get(stage1, "client_profile", default={})
        return safe_get(profile, "is_business_owner") is True

    def _add_section_methodology(self, doc: Document):
        """【新增制式章节】服务理念与分析方法论"""
        self._add_heading(doc, "服务理念与分析方法论", level=1)
        
        # 引言
        p = doc.add_paragraph()
        p.add_run("本报告采用专业的家庭财富健康诊断方法论，通过系统化的分析框架，"
                  "全面评估您的财务状况并提供针对性建议。")
        p.paragraph_format.space_after = Pt(12)
        
        # 六维健康度体系图
        self._add_heading(doc, "六维健康度评估体系", level=2)
        p = doc.add_paragraph()
        p.add_run("我们从六个维度全面评估您的家庭财富健康状况：")
        
        try:
            health_dim_img = self.viz_engine.generate_health_dimension_framework()
            self._add_image(doc, health_dim_img, width_inches=5.5)
        except Exception:
            pass
        
        # 六维说明表格
        headers = ["维度", "评估内容"]
        rows = [[dim["name"], dim["desc"]] for dim in HEALTH_DIMENSIONS]
        self._add_styled_table(doc, headers, rows, col_widths=[3, 9])
        
        # KYC三阶段流程
        self._add_heading(doc, "三阶段深度诊断流程", level=2)
        p = doc.add_paragraph()
        p.add_run(KYC_METHODOLOGY_TEXT.strip())
        
        try:
            pipeline_img = self.viz_engine.generate_kyc_pipeline_diagram()
            self._add_image(doc, pipeline_img, width_inches=5.5)
        except Exception:
            pass
        
        # 三阶段说明表格
        headers = ["阶段", "名称", "说明"]
        rows = [[s["stage"], s["name"], s["desc"]] for s in KYC_THREE_STAGES]
        self._add_styled_table(doc, headers, rows, col_widths=[2, 3, 7])

    def _add_section_rjqs_overview(self, doc: Document, stage1: dict, stage2: dict):
        """【新增条件章节】人-家-企-社四维总览（仅企业主）"""
        self._add_heading(doc, "人-家-企-社四维分析", level=1)
        
        p = doc.add_paragraph()
        p.add_run(RJQS_INTRO_TEXT.strip())
        p.paragraph_format.space_after = Pt(12)
        
        # 四维关系图
        try:
            rjqs_img = self.viz_engine.generate_rjqs_framework()
            self._add_image(doc, rjqs_img, width_inches=5)
        except Exception:
            pass
        
        # 四维概要表格
        headers = ["维度", "关注焦点", "核心关切"]
        rows = []
        for key in ["人", "家", "企", "社"]:
            dim = RJQS_DIMENSIONS[key]
            concerns = dim.get("key_concerns", [])
            rows.append([
                f"{key}（{dim['name']}）",
                dim["focus"],
                "、".join(concerns[:3]) if concerns else "—"
            ])
        self._add_styled_table(doc, headers, rows, col_widths=[3, 5, 5])
        
        # 企业风险传导路径
        self._add_heading(doc, "企业风险传导路径", level=2)
        p = doc.add_paragraph()
        p.add_run(ENTERPRISE_RISK_INTRO.strip())
        
        try:
            risk_path_img = self.viz_engine.generate_enterprise_risk_path()
            self._add_image(doc, risk_path_img, width_inches=5.5)
        except Exception:
            pass
        
        # 风险路径表格
        headers = ["传导路径", "风险描述", "严重程度"]
        rows = [[r["path"], r["desc"], r["severity"]] for r in ENTERPRISE_RISK_PATHS]
        self._add_styled_table(doc, headers, rows, col_widths=[5, 6, 2])

    def _add_section_industry_benchmark(self, doc: Document, stage1: dict):
        """【新增制式章节】行业参考与对标分析"""
        self._add_heading(doc, "行业参考与对标分析", level=1)
        
        p = doc.add_paragraph()
        p.add_run(INDUSTRY_BENCHMARK_INTRO.strip())
        p.paragraph_format.space_after = Pt(12)
        
        # 行业基准图
        self._add_heading(doc, "高净值人群资产配置基准", level=2)
        try:
            benchmark_img = self.viz_engine.generate_industry_benchmark()
            self._add_image(doc, benchmark_img, width_inches=5.5)
        except Exception:
            pass
        
        # 关键行业数据表格
        self._add_heading(doc, "关键行业数据", level=2)
        from .data_references import HNW_STATS, HNW_BEHAVIOR
        
        headers = ["指标", "数据", "来源"]
        rows = [
            ["高净值家庭数量（千万资产）", HNW_STATS.get("hnw_households_1000w", "—"), "胡润财富报告"],
            ["企业主占比", HNW_STATS.get("enterprise_owner_pct", "—"), "胡润财富报告"],
            ["保险作为传承工具比例", HNW_BEHAVIOR.get("insurance_as_tool_pct", "—"), "行业白皮书"],
            ["年均保费支出", HNW_BEHAVIOR.get("insurance_annual_premium_avg", "—"), "行业白皮书"],
            ["考虑信托比例", HNW_BEHAVIOR.get("trust_consideration_pct", "—"), "行业白皮书"],
        ]
        self._add_styled_table(doc, headers, rows, col_widths=[5, 4, 4])
        
        # 对标说明
        p = doc.add_paragraph()
        p.add_run(BENCHMARK_COMPARISON_NOTE)
        p.paragraph_format.space_before = Pt(12)
        for run in p.runs:
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(128, 128, 128)
            run.font.italic = True

    def _add_section_tool_knowledge(self, doc: Document, stage2: dict, stage3: dict):
        """【新增制式章节】保障工具知识库"""
        self._add_heading(doc, "保障工具知识库", level=1)
        
        p = doc.add_paragraph()
        p.add_run("以下是财富规划中常用的保障工具介绍，帮助您理解各类工具的功能和适用场景。")
        p.paragraph_format.space_after = Pt(12)
        
        # 五大险种对比表
        self._add_heading(doc, "保险产品功能对比", level=2)
        headers = ["险种类型", "核心功能", "适用场景", "特点"]
        rows = [[
            tool["type"],
            tool["function"],
            tool["适用场景"],
            tool["特点"]
        ] for tool in INSURANCE_TOOL_COMPARISON]
        self._add_styled_table(doc, headers, rows, col_widths=[2.5, 3.5, 3.5, 3.5])
        
        # 判断是否展示信托内容
        trust_planning = safe_get(stage3, "trust_planning", default={})
        hnw_assessment = safe_get(stage2, "hnw_risk_assessment", default={})
        show_trust = (
            (isinstance(trust_planning, dict) and trust_planning.get("applicable") is True) or
            (isinstance(hnw_assessment, dict) and hnw_assessment)
        )
        
        if show_trust:
            # 保险金信托流程图
            self._add_heading(doc, "保险金信托运作机制", level=2)
            p = doc.add_paragraph()
            p.add_run(TRUST_INTRO_TEXT.strip())
            
            try:
                trust_flow_img = self.viz_engine.generate_insurance_trust_flowchart()
                self._add_image(doc, trust_flow_img, width_inches=5.5)
            except Exception:
                pass
            
            # 三类信托对比表
            self._add_heading(doc, "信托工具对比", level=2)
            headers = ["类型", "设立门槛", "年管理费", "核心功能", "适用人群"]
            rows = [[
                t["type"], t["门槛"], t["年费"], t["核心功能"], t["适用人群"]
            ] for t in TRUST_TOOL_COMPARISON]
            self._add_styled_table(doc, headers, rows, col_widths=[2.5, 2.5, 2, 3, 3])
            
            # 典型案例（选取与客户相关的）
            from .data_references import CITIC_TRUST_CASES
            
            relevant_cases = []
            profile = safe_get(stage1 if 'stage1' in dir() else {}, "client_profile", default={})
            is_biz_owner = safe_get(profile, "is_business_owner") is True
            
            # 选择相关案例
            if is_biz_owner and "case_3_enterprise_isolation" in CITIC_TRUST_CASES:
                relevant_cases.append(CITIC_TRUST_CASES["case_3_enterprise_isolation"])
            if "case_2_marriage_protection" in CITIC_TRUST_CASES:
                relevant_cases.append(CITIC_TRUST_CASES["case_2_marriage_protection"])
            if "case_1_asset_frozen" in CITIC_TRUST_CASES:
                relevant_cases.append(CITIC_TRUST_CASES["case_1_asset_frozen"])
            
            if relevant_cases:
                self._add_heading(doc, "典型案例参考", level=2)
                for case in relevant_cases[:2]:  # 最多展示2个
                    p = doc.add_paragraph()
                    run = p.add_run(f"▎{case.get('title', '')}")
                    run.font.bold = True
                    run.font.color.rgb = COLOR_SECONDARY
                    
                    p = doc.add_paragraph()
                    p.add_run("核心启示：").bold = True
                    p.add_run(case.get("key_lesson", ""))
                    p.paragraph_format.left_indent = Cm(0.5)
                    
                    doc.add_paragraph()

    def _add_section_risk_methodology(self, doc: Document):
        """【新增制式章节】风险情景分析方法论说明"""
        self._add_heading(doc, "风险情景分析方法论", level=1)
        
        p = doc.add_paragraph()
        p.add_run(RISK_METHODOLOGY["intro"].strip())
        p.paragraph_format.space_after = Pt(12)
        
        # 五类风险情景评估表
        self._add_heading(doc, "五类风险情景评估维度", level=2)
        headers = ["风险情景", "评估维度", "说明"]
        rows = [[
            s["name"],
            s["评估维度"],
            s["desc"]
        ] for s in RISK_METHODOLOGY["scenarios"]]
        self._add_styled_table(doc, headers, rows, col_widths=[2.5, 4.5, 6])
        
        # 压力测试方法说明
        self._add_heading(doc, "压力测试方法", level=2)
        p = doc.add_paragraph()
        p.add_run(RISK_METHODOLOGY["stress_test_desc"].strip())
        
        # 服务承诺与隐私保护
        self._add_heading(doc, "服务承诺", level=2)
        for line in SERVICE_COMMITMENT.strip().split("\n"):
            line = line.strip()
            if line:
                doc.add_paragraph(line)
        
        self._add_heading(doc, "隐私保护声明", level=2)
        for line in PRIVACY_STATEMENT.strip().split("\n"):
            line = line.strip()
            if line:
                doc.add_paragraph(line)
        
        # 报告有效期
        p = doc.add_paragraph()
        p.add_run(REPORT_VALIDITY)
        p.paragraph_format.space_before = Pt(12)
        for run in p.runs:
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor(128, 128, 128)
            run.font.italic = True
