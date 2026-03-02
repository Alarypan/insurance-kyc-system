"""
可视化图表生成引擎
生成家庭财富诊断报告所需的各类专业图表
"""

import io
import os
from typing import Dict, List, Optional, Any
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch
import numpy as np
import platform
import matplotlib.font_manager as fm

# ========== 中文字体配置（兼容多平台） ==========
def setup_chinese_font():
    """设置中文字体，优先使用系统可用字体"""
    system = platform.system()
    
    # 候选字体列表（按优先级排序）
    if system == 'Darwin':  # macOS
        font_candidates = [
            'Heiti SC',      # 黑体-简
            'STHeiti',       # 华文黑体
            'PingFang SC',   # 苹方
            'Kaiti SC',      # 楷体-简
            'Songti SC',     # 宋体-简
            'Arial Unicode MS'
        ]
    elif system == 'Windows':
        font_candidates = [
            'Microsoft YaHei',  # 微软雅黑
            'SimHei',           # 黑体
            'SimSun',           # 宋体
            'KaiTi',            # 楷体
        ]
    else:  # Linux (Streamlit Cloud)
        font_candidates = [
            'Noto Sans CJK SC',      # Google Noto字体
            'Noto Sans CJK',
            'WenQuanYi Micro Hei',   # 文泉驿微米黑
            'WenQuanYi Zen Hei',     # 文泉驿正黑
            'Droid Sans Fallback',   # Android字体
            'DejaVu Sans',           # 通用回退字体
        ]
    
    # 获取系统可用字体
    available_fonts = set([f.name for f in fm.fontManager.ttflist])
    
    # 查找第一个可用的字体
    selected_font = None
    for font in font_candidates:
        if font in available_fonts:
            selected_font = font
            break
    
    if selected_font:
        plt.rcParams['font.sans-serif'] = [selected_font] + font_candidates
    else:
        # 如果没有找到中文字体，使用回退方案
        plt.rcParams['font.sans-serif'] = font_candidates + ['DejaVu Sans', 'sans-serif']
    
    plt.rcParams['axes.unicode_minus'] = False
    plt.rcParams['font.size'] = 12
    
    return selected_font

# 执行字体设置
SELECTED_FONT = setup_chinese_font()

# 配色方案
COLORS = {
    'primary': '#003366',       # 深蓝
    'secondary': '#336699',     # 中蓝
    'accent': '#0066CC',        # 强调蓝
    'warning': '#E74C3C',       # 警告红
    'success': '#27AE60',       # 成功绿
    'light_bg': '#E8F4F8',      # 浅蓝背景
    'text': '#333333',          # 正文灰
    'muted': '#95A5A6',         # 淡灰
    'gold': '#F39C12',          # 金色
    'purple': '#9B59B6',        # 紫色
}

# 六维评估颜色
DIMENSION_COLORS = ['#003366', '#336699', '#0066CC', '#27AE60', '#F39C12', '#9B59B6']

# 统一图表宽度（英寸）
CHART_WIDTH = 6.5
CHART_HEIGHT_STANDARD = 5
CHART_HEIGHT_WIDE = 4


class VisualizationEngine:
    """可视化图表生成引擎"""

    def __init__(self):
        self.dpi = 150  # 降低dpi使文字更清晰
        self.fig_width = CHART_WIDTH
        self.fig_height = CHART_HEIGHT_STANDARD

    def _save_to_buffer(self, fig) -> io.BytesIO:
        """将图表保存到BytesIO缓冲区"""
        buffer = io.BytesIO()
        fig.savefig(buffer, format='png', dpi=self.dpi, bbox_inches='tight',
                    facecolor='white', edgecolor='none')
        buffer.seek(0)
        plt.close(fig)
        return buffer

    # ========== 图表1: 家族财富健康度雷达图 ==========
    def generate_health_radar(self, scores: Dict[str, float]) -> io.BytesIO:
        """
        生成六维健康度雷达图（含数据解读）
        
        Args:
            scores: 六维评分字典，如 {"资产配置": 3.5, "法律架构": 2.0, ...}
        """
        categories = list(scores.keys())
        values = list(scores.values())
        
        # 闭合雷达图
        values += values[:1]
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        angles += angles[:1]
        
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, CHART_WIDTH), subplot_kw=dict(projection='polar'))
        
        # 绘制雷达图
        ax.plot(angles, values, 'o-', linewidth=2.5, color=COLORS['primary'], markersize=10)
        ax.fill(angles, values, alpha=0.25, color=COLORS['secondary'])
        
        # 设置刻度
        ax.set_ylim(0, 5)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, size=13, fontweight='bold')
        ax.set_yticks([1, 2, 3, 4, 5])
        ax.set_yticklabels(['1', '2', '3', '4', '5'], size=10, color=COLORS['muted'])
        ax.grid(True, linestyle='--', alpha=0.5)
        
        # 计算总分
        total_score = sum(scores.values())
        max_score = len(scores) * 5
        pct = total_score / max_score * 100
        
        # 评估等级
        if pct >= 70:
            level = "良好"
            level_color = COLORS['success']
        elif pct >= 50:
            level = "需改善"
            level_color = COLORS['gold']
        else:
            level = "需关注"
            level_color = COLORS['warning']
        
        # 标题
        plt.title('家族财富健康度评估', size=16, pad=25, fontweight='bold', color=COLORS['primary'])
        
        # 总分和等级标注
        fig.text(0.5, 0.02, f'综合评分: {total_score:.1f}/{max_score}分  |  健康度: {pct:.0f}%  |  评级: {level}', 
                ha='center', fontsize=13, fontweight='bold', color=level_color)
        
        return self._save_to_buffer(fig)

    # ========== 图表2: 家庭成员关系图 ==========
    def generate_family_structure(self, family_data: Dict) -> io.BytesIO:
        """
        生成家庭成员关系图（文字规整版）
        
        Args:
            family_data: 家庭结构数据
        """
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, 5))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 8)
        ax.axis('off')
        
        # 绘制标题
        ax.text(5, 7.5, '家庭成员结构图', ha='center', fontsize=15, 
                fontweight='bold', color=COLORS['primary'])
        
        # 主要成员（客户本人）
        client_name = family_data.get('client_name', '客户')
        client_age = family_data.get('client_age', '')
        client_occupation = family_data.get('client_occupation', '')
        
        # 截短职业名称
        if client_occupation and len(str(client_occupation)) > 6:
            client_occupation = str(client_occupation)[:6] + '..'
        
        # 绘制客户本人
        self._draw_member_box(ax, 5, 5.5, client_name[:4], 
                             f"{client_age}岁" if client_age else "",
                             str(client_occupation)[:8] if client_occupation else "", COLORS['primary'])
        
        # 配偶
        spouse = family_data.get('spouse', {})
        if spouse:
            spouse_name = spouse.get('name', '配偶')
            if spouse_name and len(str(spouse_name)) > 4:
                spouse_name = str(spouse_name)[:4]
            spouse_age = spouse.get('age', '')
            spouse_occupation = spouse.get('occupation', '')
            if spouse_occupation and len(str(spouse_occupation)) > 6:
                spouse_occupation = str(spouse_occupation)[:6] + '..'
            self._draw_member_box(ax, 8, 5.5, spouse_name,
                                 f"{spouse_age}岁" if spouse_age else "",
                                 str(spouse_occupation)[:8] if spouse_occupation else "", COLORS['secondary'])
            # 连接线
            ax.annotate('', xy=(6.3, 5.5), xytext=(6.7, 5.5),
                       arrowprops=dict(arrowstyle='-', color=COLORS['gold'], lw=2))
            ax.text(6.5, 5.9, '配偶', ha='center', fontsize=10, color=COLORS['gold'])
        
        # 子女
        children = family_data.get('children', [])
        if children:
            child_positions = self._calculate_positions(len(children), 5, 3)
            for i, (child, pos) in enumerate(zip(children, child_positions)):
                child_age = child.get('age', '')
                education = child.get('education_stage', '')
                if education and len(str(education)) > 6:
                    education = str(education)[:6] + '..'
                self._draw_member_box(ax, pos, 3, f"子女{i+1}",
                                     f"{child_age}岁" if child_age else "",
                                     str(education)[:8] if education else "", COLORS['accent'])
                # 连接线
                ax.plot([5, pos], [4.8, 3.8], color=COLORS['muted'], linestyle='--', lw=1.5)
        
        # 父母
        parents = family_data.get('parents', {})
        if parents and parents.get('need_support'):
            health = parents.get('health_status', '')
            if health and len(str(health)) > 6:
                health = str(health)[:6] + '..'
            self._draw_member_box(ax, 2, 5.5, '父母',
                                 str(health)[:8] if health else '',
                                 '需赡养', COLORS['purple'])
            ax.plot([3.3, 3.7], [5.5, 5.5], color=COLORS['muted'], linestyle='--', lw=1.5)
        
        return self._save_to_buffer(fig)

    def _draw_member_box(self, ax, x, y, name, age, desc, color):
        """绘制成员框（加大尺寸，文字居中）"""
        box_width = 2.2
        box_height = 1.4
        box = FancyBboxPatch((x - box_width/2, y - box_height/2), box_width, box_height,
                            boxstyle="round,pad=0.05,rounding_size=0.15",
                            facecolor='white', edgecolor=color, linewidth=2.5)
        ax.add_patch(box)
        # 名称（加大字体）
        ax.text(x, y + 0.35, str(name)[:6], ha='center', va='center', fontsize=12, 
                fontweight='bold', color=color)
        if age:
            ax.text(x, y, str(age)[:8], ha='center', va='center', fontsize=10, color=COLORS['text'])
        if desc:
            ax.text(x, y - 0.35, str(desc)[:8], ha='center', va='center', fontsize=9, color=COLORS['muted'])

    def _calculate_positions(self, count, center, y):
        """计算子元素位置"""
        if count == 1:
            return [center]
        spacing = min(2.5, 8 / count)
        start = center - (count - 1) * spacing / 2
        return [start + i * spacing for i in range(count)]

    # ========== 图表3: 生命周期时间轴 ==========
    def generate_lifecycle_timeline(self, events: List[Dict]) -> io.BytesIO:
        """
        生成生命周期关键节点时间轴
        
        Args:
            events: 事件列表，如 [{"year": 2025, "event": "子女升学", "type": "education"}, ...]
        """
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.set_xlim(-0.5, len(events) + 0.5)
        ax.set_ylim(-1, 2)
        ax.axis('off')
        
        # 标题
        ax.text(len(events)/2, 1.7, '未来关键财务事件时间轴', ha='center', 
                fontsize=14, fontweight='bold', color=COLORS['primary'])
        
        # 绘制时间轴主线
        ax.axhline(y=0.5, color=COLORS['muted'], linewidth=3, alpha=0.5)
        
        # 事件类型颜色
        type_colors = {
            'education': COLORS['accent'],
            'retirement': COLORS['gold'],
            'inheritance': COLORS['purple'],
            'insurance': COLORS['success'],
            'other': COLORS['secondary']
        }
        
        for i, event in enumerate(events):
            color = type_colors.get(event.get('type', 'other'), COLORS['secondary'])
            
            # 节点圆点
            circle = Circle((i, 0.5), 0.15, facecolor=color, edgecolor='white', linewidth=2)
            ax.add_patch(circle)
            
            # 年份
            ax.text(i, 0.1, str(event.get('year', '')), ha='center', fontsize=10, 
                    fontweight='bold', color=COLORS['text'])
            
            # 事件描述（交替上下显示）
            y_pos = 1.1 if i % 2 == 0 else -0.3
            ax.text(i, y_pos, event.get('event', ''), ha='center', fontsize=9, 
                    color=color, fontweight='bold')
            
            # 连接虚线
            ax.plot([i, i], [0.65 if i % 2 == 0 else 0.35, 0.9 if i % 2 == 0 else -0.1],
                   color=color, linestyle=':', linewidth=1.5)
        
        return self._save_to_buffer(fig)

    # ========== 图表4: 收入结构饼图 ==========
    def generate_income_pie(self, income_data: Dict[str, float]) -> io.BytesIO:
        """
        生成收入结构饼图（含数据解读）
        
        Args:
            income_data: 收入来源字典，如 {"工资收入": 80, "投资收益": 15, "其他": 5}
        """
        labels = list(income_data.keys())
        sizes = list(income_data.values())
        colors = [COLORS['primary'], COLORS['secondary'], COLORS['accent'], 
                  COLORS['gold'], COLORS['purple'], COLORS['success']][:len(labels)]
        
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, CHART_HEIGHT_STANDARD))
        
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                          colors=colors, startangle=90,
                                          wedgeprops=dict(width=0.7, edgecolor='white'),
                                          textprops=dict(fontsize=11))
        
        # 设置百分比文字样式
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(12)
        
        ax.set_title('收入结构分析', fontsize=14, fontweight='bold', 
                    color=COLORS['primary'], pad=20)
        
        # 中心显示总收入
        total = sum(sizes)
        ax.text(0, 0, f'年收入\n{total:.0f}万', ha='center', va='center', 
                fontsize=14, fontweight='bold', color=COLORS['primary'])
        
        # 底部解读
        main_source = max(income_data.items(), key=lambda x: x[1])
        fig.text(0.5, 0.02, f'主要收入来源: {main_source[0]}，占比{main_source[1]/total*100:.1f}%', 
                ha='center', fontsize=10, color=COLORS['text'])
        
        return self._save_to_buffer(fig)

    # ========== 图表5: 资产配置堆叠柱状图 ==========
    def generate_asset_allocation(self, assets: Dict[str, float]) -> io.BytesIO:
        """
        生成资产配置现状堆叠柱状图
        
        Args:
            assets: 资产类别字典，如 {"不动产": 500, "金融资产": 200, "企业资产": 300, "其他": 50}
        """
        categories = list(assets.keys())
        values = list(assets.values())
        total = sum(values)
        percentages = [v/total*100 if total > 0 else 0 for v in values]
        
        colors = [COLORS['primary'], COLORS['secondary'], COLORS['accent'], 
                  COLORS['gold'], COLORS['purple']][:len(categories)]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 堆叠条形图
        left = 0
        bars = []
        for i, (cat, val, pct, color) in enumerate(zip(categories, values, percentages, colors)):
            bar = ax.barh(0, pct, left=left, height=0.5, color=color, label=f'{cat}: {val}万')
            bars.append(bar)
            
            # 在条形内显示百分比
            if pct > 8:
                ax.text(left + pct/2, 0, f'{cat}\n{pct:.1f}%', 
                       ha='center', va='center', fontsize=9, color='white', fontweight='bold')
            left += pct
        
        ax.set_xlim(0, 100)
        ax.set_ylim(-0.8, 0.8)
        ax.set_xlabel('资产占比 (%)', fontsize=11)
        ax.set_yticks([])
        ax.set_title('资产配置结构', fontsize=14, fontweight='bold', 
                    color=COLORS['primary'], pad=15)
        
        # 图例
        ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.1), ncol=len(categories), fontsize=9)
        
        # 总资产标注
        ax.text(50, 0.6, f'总资产: {total}万元', ha='center', fontsize=12, 
                fontweight='bold', color=COLORS['primary'])
        
        return self._save_to_buffer(fig)

    # ========== 图表6: 资产流动性金字塔 ==========
    def generate_liquidity_pyramid(self, liquidity_data: Dict[str, float]) -> io.BytesIO:
        """
        生成资产流动性金字塔图
        
        Args:
            liquidity_data: 流动性分层数据，如 {"高流动性": 100, "中等流动性": 200, "低流动性": 500}
        """
        fig, ax = plt.subplots(figsize=(8, 7))
        ax.set_xlim(-5, 5)
        ax.set_ylim(0, 4)
        ax.axis('off')
        
        # 标题
        ax.text(0, 3.8, '资产流动性分层', ha='center', fontsize=14, 
                fontweight='bold', color=COLORS['primary'])
        
        levels = [
            ('高流动性', liquidity_data.get('高流动性', 0), COLORS['success'], 0.8),
            ('中等流动性', liquidity_data.get('中等流动性', 0), COLORS['gold'], 1.3),
            ('低流动性', liquidity_data.get('低流动性', 0), COLORS['warning'], 2.0),
        ]
        
        total = sum(liquidity_data.values())
        y_positions = [2.8, 1.8, 0.6]
        widths = [1.5, 2.5, 4]
        
        for (label, value, color, _), y, width in zip(levels, y_positions, widths):
            # 绘制梯形
            trap = plt.Polygon([
                (-width/2, y-0.35), (width/2, y-0.35),
                (width/2*0.7, y+0.35), (-width/2*0.7, y+0.35)
            ], facecolor=color, edgecolor='white', linewidth=2, alpha=0.85)
            ax.add_patch(trap)
            
            # 标签和数值
            pct = value/total*100 if total > 0 else 0
            ax.text(0, y, f'{label}\n{value}万 ({pct:.1f}%)', ha='center', va='center',
                   fontsize=10, fontweight='bold', color='white')
        
        # 说明文字
        ax.text(0, 0.1, '流动性说明: 高=1月内可变现 | 中=3月内 | 低=需较长时间', 
                ha='center', fontsize=8, color=COLORS['muted'])
        
        return self._save_to_buffer(fig)

    # ========== 图表7: 核心关切紧迫度矩阵 ==========
    def generate_concern_matrix(self, concerns: List[Dict]) -> io.BytesIO:
        """
        生成核心关切紧迫度矩阵图
        
        Args:
            concerns: 关切列表，如 [{"concern": "子女教育", "urgency": "高", "importance": "高"}, ...]
        """
        fig, ax = plt.subplots(figsize=(9, 7))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        
        # 绘制四象限背景
        ax.axhline(y=5, color=COLORS['muted'], linestyle='--', alpha=0.5)
        ax.axvline(x=5, color=COLORS['muted'], linestyle='--', alpha=0.5)
        
        # 象限标签
        ax.text(7.5, 9, '紧急且重要', ha='center', fontsize=11, 
                color=COLORS['warning'], fontweight='bold', alpha=0.7)
        ax.text(2.5, 9, '重要不紧急', ha='center', fontsize=11, 
                color=COLORS['gold'], fontweight='bold', alpha=0.7)
        ax.text(7.5, 1, '紧急不重要', ha='center', fontsize=11, 
                color=COLORS['accent'], fontweight='bold', alpha=0.7)
        ax.text(2.5, 1, '不紧急不重要', ha='center', fontsize=11, 
                color=COLORS['muted'], fontweight='bold', alpha=0.7)
        
        # 紧迫度映射
        urgency_map = {'高': 7.5, '中': 5, '低': 2.5}
        importance_map = {'高': 7.5, '中': 5, '低': 2.5}
        
        # 绘制关切点
        colors = [COLORS['warning'], COLORS['gold'], COLORS['accent'], 
                  COLORS['purple'], COLORS['success']]
        
        for i, concern in enumerate(concerns[:8]):  # 最多显示8个
            x = urgency_map.get(concern.get('urgency', '中'), 5) + np.random.uniform(-0.8, 0.8)
            y = importance_map.get(concern.get('importance', '中'), 5) + np.random.uniform(-0.8, 0.8)
            color = colors[i % len(colors)]
            
            # 气泡
            circle = Circle((x, y), 0.6, facecolor=color, edgecolor='white', 
                           linewidth=2, alpha=0.8)
            ax.add_patch(circle)
            
            # 标签
            ax.text(x, y, concern.get('concern', '')[:4], ha='center', va='center',
                   fontsize=8, color='white', fontweight='bold')
        
        ax.set_xlabel('紧迫程度', fontsize=12, fontweight='bold')
        ax.set_ylabel('重要程度', fontsize=12, fontweight='bold')
        ax.set_title('核心关切紧迫度矩阵', fontsize=14, fontweight='bold', 
                    color=COLORS['primary'], pad=15)
        ax.set_xticks([2.5, 5, 7.5])
        ax.set_xticklabels(['低', '中', '高'])
        ax.set_yticks([2.5, 5, 7.5])
        ax.set_yticklabels(['低', '中', '高'])
        
        return self._save_to_buffer(fig)

    # ========== 图表8: 保障缺口对比横向条形图 ==========
    def generate_gap_comparison(self, gap_data: List[Dict]) -> io.BytesIO:
        """
        生成保障缺口对比图
        
        Args:
            gap_data: 缺口数据列表，如 [{"name": "寿险", "current": 0, "recommended": 500}, ...]
        """
        names = [item['name'] for item in gap_data]
        current = [float(item.get('current', 0) or 0) for item in gap_data]
        recommended = [float(item.get('recommended', 0) or 0) for item in gap_data]
        
        fig, ax = plt.subplots(figsize=(10, 5))
        y_pos = np.arange(len(names))
        height = 0.35
        
        # 绘制条形
        bars1 = ax.barh(y_pos - height/2, recommended, height, label='建议保额', 
                       color=COLORS['primary'], alpha=0.8)
        bars2 = ax.barh(y_pos + height/2, current, height, label='现有保额', 
                       color=COLORS['success'], alpha=0.8)
        
        # 添加缺口标注
        for i, (cur, rec) in enumerate(zip(current, recommended)):
            gap = rec - cur
            if gap > 0:
                ax.annotate(f'缺口: {gap:.0f}万', xy=(rec + 5, i - height/2),
                           fontsize=9, color=COLORS['warning'], fontweight='bold')
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(names, fontsize=11)
        ax.set_xlabel('保额（万元）', fontsize=11)
        ax.set_title('保障缺口对比分析', fontsize=14, fontweight='bold', 
                    color=COLORS['primary'], pad=15)
        ax.legend(loc='lower right', fontsize=10)
        ax.grid(axis='x', alpha=0.3)
        
        # 设置x轴范围
        max_val = max(max(current), max(recommended)) * 1.2
        ax.set_xlim(0, max_val)
        
        return self._save_to_buffer(fig)

    # ========== 图表9: 教育金准备进度图 ==========
    def generate_education_progress(self, children_data: List[Dict]) -> io.BytesIO:
        """
        生成教育金准备进度图
        
        Args:
            children_data: 子女教育金数据列表
        """
        if not children_data:
            return self._generate_empty_chart("暂无教育金规划数据")
        
        fig, ax = plt.subplots(figsize=(10, 5))
        
        labels = [child.get('child_desc', f'子女{i+1}') for i, child in enumerate(children_data)]
        targets = [float(child.get('estimated_total_cost', 0) or 0) for child in children_data]
        current = [float(child.get('current_savings', 0) or 0) for child in children_data]
        gaps = [float(child.get('gap', 0) or 0) for child in children_data]
        
        x = np.arange(len(labels))
        width = 0.25
        
        bars1 = ax.bar(x - width, targets, width, label='目标金额', color=COLORS['primary'])
        bars2 = ax.bar(x, current, width, label='已准备', color=COLORS['success'])
        bars3 = ax.bar(x + width, gaps, width, label='缺口', color=COLORS['warning'])
        
        ax.set_ylabel('金额（万元）', fontsize=11)
        ax.set_title('教育金准备进度', fontsize=14, fontweight='bold', 
                    color=COLORS['primary'], pad=15)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=10)
        ax.legend(loc='upper right', fontsize=10)
        ax.grid(axis='y', alpha=0.3)
        
        # 添加数值标注
        for bars in [bars1, bars2, bars3]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.annotate(f'{height:.0f}', xy=(bar.get_x() + bar.get_width()/2, height),
                               xytext=(0, 3), textcoords="offset points",
                               ha='center', fontsize=8, fontweight='bold')
        
        return self._save_to_buffer(fig)

    # ========== 图表10: 养老金缺口瀑布图 ==========
    def generate_retirement_waterfall(self, retirement_data: Dict) -> io.BytesIO:
        """
        生成养老金缺口瀑布图
        
        Args:
            retirement_data: 养老金数据字典
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # 数据准备
        total_need = float(retirement_data.get('total_retirement_need', 0) or 0)
        social_security = float(retirement_data.get('social_security_estimate', 0) or 0)
        current_savings = float(retirement_data.get('current_retirement_savings', 0) or 0)
        gap = float(retirement_data.get('gap', 0) or 0)
        
        categories = ['退休总需求', '社保覆盖', '已有储备', '缺口']
        values = [total_need, -social_security, -current_savings, gap]
        
        # 计算瀑布图位置
        cumulative = [0]
        for i, v in enumerate(values[:-1]):
            if i == 0:
                cumulative.append(v)
            else:
                cumulative.append(cumulative[-1] + v)
        
        colors = [COLORS['primary'], COLORS['success'], COLORS['success'], COLORS['warning']]
        
        # 绘制瀑布图
        for i, (cat, val, cum, color) in enumerate(zip(categories, values, cumulative, colors)):
            if i == 0:
                ax.bar(i, val, color=color, edgecolor='white', linewidth=2)
            elif i == len(categories) - 1:
                ax.bar(i, val, bottom=0, color=color, edgecolor='white', linewidth=2)
            else:
                ax.bar(i, abs(val), bottom=cum + val if val < 0 else cum, 
                      color=color, edgecolor='white', linewidth=2)
            
            # 数值标注
            y_pos = val/2 if i == 0 else (cum + val/2 if i == len(categories)-1 else cum + val/2)
            ax.text(i, y_pos if i != len(categories)-1 else val/2, 
                   f'{abs(val):.0f}万', ha='center', va='center',
                   fontsize=11, fontweight='bold', color='white')
        
        # 连接线
        for i in range(len(categories) - 1):
            if i == 0:
                ax.plot([i+0.4, i+0.6], [values[0], values[0]], 
                       color=COLORS['muted'], linestyle='--', lw=1)
            else:
                ax.plot([i+0.4, i+0.6], [cumulative[i+1], cumulative[i+1]], 
                       color=COLORS['muted'], linestyle='--', lw=1)
        
        ax.set_xticks(range(len(categories)))
        ax.set_xticklabels(categories, fontsize=11, fontweight='bold')
        ax.set_ylabel('金额（万元）', fontsize=11)
        ax.set_title('养老金缺口分解', fontsize=14, fontweight='bold', 
                    color=COLORS['primary'], pad=15)
        ax.grid(axis='y', alpha=0.3)
        ax.axhline(y=0, color=COLORS['text'], linewidth=0.5)
        
        return self._save_to_buffer(fig)

    # ========== 图表11: 现金流压力测试对比图 ==========
    def generate_cashflow_stress_test(self, normal_flow: List[float], 
                                      stress_flow: List[float],
                                      years: List[int]) -> io.BytesIO:
        """
        生成现金流压力测试对比图
        
        Args:
            normal_flow: 正常情况现金流
            stress_flow: 压力情况现金流
            years: 年份列表
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.plot(years, normal_flow, 'o-', color=COLORS['success'], linewidth=2.5,
               markersize=8, label='正常情况')
        ax.plot(years, stress_flow, 's--', color=COLORS['warning'], linewidth=2.5,
               markersize=8, label='风险情况')
        
        # 填充差异区域
        ax.fill_between(years, normal_flow, stress_flow, alpha=0.2, color=COLORS['warning'])
        
        ax.axhline(y=0, color=COLORS['text'], linewidth=1, linestyle='-')
        ax.set_xlabel('年份', fontsize=11)
        ax.set_ylabel('年度现金流（万元）', fontsize=11)
        ax.set_title('家庭现金流压力测试', fontsize=14, fontweight='bold', 
                    color=COLORS['primary'], pad=15)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        
        # 标注关键差异
        max_diff_idx = np.argmax([n - s for n, s in zip(normal_flow, stress_flow)])
        diff = normal_flow[max_diff_idx] - stress_flow[max_diff_idx]
        ax.annotate(f'最大差距\n{diff:.0f}万', 
                   xy=(years[max_diff_idx], stress_flow[max_diff_idx]),
                   xytext=(years[max_diff_idx]+0.5, stress_flow[max_diff_idx]-20),
                   fontsize=9, color=COLORS['warning'],
                   arrowprops=dict(arrowstyle='->', color=COLORS['warning']))
        
        return self._save_to_buffer(fig)

    # ========== 图表12: 风险情景影响雷达图 ==========
    def generate_risk_scenario_radar(self, scenarios: Dict[str, Dict]) -> io.BytesIO:
        """
        生成风险情景影响雷达图（支持3-5个情景）
        
        Args:
            scenarios: 风险情景影响数据
        """
        categories = ['家庭收入', '生活水平', '子女教育', '父母赡养', '资产安全', '心理压力']
        
        fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(projection='polar'))
        
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        angles += angles[:1]
        
        colors = [COLORS['warning'], COLORS['gold'], COLORS['accent'],
                  COLORS['purple'], '#E67E22']
        labels_map = {
            'scenario_death': '经济支柱身故',
            'scenario_critical_illness': '罹患重疾',
            'scenario_no_action': '不采取改善措施',
            'scenario_enterprise_crisis': '企业债务危机',
            'scenario_inheritance_failure': '传承失败',
        }
        
        for i, (scenario_key, scenario_data) in enumerate(scenarios.items()):
            values = [scenario_data.get(cat, 5) for cat in categories]
            values += values[:1]
            
            label = labels_map.get(scenario_key, scenario_key)
            ax.plot(angles, values, 'o-', linewidth=2, color=colors[i % len(colors)], 
                   label=label, markersize=6)
            ax.fill(angles, values, alpha=0.08, color=colors[i % len(colors)])
        
        ax.set_ylim(0, 10)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, size=10, fontweight='bold')
        ax.set_yticks([2, 4, 6, 8, 10])
        ax.set_yticklabels(['2', '4', '6', '8', '10'], size=8, color=COLORS['muted'])
        ax.grid(True, linestyle='--', alpha=0.5)
        
        ax.legend(loc='upper right', bbox_to_anchor=(1.35, 1.1), fontsize=9)
        plt.title('风险情景影响程度评估\n(分值越高影响越大)', size=14, pad=25, 
                 fontweight='bold', color=COLORS['primary'])
        
        return self._save_to_buffer(fig)

    # ========== 图表13: 保障规划优先级路线图 ==========
    def generate_protection_roadmap(self, plans: List[Dict]) -> io.BytesIO:
        """
        生成保障规划优先级路线图
        
        Args:
            plans: 保障规划列表
        """
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 4)
        ax.axis('off')
        
        # 标题
        ax.text(6, 3.7, '保障规划实施路线图', ha='center', fontsize=14, 
                fontweight='bold', color=COLORS['primary'])
        
        # 时间轴
        ax.axhline(y=2, xmin=0.05, xmax=0.95, color=COLORS['muted'], linewidth=3)
        
        # 阶段标记
        phases = [
            ('近期\n(1-3月)', 2, COLORS['warning']),
            ('中期\n(3-6月)', 6, COLORS['gold']),
            ('长期\n(6-12月)', 10, COLORS['success'])
        ]
        
        for label, x, color in phases:
            circle = Circle((x, 2), 0.3, facecolor=color, edgecolor='white', linewidth=2)
            ax.add_patch(circle)
            ax.text(x, 1.2, label, ha='center', fontsize=9, color=color, fontweight='bold')
        
        # 规划项目
        phase_plans = {'近期': [], '中期': [], '长期': []}
        for plan in plans:
            timeframe = plan.get('timeframe', '中期')
            if '1' in timeframe or '近期' in timeframe or '立即' in timeframe:
                phase_plans['近期'].append(plan)
            elif '长期' in timeframe or '年' in timeframe:
                phase_plans['长期'].append(plan)
            else:
                phase_plans['中期'].append(plan)
        
        x_positions = {'近期': 2, '中期': 6, '长期': 10}
        
        for phase, plans_list in phase_plans.items():
            x = x_positions[phase]
            for i, plan in enumerate(plans_list[:3]):  # 最多显示3个
                y = 2.8 + i * 0.4
                insurance_type = plan.get('insurance_type', plan.get('action', ''))[:8]
                ax.text(x, y, f"• {insurance_type}", ha='center', fontsize=9, 
                       color=COLORS['text'], fontweight='bold')
        
        return self._save_to_buffer(fig)

    # ========== 图表14: 年度保费预算分配饼图 ==========
    def generate_premium_allocation(self, premium_data: Dict[str, float]) -> io.BytesIO:
        """
        生成年度保费预算分配饼图
        
        Args:
            premium_data: 保费分配字典，如 {"定期寿险": 1.5, "重疾险": 2.0, ...}
        """
        labels = list(premium_data.keys())
        sizes = list(premium_data.values())
        
        colors = [COLORS['primary'], COLORS['warning'], COLORS['accent'],
                  COLORS['gold'], COLORS['purple'], COLORS['success']][:len(labels)]
        
        fig, ax = plt.subplots(figsize=(8, 6))
        
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                          colors=colors, startangle=90,
                                          explode=[0.02] * len(labels),
                                          textprops=dict(fontsize=9))
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        total = sum(sizes)
        ax.set_title(f'年度保费预算分配\n总计: {total:.1f}万元', fontsize=14, 
                    fontweight='bold', color=COLORS['primary'], pad=20)
        
        return self._save_to_buffer(fig)

    # ========== 图表15: 资产配置现状vs目标对比图 ==========
    def generate_allocation_comparison(self, current: Dict[str, float], 
                                       target: Dict[str, float]) -> io.BytesIO:
        """
        生成资产配置现状vs目标对比图
        
        Args:
            current: 当前配置
            target: 目标配置
        """
        categories = list(set(list(current.keys()) + list(target.keys())))
        current_values = [current.get(cat, 0) for cat in categories]
        target_values = [target.get(cat, 0) for cat in categories]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        x = np.arange(len(categories))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, current_values, width, label='当前配置', 
                      color=COLORS['secondary'], alpha=0.8)
        bars2 = ax.bar(x + width/2, target_values, width, label='建议配置', 
                      color=COLORS['success'], alpha=0.8)
        
        ax.set_ylabel('占比 (%)', fontsize=11)
        ax.set_title('资产配置对比', fontsize=14, fontweight='bold', 
                    color=COLORS['primary'], pad=15)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=10)
        ax.legend(loc='upper right', fontsize=10)
        ax.grid(axis='y', alpha=0.3)
        
        # 添加数值标注
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.annotate(f'{height:.0f}%', xy=(bar.get_x() + bar.get_width()/2, height),
                               xytext=(0, 3), textcoords="offset points",
                               ha='center', fontsize=9, fontweight='bold')
        
        return self._save_to_buffer(fig)

    # ========== 图表16: 行动路径甘特图 ==========
    def generate_action_gantt(self, actions: List[Dict]) -> io.BytesIO:
        """
        生成行动路径甘特图
        
        Args:
            actions: 行动列表，包含阶段、事项、时间框架
        """
        if not actions:
            return self._generate_empty_chart("暂无行动计划数据")
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        phase_colors = {
            '近期': COLORS['warning'],
            '中期': COLORS['gold'],
            '长期': COLORS['success'],
            'immediate': COLORS['warning'],
            'short_term': COLORS['gold'],
            'long_term': COLORS['success'],
        }
        
        phase_positions = {
            '近期': (0, 3), 'immediate': (0, 3),
            '中期': (3, 6), 'short_term': (3, 6),
            '长期': (6, 12), 'long_term': (6, 12),
        }
        
        y_pos = len(actions) - 1
        y_labels = []
        
        for action in actions:
            phase = action.get('phase', '中期')
            action_text = action.get('action', '')[:20]
            color = phase_colors.get(phase, COLORS['secondary'])
            start, end = phase_positions.get(phase, (3, 6))
            
            # 绘制条形
            ax.barh(y_pos, end - start, left=start, height=0.6, 
                   color=color, alpha=0.8, edgecolor='white', linewidth=1)
            
            # 在条形内显示文字
            ax.text((start + end) / 2, y_pos, action_text, 
                   ha='center', va='center', fontsize=8, color='white', fontweight='bold')
            
            y_labels.append(action_text)
            y_pos -= 1
        
        ax.set_xlim(0, 12)
        ax.set_ylim(-0.5, len(actions) - 0.5)
        ax.set_xlabel('月份', fontsize=11)
        ax.set_yticks(range(len(actions) - 1, -1, -1))
        ax.set_yticklabels(y_labels, fontsize=9)
        ax.set_title('行动计划时间表', fontsize=14, fontweight='bold', 
                    color=COLORS['primary'], pad=15)
        
        # 添加阶段分隔线
        for x in [3, 6]:
            ax.axvline(x=x, color=COLORS['muted'], linestyle='--', alpha=0.5)
        
        # 阶段标签
        ax.text(1.5, len(actions) + 0.3, '近期(1-3月)', ha='center', fontsize=9, 
               color=COLORS['warning'], fontweight='bold')
        ax.text(4.5, len(actions) + 0.3, '中期(3-6月)', ha='center', fontsize=9, 
               color=COLORS['gold'], fontweight='bold')
        ax.text(9, len(actions) + 0.3, '长期(6-12月)', ha='center', fontsize=9, 
               color=COLORS['success'], fontweight='bold')
        
        ax.grid(axis='x', alpha=0.3)
        
        return self._save_to_buffer(fig)

    # ========== 辅助方法 ==========
    def _generate_empty_chart(self, message: str) -> io.BytesIO:
        """生成空图表占位符"""
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.text(0.5, 0.5, message, ha='center', va='center', fontsize=14,
               color=COLORS['muted'], transform=ax.transAxes)
        ax.axis('off')
        return self._save_to_buffer(fig)

    # ========== 图表17: 信托架构示意图 ==========
    def generate_trust_architecture(self, components: List[Dict]) -> io.BytesIO:
        """
        生成信托架构示意图（文字规整版）
        
        Args:
            components: 信托组件列表，每个包含name, type, purpose等
        """
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, 5.5))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 7)
        ax.axis('off')

        # 标题
        ax.text(5, 6.6, '保险+信托 立体化架构', ha='center', fontsize=14,
                fontweight='bold', color=COLORS['primary'])

        # 顶层：委托人（客户）
        self._draw_arch_box(ax, 5, 5.5, '委托人', COLORS['primary'], width=2.5, height=0.7)

        # 中间层：各信托组件
        type_colors = {
            'insurance_trust': COLORS['accent'],
            'family_trust': COLORS['secondary'],
            'service_trust': COLORS['gold'],
        }
        type_icons = {
            'insurance_trust': '保险金信托',
            'family_trust': '家族信托',
            'service_trust': '服务信托',
        }

        n = len(components)
        if n == 1:
            positions = [5]
        elif n == 2:
            positions = [3, 7]
        else:
            positions = [2, 5, 8]

        for i, (comp, x_pos) in enumerate(zip(components[:3], positions)):
            comp_type = comp.get('type', '')
            color = type_colors.get(comp_type, COLORS['secondary'])
            name = type_icons.get(comp_type, comp.get('name', '信托')[:6])

            self._draw_arch_box(ax, x_pos, 3.8, name, color, width=2.8, height=0.7)

            # 从委托人到信托的箭头
            ax.annotate('', xy=(x_pos, 4.2), xytext=(5, 5.1),
                       arrowprops=dict(arrowstyle='->', color=color, lw=1.5))

        # 底层：受益人
        ax.text(5, 2.2, '受 益 人', ha='center', fontsize=12,
                fontweight='bold', color=COLORS['success'])
        beneficiaries = ['配偶', '子女', '父母']
        b_positions = [2.5, 5, 7.5]
        for b, bx in zip(beneficiaries, b_positions):
            self._draw_arch_box(ax, bx, 1.2, b, COLORS['success'], width=2, height=0.6)

        # 从信托到受益人的箭头
        for x_pos in positions[:len(components)]:
            ax.annotate('', xy=(5, 2.6), xytext=(x_pos, 3.4),
                       arrowprops=dict(arrowstyle='->', color=COLORS['muted'],
                                      lw=1, linestyle='dashed'))

        # 底部解读
        ax.text(5, 0.3, '说明: 信托财产独立于委托人个人财产，具有破产隔离效力', 
                ha='center', fontsize=9, color=COLORS['muted'], style='italic')

        return self._save_to_buffer(fig)

    def _draw_arch_box(self, ax, x, y, text, color, width=2.5, height=0.7):
        """绘制架构图中的圆角方框（文字限制长度）"""
        box = FancyBboxPatch((x - width/2, y - height/2), width, height,
                            boxstyle="round,pad=0.05,rounding_size=0.1",
                            facecolor='white', edgecolor=color, linewidth=2)
        ax.add_patch(box)
        # 限制文字长度
        display_text = str(text)[:8] if len(str(text)) > 8 else str(text)
        ax.text(x, y, display_text, ha='center', va='center', fontsize=11,
                fontweight='bold', color=color)

    # ========== 图表18: 传承时间线 ==========
    def generate_succession_timeline(self, events: List[Dict]) -> io.BytesIO:
        """
        生成财富传承关键节点时间线
        
        Args:
            events: 事件列表，每个包含year_offset, label, description, category
        """
        if not events:
            return self._generate_empty_chart("暂无传承时间线数据")

        # 按年份排序
        events = sorted(events, key=lambda e: e.get('year_offset', 0))

        fig, ax = plt.subplots(figsize=(12, 5))
        max_year = max(e.get('year_offset', 0) for e in events)
        ax.set_xlim(-1, max_year + 2)
        ax.set_ylim(-1.5, 2.5)
        ax.axis('off')

        # 标题
        ax.text((max_year + 1) / 2, 2.2, '财富传承关键节点时间线', ha='center',
                fontsize=14, fontweight='bold', color=COLORS['primary'])

        # 主时间轴线
        ax.axhline(y=0.5, xmin=0.02, xmax=0.98, color=COLORS['muted'], linewidth=3, alpha=0.5)

        # 类别颜色
        cat_colors = {
            'milestone': COLORS['primary'],
            'children': COLORS['accent'],
            'risk': COLORS['warning'],
            'retirement': COLORS['gold'],
        }

        for i, event in enumerate(events):
            x = event.get('year_offset', 0)
            label = event.get('label', '')
            desc = event.get('description', '')
            category = event.get('category', 'milestone')
            color = cat_colors.get(category, COLORS['secondary'])

            # 节点圆点
            circle = Circle((x, 0.5), 0.2, facecolor=color, edgecolor='white', linewidth=2, zorder=5)
            ax.add_patch(circle)

            # 交替上下显示
            is_above = i % 2 == 0
            y_label = 1.5 if is_above else -0.5
            y_desc = 1.2 if is_above else -0.8
            va = 'bottom' if is_above else 'top'

            # 连接虚线
            y_line_end = 0.9 if is_above else 0.1
            y_line_start = 1.1 if is_above else -0.1
            ax.plot([x, x], [y_line_end, y_line_start], color=color, linestyle=':', linewidth=1.5)

            # 年份标注
            ax.text(x, y_label, f'+{x}年' if x > 0 else '现在', ha='center',
                    fontsize=10, fontweight='bold', color=color)

            # 事件标签
            ax.text(x, y_desc, label, ha='center', fontsize=9, color=COLORS['text'])

        # 底部图例
        legend_items = [
            ('里程碑', COLORS['primary']),
            ('子女事件', COLORS['accent']),
            ('风险节点', COLORS['warning']),
        ]
        for i, (label, color) in enumerate(legend_items):
            x_legend = 2 + i * 3
            circle = Circle((x_legend, -1.2), 0.12, facecolor=color, edgecolor='white', linewidth=1)
            ax.add_patch(circle)
            ax.text(x_legend + 0.3, -1.2, label, va='center', fontsize=8, color=COLORS['text'])

        return self._save_to_buffer(fig)

    # ========== 制式图表19: 六维健康度评估体系图 ==========
    def generate_health_dimension_framework(self) -> io.BytesIO:
        """
        纯制式：六维健康度评估体系说明图
        展示六个评估维度及其含义
        """
        from .static_content import HEALTH_DIMENSIONS
        
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, 5.5))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis('off')
        
        # 标题
        ax.text(5, 9.5, '六维健康度评估体系', ha='center', fontsize=16, 
                fontweight='bold', color=COLORS['primary'])
        
        # 六边形中心
        center_x, center_y = 5, 5
        radius = 2.8
        
        # 六个维度的位置（从正上方开始，顺时针）
        angles = [np.pi/2, np.pi/6, -np.pi/6, -np.pi/2, -5*np.pi/6, 5*np.pi/6]
        
        for i, (angle, dim) in enumerate(zip(angles, HEALTH_DIMENSIONS)):
            # 计算位置
            x = center_x + radius * np.cos(angle)
            y = center_y + radius * np.sin(angle)
            
            # 绘制节点圆
            color = DIMENSION_COLORS[i]
            circle = Circle((x, y), 0.6, facecolor=color, edgecolor='white', 
                           linewidth=2, alpha=0.9, zorder=3)
            ax.add_patch(circle)
            
            # 维度名称（在圆内）
            ax.text(x, y, dim['name'], ha='center', va='center', 
                   fontsize=11, fontweight='bold', color='white', zorder=4)
            
            # 说明文字（在圆外）
            desc_radius = radius + 1.2
            desc_x = center_x + desc_radius * np.cos(angle)
            desc_y = center_y + desc_radius * np.sin(angle)
            
            # 调整文字对齐方式
            ha = 'center'
            if np.cos(angle) > 0.3:
                ha = 'left'
            elif np.cos(angle) < -0.3:
                ha = 'right'
            
            ax.text(desc_x, desc_y, dim['desc'], ha=ha, va='center',
                   fontsize=9, color=COLORS['text'], wrap=True)
            
            # 连接线
            line_start_x = center_x + 0.5 * np.cos(angle)
            line_start_y = center_y + 0.5 * np.sin(angle)
            line_end_x = x - 0.6 * np.cos(angle)
            line_end_y = y - 0.6 * np.sin(angle)
            ax.plot([line_start_x, line_end_x], [line_start_y, line_end_y], 
                   color=COLORS['muted'], linewidth=1.5, alpha=0.5, zorder=1)
        
        # 中心圆
        center_circle = Circle((center_x, center_y), 0.8, facecolor=COLORS['primary'],
                               edgecolor='white', linewidth=3, zorder=5)
        ax.add_patch(center_circle)
        ax.text(center_x, center_y, '健康度\n评估', ha='center', va='center',
               fontsize=10, fontweight='bold', color='white', zorder=6)
        
        # 底部说明
        ax.text(5, 0.8, '每个维度按1-5分评估，综合评分反映家庭财富健康状况', 
               ha='center', fontsize=9, color=COLORS['muted'], style='italic')
        
        return self._save_to_buffer(fig)

    # ========== 制式图表20: KYC三阶段分析流程图 ==========
    def generate_kyc_pipeline_diagram(self) -> io.BytesIO:
        """
        纯制式：三阶段分析流程图
        展示客户画像提取 → 缺口分析 → 方案定制的流程
        """
        from .static_content import KYC_THREE_STAGES
        
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, 4))
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 6)
        ax.axis('off')
        
        # 标题
        ax.text(6, 5.5, '三阶段深度诊断流程', ha='center', fontsize=14, 
                fontweight='bold', color=COLORS['primary'])
        
        # 三个阶段的位置
        stage_x = [2, 6, 10]
        stage_y = 3
        box_width = 2.5
        box_height = 1.8
        
        stage_colors = [COLORS['primary'], COLORS['secondary'], COLORS['accent']]
        
        for i, (x, stage) in enumerate(zip(stage_x, KYC_THREE_STAGES)):
            # 绘制圆角矩形
            rect = FancyBboxPatch((x - box_width/2, stage_y - box_height/2), 
                                  box_width, box_height,
                                  boxstyle="round,pad=0.05,rounding_size=0.2",
                                  facecolor=stage_colors[i], edgecolor='white',
                                  linewidth=2, alpha=0.9)
            ax.add_patch(rect)
            
            # 阶段编号
            ax.text(x, stage_y + 0.5, stage['stage'], ha='center', va='center',
                   fontsize=9, color='white', alpha=0.8)
            
            # 阶段名称
            ax.text(x, stage_y, stage['name'], ha='center', va='center',
                   fontsize=11, fontweight='bold', color='white')
            
            # 阶段描述
            ax.text(x, stage_y - 0.5, stage['desc'][:12], ha='center', va='center',
                   fontsize=8, color='white', alpha=0.9)
            
            # 绘制箭头（除了最后一个）
            if i < 2:
                arrow = FancyArrowPatch((x + box_width/2 + 0.1, stage_y),
                                        (stage_x[i+1] - box_width/2 - 0.1, stage_y),
                                        arrowstyle='->', mutation_scale=15,
                                        color=COLORS['gold'], linewidth=2)
                ax.add_patch(arrow)
        
        # 输入输出标注
        ax.text(2, stage_y - 1.5, '输入：访谈记录', ha='center', fontsize=8, color=COLORS['muted'])
        ax.text(6, stage_y - 1.5, '输入：客户画像', ha='center', fontsize=8, color=COLORS['muted'])
        ax.text(10, stage_y - 1.5, '输出：诊断报告', ha='center', fontsize=8, color=COLORS['muted'])
        
        return self._save_to_buffer(fig)

    # ========== 制式图表21: 人-家-企-社四维关系图 ==========
    def generate_rjqs_framework(self, client_data: Dict = None) -> io.BytesIO:
        """
        混合：人-家-企-社四维关系图
        制式框架 + 可选填入客户概要数据
        """
        from .static_content import RJQS_DIMENSIONS
        
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, CHART_WIDTH))
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.axis('off')
        
        # 标题
        ax.text(5, 9.5, '人-家-企-社四维分析框架', ha='center', fontsize=14, 
                fontweight='bold', color=COLORS['primary'])
        
        # 四个维度的位置（2x2网格）
        positions = {
            '人': (3, 6.5),
            '家': (7, 6.5),
            '企': (3, 3),
            '社': (7, 3),
        }
        
        # 绘制四个圆
        for key, (x, y) in positions.items():
            dim = RJQS_DIMENSIONS[key]
            color = dim['color']
            
            # 主圆
            circle = Circle((x, y), 1.5, facecolor=color, edgecolor='white',
                           linewidth=3, alpha=0.85, zorder=2)
            ax.add_patch(circle)
            
            # 维度汉字（大号）
            ax.text(x, y + 0.3, key, ha='center', va='center',
                   fontsize=28, fontweight='bold', color='white', zorder=3)
            
            # 维度名称
            ax.text(x, y - 0.5, dim['name'], ha='center', va='center',
                   fontsize=10, color='white', zorder=3)
        
        # 中心交汇点
        center_circle = Circle((5, 4.75), 0.6, facecolor=COLORS['gold'],
                               edgecolor='white', linewidth=2, zorder=4)
        ax.add_patch(center_circle)
        ax.text(5, 4.75, '协同', ha='center', va='center',
               fontsize=10, fontweight='bold', color='white', zorder=5)
        
        # 连接线（虚线）
        connections = [
            ((3, 6.5), (5, 4.75)),  # 人->中心
            ((7, 6.5), (5, 4.75)),  # 家->中心
            ((3, 3), (5, 4.75)),    # 企->中心
            ((7, 3), (5, 4.75)),    # 社->中心
        ]
        for (x1, y1), (x2, y2) in connections:
            # 计算从圆边缘开始的点
            dx, dy = x2 - x1, y2 - y1
            dist = np.sqrt(dx**2 + dy**2)
            x1_adj = x1 + 1.5 * dx / dist
            y1_adj = y1 + 1.5 * dy / dist
            x2_adj = x2 - 0.6 * dx / dist
            y2_adj = y2 - 0.6 * dy / dist
            ax.plot([x1_adj, x2_adj], [y1_adj, y2_adj], 
                   color=COLORS['muted'], linestyle='--', linewidth=1.5, alpha=0.5, zorder=1)
        
        # 底部说明
        focus_texts = [
            f"人：{RJQS_DIMENSIONS['人']['focus']}",
            f"家：{RJQS_DIMENSIONS['家']['focus']}",
            f"企：{RJQS_DIMENSIONS['企']['focus']}",
            f"社：{RJQS_DIMENSIONS['社']['focus']}",
        ]
        ax.text(5, 1.2, '  |  '.join(focus_texts[:2]), ha='center', fontsize=7, color=COLORS['muted'])
        ax.text(5, 0.6, '  |  '.join(focus_texts[2:]), ha='center', fontsize=7, color=COLORS['muted'])
        
        return self._save_to_buffer(fig)

    # ========== 制式图表22: 企业风险传导路径图 ==========
    def generate_enterprise_risk_path(self) -> io.BytesIO:
        """
        纯制式：企业风险向家庭传导的路径图
        展示企业风险如何传导到家庭资产
        """
        from .static_content import ENTERPRISE_RISK_PATHS
        
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, 4.5))
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 6)
        ax.axis('off')
        
        # 标题
        ax.text(6, 5.5, '企业风险向家庭传导路径', ha='center', fontsize=14, 
                fontweight='bold', color=COLORS['primary'])
        
        # 左侧：企业风险源
        source_box = FancyBboxPatch((0.5, 2), 2, 2.5,
                                    boxstyle="round,pad=0.05,rounding_size=0.2",
                                    facecolor=COLORS['warning'], edgecolor='white',
                                    linewidth=2, alpha=0.9)
        ax.add_patch(source_box)
        ax.text(1.5, 3.25, '企业\n风险源', ha='center', va='center',
               fontsize=12, fontweight='bold', color='white')
        
        # 右侧：家庭资产
        target_box = FancyBboxPatch((9.5, 2), 2, 2.5,
                                    boxstyle="round,pad=0.05,rounding_size=0.2",
                                    facecolor=COLORS['success'], edgecolor='white',
                                    linewidth=2, alpha=0.9)
        ax.add_patch(target_box)
        ax.text(10.5, 3.25, '家庭\n资产', ha='center', va='center',
               fontsize=12, fontweight='bold', color='white')
        
        # 传导路径（三条）
        path_y = [4.2, 3.25, 2.3]
        path_colors = [COLORS['warning'], COLORS['gold'], COLORS['warning']]
        
        for i, (risk, y) in enumerate(zip(ENTERPRISE_RISK_PATHS[:3], path_y)):
            # 路径箭头
            arrow = FancyArrowPatch((2.7, y), (9.3, y),
                                    arrowstyle='->', mutation_scale=12,
                                    color=path_colors[i], linewidth=2, alpha=0.8)
            ax.add_patch(arrow)
            
            # 路径标签（在箭头上方）
            path_text = risk['path']
            ax.text(6, y + 0.25, path_text, ha='center', va='bottom',
                   fontsize=8, color=COLORS['text'],
                   bbox=dict(boxstyle='round,pad=0.2', facecolor='white', 
                            edgecolor=COLORS['muted'], alpha=0.9))
        
        # 底部警示
        ax.text(6, 0.8, '提示：企业风险隔离须在风险发生前建立，而非事后补救', 
               ha='center', fontsize=9, color=COLORS['warning'], style='italic',
               fontweight='bold')
        
        return self._save_to_buffer(fig)

    # ========== 制式图表23: 行业资产配置基准图 ==========
    def generate_industry_benchmark(self) -> io.BytesIO:
        """
        纯制式：高净值人群资产配置基准参考图
        展示行业平均的资产配置比例
        """
        from .data_references import HNW_BEHAVIOR
        
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, 4))
        
        # 配置数据（来自行业报告）
        categories = ['现金存款', '保险年金', '股票基金', '不动产', '另类投资']
        values = [15, 20, 25, 25, 15]  # 百分比
        colors = [COLORS['accent'], COLORS['success'], COLORS['primary'], 
                  COLORS['gold'], COLORS['purple']]
        
        # 水平条形图
        y_pos = np.arange(len(categories))
        bars = ax.barh(y_pos, values, color=colors, edgecolor='white', linewidth=1, height=0.6)
        
        # 设置Y轴
        ax.set_yticks(y_pos)
        ax.set_yticklabels(categories, fontsize=11)
        
        # 设置X轴
        ax.set_xlim(0, 35)
        ax.set_xlabel('配置占比 (%)', fontsize=10)
        
        # 添加数值标签
        for bar, val in zip(bars, values):
            ax.text(val + 0.5, bar.get_y() + bar.get_height()/2, f'{val}%',
                   va='center', fontsize=10, fontweight='bold', color=COLORS['text'])
        
        # 标题
        ax.set_title('高净值人群资产配置基准参考', fontsize=14, fontweight='bold',
                    color=COLORS['primary'], pad=15)
        
        # 移除边框
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        # 数据来源
        ax.text(0.5, -0.15, f"数据来源：{HNW_BEHAVIOR.get('source', '行业研究报告')}", 
               transform=ax.transAxes, fontsize=8, color=COLORS['muted'], style='italic')
        
        plt.tight_layout()
        return self._save_to_buffer(fig)

    # ========== 制式图表24: 保险金信托运作流程图 ==========
    def generate_insurance_trust_flowchart(self) -> io.BytesIO:
        """
        纯制式：保险金信托运作流程图
        展示保险金信托的运作机制
        """
        fig, ax = plt.subplots(figsize=(CHART_WIDTH, 4.5))
        ax.set_xlim(0, 12)
        ax.set_ylim(0, 6)
        ax.axis('off')
        
        # 标题
        ax.text(6, 5.5, '保险金信托运作流程', ha='center', fontsize=14, 
                fontweight='bold', color=COLORS['primary'])
        
        # 四个主体
        entities = [
            {'name': '投保人\n(委托人)', 'x': 1.5, 'y': 3, 'color': COLORS['primary']},
            {'name': '保险公司', 'x': 4.5, 'y': 3, 'color': COLORS['secondary']},
            {'name': '信托公司', 'x': 7.5, 'y': 3, 'color': COLORS['accent']},
            {'name': '受益人', 'x': 10.5, 'y': 3, 'color': COLORS['success']},
        ]
        
        for entity in entities:
            # 绘制圆角矩形
            rect = FancyBboxPatch((entity['x'] - 1, entity['y'] - 0.8), 2, 1.6,
                                  boxstyle="round,pad=0.05,rounding_size=0.15",
                                  facecolor=entity['color'], edgecolor='white',
                                  linewidth=2, alpha=0.9)
            ax.add_patch(rect)
            ax.text(entity['x'], entity['y'], entity['name'], ha='center', va='center',
                   fontsize=10, fontweight='bold', color='white')
        
        # 箭头和标签
        arrows = [
            {'from': 2.5, 'to': 3.5, 'label': '① 投保\n缴纳保费', 'y': 3.8},
            {'from': 5.5, 'to': 6.5, 'label': '② 保险金给付\n指定信托受益', 'y': 3.8},
            {'from': 8.5, 'to': 9.5, 'label': '③ 按约定\n分配财产', 'y': 3.8},
        ]
        
        for arrow in arrows:
            # 箭头
            arr = FancyArrowPatch((arrow['from'], 3), (arrow['to'], 3),
                                  arrowstyle='->', mutation_scale=12,
                                  color=COLORS['gold'], linewidth=2)
            ax.add_patch(arr)
            # 标签
            mid_x = (arrow['from'] + arrow['to']) / 2
            ax.text(mid_x, arrow['y'], arrow['label'], ha='center', va='bottom',
                   fontsize=8, color=COLORS['text'])
        
        # 下方说明
        notes = [
            '• 保单所有权转移至信托后具有资产隔离效力',
            '• 保险金按信托合同约定的规则分配给受益人',
            '• 可设置分期给付、条件给付等灵活条款',
        ]
        for i, note in enumerate(notes):
            ax.text(6, 1.3 - i * 0.35, note, ha='center', fontsize=8, color=COLORS['muted'])
        
        return self._save_to_buffer(fig)

    # ========== 新增图表: 资产配置大饼图 ==========
    def generate_large_asset_pie(self, asset_data: Dict[str, float]) -> io.BytesIO:
        """
        生成资产配置大饼图（环形图样式）
        类似千问报告风格，中心显示总资产，外侧标注类别和占比
        
        Args:
            asset_data: 资产类别及金额字典，如 {"企业股权": 78000, "不动产": 3260, ...}
        """
        fig, ax = plt.subplots(figsize=(8, 8))
        
        # 数据准备
        labels = list(asset_data.keys())
        sizes = list(asset_data.values())
        total = sum(sizes)
        
        if total == 0:
            ax.text(0.5, 0.5, '暂无资产数据', ha='center', va='center', 
                    fontsize=14, transform=ax.transAxes)
            ax.axis('off')
            return self._save_to_buffer(fig)
        
        # 配色方案
        pie_colors = [
            COLORS['primary'],    # 深蓝
            COLORS['secondary'],  # 中蓝
            COLORS['gold'],       # 金色
            COLORS['success'],    # 绿色
            COLORS['accent'],     # 强调蓝
            COLORS['muted'],      # 浅灰
            COLORS['purple'],     # 紫色
        ]
        
        # 绘制环形图（donut chart）
        wedges, texts = ax.pie(
            sizes, 
            labels=None,
            startangle=90,
            colors=pie_colors[:len(sizes)],
            wedgeprops={'width': 0.4, 'edgecolor': 'white', 'linewidth': 2}
        )
        
        # 在扇形外侧添加标签
        for i, (wedge, label, size) in enumerate(zip(wedges, labels, sizes)):
            angle = (wedge.theta2 + wedge.theta1) / 2
            x = 1.25 * np.cos(np.radians(angle))
            y = 1.25 * np.sin(np.radians(angle))
            pct = size / total * 100
            
            # 格式化金额显示
            if size >= 10000:
                amount_str = f'{size/10000:.1f}亿'
            else:
                amount_str = f'{size:.0f}万'
            
            # 水平对齐根据位置调整
            ha = 'left' if x > 0 else 'right'
            
            ax.annotate(
                f'{label}\n{pct:.1f}%\n{amount_str}',
                xy=(np.cos(np.radians(angle)) * 0.75, np.sin(np.radians(angle)) * 0.75),
                xytext=(x * 1.1, y * 1.1),
                ha='center', va='center',
                fontsize=10, fontweight='bold',
                color=COLORS['text'],
                arrowprops=dict(arrowstyle='-', color=COLORS['muted'], lw=0.8)
            )
        
        # 中心文字
        if total >= 10000:
            total_str = f'{total/10000:.2f}亿'
        else:
            total_str = f'{total:.0f}万'
        
        ax.text(0, 0.05, '总资产', ha='center', va='center',
                fontsize=12, color=COLORS['muted'])
        ax.text(0, -0.1, total_str, ha='center', va='center',
                fontsize=20, fontweight='bold', color=COLORS['primary'])
        
        ax.set_title('家庭资产配置结构', fontsize=16, fontweight='bold', 
                     color=COLORS['primary'], pad=20)
        ax.set_aspect('equal')
        
        return self._save_to_buffer(fig)

    # ========== 新增图表: 收入来源饼图 ==========
    def generate_income_source_pie(self, income_data: Dict[str, float]) -> io.BytesIO:
        """
        生成收入来源饼图（环形图样式）
        
        Args:
            income_data: 收入来源及金额字典，如 {"企业分红": 820, "工资薪金": 180, ...}
        """
        fig, ax = plt.subplots(figsize=(8, 8))
        
        # 数据准备
        labels = list(income_data.keys())
        sizes = list(income_data.values())
        total = sum(sizes)
        
        if total == 0:
            ax.text(0.5, 0.5, '暂无收入数据', ha='center', va='center', 
                    fontsize=14, transform=ax.transAxes)
            ax.axis('off')
            return self._save_to_buffer(fig)
        
        # 配色方案（收入相关）
        income_colors = [
            COLORS['primary'],    # 工资/主业
            COLORS['success'],    # 投资收益
            COLORS['gold'],       # 租金/分红
            COLORS['secondary'],  # 其他
            COLORS['accent'],
            COLORS['muted'],
        ]
        
        # 绘制环形图
        wedges, texts = ax.pie(
            sizes, 
            labels=None,
            startangle=90,
            colors=income_colors[:len(sizes)],
            wedgeprops={'width': 0.4, 'edgecolor': 'white', 'linewidth': 2}
        )
        
        # 在扇形外侧添加标签
        for i, (wedge, label, size) in enumerate(zip(wedges, labels, sizes)):
            angle = (wedge.theta2 + wedge.theta1) / 2
            x = 1.25 * np.cos(np.radians(angle))
            y = 1.25 * np.sin(np.radians(angle))
            pct = size / total * 100
            
            ax.annotate(
                f'{label}\n{pct:.1f}%\n{size:.0f}万/年',
                xy=(np.cos(np.radians(angle)) * 0.75, np.sin(np.radians(angle)) * 0.75),
                xytext=(x * 1.1, y * 1.1),
                ha='center', va='center',
                fontsize=10, fontweight='bold',
                color=COLORS['text'],
                arrowprops=dict(arrowstyle='-', color=COLORS['muted'], lw=0.8)
            )
        
        # 中心文字
        ax.text(0, 0.05, '年收入', ha='center', va='center',
                fontsize=12, color=COLORS['muted'])
        ax.text(0, -0.1, f'{total:.0f}万', ha='center', va='center',
                fontsize=20, fontweight='bold', color=COLORS['primary'])
        
        ax.set_title('家庭收入来源结构', fontsize=16, fontweight='bold', 
                     color=COLORS['primary'], pad=20)
        ax.set_aspect('equal')
        
        return self._save_to_buffer(fig)

    # ========== 新增图表: 风险仪表盘 ==========
    def generate_risk_dashboard(self, risk_scores: Dict[str, float]) -> io.BytesIO:
        """
        生成风险仪表盘（4个半圆形指针图）
        
        Args:
            risk_scores: 风险评分字典（0-100分），如 
                {"资产混同风险": 75, "传承风险": 60, "流动性风险": 45, "保障缺口风险": 80}
        """
        # 默认四维风险
        default_risks = {
            "资产混同风险": 50,
            "传承风险": 50,
            "流动性风险": 50,
            "保障缺口风险": 50
        }
        
        # 合并用户数据
        for key, val in risk_scores.items():
            if key in default_risks or len(default_risks) < 4:
                default_risks[key] = val
        
        risk_items = list(default_risks.items())[:4]  # 最多显示4个
        
        fig, axes = plt.subplots(2, 2, figsize=(10, 9))
        fig.suptitle('风险评估仪表盘', fontsize=16, fontweight='bold', 
                     color=COLORS['primary'], y=0.98)
        
        for idx, (risk_name, score) in enumerate(risk_items):
            ax = axes[idx // 2, idx % 2]
            ax.set_xlim(-1.5, 1.5)
            ax.set_ylim(-0.3, 1.3)
            ax.set_aspect('equal')
            ax.axis('off')
            
            # 绘制半圆背景（绿-黄-红三段）
            # 低风险区（0-30）：绿色
            theta1 = np.linspace(150, 180, 50) * np.pi / 180
            for t in theta1:
                ax.plot([0, np.cos(t)], [0, np.sin(t)], color=COLORS['success'], alpha=0.15, lw=15)
            
            # 中风险区（30-70）：黄色
            theta2 = np.linspace(90, 150, 50) * np.pi / 180
            for t in theta2:
                ax.plot([0, np.cos(t)], [0, np.sin(t)], color=COLORS['gold'], alpha=0.15, lw=15)
            
            # 高风险区（70-100）：红色
            theta3 = np.linspace(0, 90, 50) * np.pi / 180
            for t in theta3:
                ax.plot([0, np.cos(t)], [0, np.sin(t)], color=COLORS['warning'], alpha=0.15, lw=15)
            
            # 绘制刻度圆弧
            arc_theta = np.linspace(0, np.pi, 100)
            ax.plot(np.cos(arc_theta), np.sin(arc_theta), color=COLORS['muted'], lw=2)
            
            # 绘制指针
            # 分数0对应180度，分数100对应0度
            pointer_angle = np.pi * (1 - score / 100)
            pointer_len = 0.7
            ax.plot([0, pointer_len * np.cos(pointer_angle)], 
                    [0, pointer_len * np.sin(pointer_angle)], 
                    color=COLORS['text'], linewidth=3, solid_capstyle='round')
            # 指针圆心
            ax.plot(0, 0, 'o', color=COLORS['primary'], markersize=10)
            
            # 刻度标签
            ax.text(-1.1, 0, '0', ha='center', va='center', fontsize=9, color=COLORS['muted'])
            ax.text(0, 1.05, '50', ha='center', va='center', fontsize=9, color=COLORS['muted'])
            ax.text(1.1, 0, '100', ha='center', va='center', fontsize=9, color=COLORS['muted'])
            
            # 风险名称
            ax.text(0, 1.25, risk_name, ha='center', va='center', 
                    fontsize=12, fontweight='bold', color=COLORS['primary'])
            
            # 分数显示
            score_color = COLORS['success'] if score < 30 else (COLORS['gold'] if score < 70 else COLORS['warning'])
            ax.text(0, -0.15, f'{score:.0f}分', ha='center', va='center', 
                    fontsize=14, fontweight='bold', color=score_color)
            
            # 风险等级标签
            if score < 30:
                level = '低风险'
                level_color = COLORS['success']
            elif score < 70:
                level = '中风险'
                level_color = COLORS['gold']
            else:
                level = '高风险'
                level_color = COLORS['warning']
            
            ax.text(0, -0.35, level, ha='center', va='center', 
                    fontsize=10, color=level_color)
        
        plt.tight_layout(rect=[0, 0, 1, 0.95])
        return self._save_to_buffer(fig)
