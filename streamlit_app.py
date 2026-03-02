"""
保险KYC客户分析系统 - Streamlit主应用
"""

import os
import sys
import json
import asyncio
import streamlit as st
from pathlib import Path

# 确保项目根目录在Python路径中
sys.path.insert(0, str(Path(__file__).parent))

from modules.tongyi_client import TongyiClient
from modules.kyc_analyzer import KYCAnalyzer
from modules.asr_service import ASRService
from modules.risk_predictor import RiskPredictor


# ============================================================
# 页面配置
# ============================================================
st.set_page_config(
    page_title="保险KYC客户分析系统",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# 自定义样式
# ============================================================
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0 0.5rem 0;
    }
    .main-header h1 {
        color: #003366;
        font-size: 2rem;
        margin-bottom: 0.2rem;
    }
    .main-header p {
        color: #666;
        font-size: 1rem;
    }
    .stage-card {
        background: #f8f9fa;
        border-left: 4px solid #003366;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 8px 8px 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #003366, #004080);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
    }
    .cost-info {
        background: #f0f7ff;
        padding: 0.5rem 1rem;
        border-radius: 4px;
        font-size: 0.85rem;
        color: #555;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #003366;
        border-bottom-color: #003366;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 初始化 Session State
# ============================================================
def init_session_state():
    defaults = {
        "transcribed_text": "",
        "input_text": "",
        "stage1_result": None,
        "stage2_result": None,
        "stage3_result": None,
        "risk_data": None,
        "current_stage": 0,
        "analysis_complete": False,
        "cost_info": None,
        "asr_duration": 0,
        "report_bytes": None,
        "agent_info": None,  # 代理人信息
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session_state()


# ============================================================
# 辅助函数
# ============================================================
def safe_get(d, *keys, default="未提及"):
    """安全地从嵌套dict中取值"""
    current = d
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key)
        else:
            return default
        if current is None:
            return default
    return current


def format_value(val, suffix=""):
    """格式化显示值"""
    if val is None or val == "null" or val == "":
        return "未提及"
    return f"{val}{suffix}"


def run_async(coro):
    """在Streamlit中运行async函数"""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


def save_feedback(feedback_data: dict):
    """保存反馈数据到本地JSON文件"""
    import json
    from pathlib import Path
    from datetime import datetime
    
    feedback_dir = Path(__file__).parent / "feedback_data"
    feedback_dir.mkdir(exist_ok=True)
    
    date_str = datetime.now().strftime("%Y%m%d")
    feedback_file = feedback_dir / f"feedback_{date_str}.json"
    
    existing_data = []
    if feedback_file.exists():
        try:
            with open(feedback_file, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
        except:
            existing_data = []
    
    existing_data.append(feedback_data)
    
    with open(feedback_file, "w", encoding="utf-8") as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=2)


def render_feedback_form():
    """渲染测试反馈表单"""
    st.markdown("感谢您参与测试！您的反馈对我们非常重要。")
    
    with st.form("feedback_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            tester_name = st.text_input("您的姓名/昵称（可选）", placeholder="方便我们联系您")
        with col2:
            tester_role = st.selectbox(
                "您的角色",
                ["保险代理人", "理财顾问", "银行客户经理", "保险公司内勤", "其他"]
            )
        
        st.markdown("---")
        st.markdown("**功能体验评分**（1-5分，5分最高）")
        col_r1, col_r2 = st.columns(2)
        with col_r1:
            score_ease = st.slider("易用性", 1, 5, 3, help="操作是否简单直观")
            score_speed = st.slider("响应速度", 1, 5, 3, help="分析和生成报告的速度")
        with col_r2:
            score_quality = st.slider("报告质量", 1, 5, 3, help="生成报告的专业度和实用性")
            score_overall = st.slider("整体满意度", 1, 5, 3, help="综合使用体验")
        
        st.markdown("---")
        most_useful = st.text_area("您认为最有价值的功能是什么？", placeholder="例如：三阶段分析、风险图表、报告模板...", height=80)
        needs_improvement = st.text_area("您认为最需要改进的地方是什么？", placeholder="功能、界面、速度、报告内容等任何方面...", height=80)
        feature_request = st.text_area("您希望增加哪些功能？", placeholder="例如：客户管理、历史记录、团队协作...", height=80)
        other_feedback = st.text_area("其他建议或反馈", placeholder="任何您想告诉我们的...", height=80)
        
        submitted = st.form_submit_button("📤 提交反馈", use_container_width=True, type="primary")
        
        if submitted:
            feedback_data = {
                "timestamp": __import__("datetime").datetime.now().isoformat(),
                "tester_name": tester_name,
                "tester_role": tester_role,
                "scores": {
                    "ease_of_use": score_ease,
                    "speed": score_speed,
                    "report_quality": score_quality,
                    "overall": score_overall
                },
                "most_useful": most_useful,
                "needs_improvement": needs_improvement,
                "feature_request": feature_request,
                "other_feedback": other_feedback
            }
            save_feedback(feedback_data)
            st.success("🎉 感谢您的反馈！您的意见将帮助我们做得更好。")
            st.balloons()


# ============================================================
# 页面头部
# ============================================================
st.markdown("""
<div class="main-header">
    <h1>🏥 保险KYC客户分析系统</h1>
    <p>家庭财务医生的专业诊断工具 | 语音/文字 → 智能分析 → 专业报告</p>
</div>
""", unsafe_allow_html=True)

st.divider()

# ============================================================
# Step 1: 输入区
# ============================================================
if not st.session_state.analysis_complete:
    st.subheader("📝 第一步：输入客户信息")

    # 客户基本信息（可选）
    with st.expander("客户基本信息（选填，辅助智能分析）", expanded=False):
        col1, col2, col3 = st.columns(3)
        with col1:
            client_name = st.text_input("客户姓名", key="client_name")
        with col2:
            client_age = st.text_input("年龄", key="client_age")
        with col3:
            client_occupation = st.text_input("职业", key="client_occupation")

    # 代理人执业证信息（将显示在报告封面）
    with st.expander("代理人信息（选填，显示在报告封面）", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            agent_name = st.text_input("代理人姓名", key="agent_name", 
                                       placeholder="您的姓名")
            agent_cert_no = st.text_input("执业证号", key="agent_cert_no",
                                          placeholder="如：00123456ABC")
            agent_org = st.text_input("所属机构", key="agent_org",
                                      placeholder="您所在的保险公司/机构")
        with col2:
            agent_phone = st.text_input("联系电话", key="agent_phone",
                                        placeholder="选填")
            agent_email = st.text_input("电子邮箱", key="agent_email",
                                        placeholder="选填")

    # 家庭成员详细描述（选填，AI自动提取）
    with st.expander("家庭成员详细描述（选填，AI自动提取关键信息）", expanded=False):
        st.markdown("""
        **请自然描述家庭成员情况，可包括：**
        - 每位成员的基本信息（年龄、职业、性格特点等）
        - 您对每位成员的期望和规划
        - 已为成员做的或计划做的财务安排
        """)
        family_desc = st.text_area(
            "家庭成员描述",
            height=180,
            placeholder="例如：我妻子38岁，全职太太，性格温和，理财比较保守。我希望给她配置一份终身寿险...\n\n大儿子10岁，性格活泼，对科技感兴趣。计划高中送他去美国读书...",
            key="family_desc"
        )
        
        st.markdown("**家庭资产负债概览（快速输入）**")
        col1, col2 = st.columns(2)
        with col1:
            re_total = st.number_input("房产总值（万元）", min_value=0, step=50, 
                                       key="re_total", help="所有房产市值总和")
            fin_total = st.number_input("金融资产（万元）", min_value=0, step=10,
                                        key="fin_total", help="存款+投资+基金等")
        with col2:
            liab_total = st.number_input("负债总额（万元）", min_value=0, step=10,
                                         key="liab_total", help="房贷+车贷+其他贷款")
            net_worth = st.number_input("净资产估算（万元）", min_value=0, step=50,
                                        key="net_worth", help="总资产-总负债")

    # 输入方式选择
    input_tab1, input_tab2 = st.tabs(["🎤 上传语音录音", "📋 粘贴文字记录"])

    with input_tab1:
        uploaded_file = st.file_uploader(
            "上传客户会议录音",
            type=["wav", "mp3", "m4a", "ogg", "flac", "aac"],
            help="支持格式: wav, mp3, m4a, ogg, flac, aac",
        )
        if uploaded_file:
            st.audio(uploaded_file)
            if st.button("🔄 开始转写", key="btn_transcribe"):
                with st.spinner("正在转写语音...（可能需要1-2分钟）"):
                    try:
                        asr = ASRService()
                        result = asr.transcribe_uploaded_file(uploaded_file)
                        st.session_state.transcribed_text = result["text"]
                        st.session_state.asr_duration = result["duration_seconds"]
                        st.success(f"转写完成！识别时长: {result['duration_seconds']:.0f}秒")
                    except Exception as e:
                        st.error(f"语音转写失败: {e}")

        if st.session_state.transcribed_text:
            st.text_area(
                "转写结果（可编辑修正）",
                value=st.session_state.transcribed_text,
                height=200,
                key="transcribe_edit",
                on_change=lambda: setattr(
                    st.session_state, "transcribed_text",
                    st.session_state.transcribe_edit
                ),
            )

    with input_tab2:
        text_input = st.text_area(
            "粘贴客户会议记录",
            height=300,
            placeholder="将代理人的文字笔记或整理后的会议记录粘贴在这里...\n\n例如：\n客户张先生，42岁，某科技公司副总裁，年薪约80万。已婚，妻子全职太太。有一个儿子12岁，准备将来送出国读书。家里有两套房，一套自住市值约500万（无贷款），一套投资房市值300万（月供8000元）。目前只有公司团险，没有个人商业保险。客户比较担心自己万一生大病，家庭收入就断了...",
            key="text_input_area",
        )

    # 获取最终文本
    final_text = st.session_state.transcribed_text or text_input

    # 开始分析按钮
    st.divider()
    col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
    with col_btn2:
        analyze_disabled = not final_text or len(final_text.strip()) < 20
        if st.button(
            "🚀 开始智能分析",
            use_container_width=True,
            disabled=analyze_disabled,
            type="primary",
        ):
            # 构建客户基本信息
            client_info = {}
            if st.session_state.get("client_name"):
                client_info["name"] = st.session_state.client_name
            if st.session_state.get("client_age"):
                client_info["age"] = st.session_state.client_age
            if st.session_state.get("client_occupation"):
                client_info["occupation"] = st.session_state.client_occupation
            
            # 家庭成员描述（传递给Stage1提取）
            if st.session_state.get("family_desc"):
                client_info["family_description"] = st.session_state.family_desc
            
            # 简化版资产负债表
            if st.session_state.get("re_total") or st.session_state.get("fin_total"):
                client_info["asset_summary"] = {
                    "real_estate": st.session_state.get("re_total", 0),
                    "financial": st.session_state.get("fin_total", 0),
                    "liabilities": st.session_state.get("liab_total", 0),
                    "net_worth": st.session_state.get("net_worth", 0),
                }

            # 构建代理人信息
            agent_info = None
            if st.session_state.get("agent_name"):
                agent_info = {
                    "name": st.session_state.agent_name,
                    "cert_no": st.session_state.get("agent_cert_no", ""),
                    "org": st.session_state.get("agent_org", ""),
                    "phone": st.session_state.get("agent_phone", ""),
                    "email": st.session_state.get("agent_email", ""),
                }
            st.session_state.agent_info = agent_info

            # 执行三阶段分析
            progress_bar = st.progress(0)
            status_text = st.empty()

            try:
                analyzer = KYCAnalyzer()

                # Stage 1
                status_text.text("🔍 Stage 1/3: 正在提取客户画像...")
                progress_bar.progress(10)
                stage1 = run_async(analyzer.run_stage1(final_text, client_info or None))
                st.session_state.stage1_result = stage1
                progress_bar.progress(33)

                # Stage 2
                status_text.text("📊 Stage 2/3: 正在进行风险缺口分析...")
                stage2 = run_async(analyzer.run_stage2(stage1))
                st.session_state.stage2_result = stage2
                progress_bar.progress(66)

                # Stage 3
                status_text.text("💡 Stage 3/3: 正在生成策略建议...")
                stage3 = run_async(analyzer.run_stage3(stage1, stage2))
                st.session_state.stage3_result = stage3
                progress_bar.progress(90)

                # 风险预测计算
                status_text.text("📊 正在计算风险情景...")
                risk_predictor = RiskPredictor()
                risk_data = risk_predictor.predict_all_scenarios(stage1, stage2)
                st.session_state.risk_data = risk_data
                progress_bar.progress(100)

                st.session_state.cost_info = analyzer.get_cost_estimate()
                st.session_state.analysis_complete = True
                st.session_state.input_text = final_text
                status_text.text("✅ 分析完成！")
                st.rerun()

            except Exception as e:
                progress_bar.empty()
                status_text.empty()
                st.error(f"分析过程出错: {e}")

    if analyze_disabled and final_text and len(final_text.strip()) < 20:
        st.caption("请输入至少20个字的客户信息")


# ============================================================
# Step 2: 结果展示
# ============================================================
if st.session_state.analysis_complete:
    # 重新分析按钮
    col_reset1, col_reset2 = st.columns([6, 1])
    with col_reset2:
        if st.button("🔄 重新分析"):
            for key in ["stage1_result", "stage2_result", "stage3_result", "risk_data",
                        "analysis_complete", "cost_info", "report_bytes",
                        "transcribed_text", "asr_duration"]:
                if "result" in key or key in ("cost_info", "report_bytes", "risk_data"):
                    st.session_state[key] = None
                elif key == "asr_duration":
                    st.session_state[key] = 0
                elif key == "transcribed_text":
                    st.session_state[key] = ""
                else:
                    st.session_state[key] = False
            st.rerun()

    # 成本信息
    if st.session_state.cost_info:
        cost = st.session_state.cost_info
        asr_cost = st.session_state.asr_duration * 0.00008
        total = cost["total_cost"] + asr_cost
        st.markdown(
            f'<div class="cost-info">💰 本次分析成本: 智能分析 ¥{cost["total_cost"]:.4f}'
            f'（{cost["total_tokens"]}tokens）'
            f'{f" + 语音转写 ¥{asr_cost:.4f}（{st.session_state.asr_duration:.0f}秒）" if st.session_state.asr_duration > 0 else ""}'
            f' = 合计 ¥{total:.4f}</div>',
            unsafe_allow_html=True,
        )

    st.divider()

    # 四个Tab展示结果 -> 五个Tab
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "👤 客户画像与需求诊断",
        "📊 风险分析与缺口测算",
        "⚠️ 风险预警与情景分析",
        "🏛️ 信托与传承规划",
        "💡 改善建议与行动方案",
    ])

    # ------ Tab 1: 客户画像 ------
    with tab1:
        s1 = st.session_state.stage1_result
        if s1:
            # 客户基本信息
            st.markdown("#### 客户基本信息")
            profile = safe_get(s1, "client_profile", default={})
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("姓名", format_value(safe_get(profile, "name")))
                st.metric("年龄", format_value(safe_get(profile, "age"), "岁"))
            with col2:
                st.metric("职业", format_value(safe_get(profile, "occupation")))
                st.metric("性别", format_value(safe_get(profile, "gender")))
            with col3:
                st.metric("企业类型", format_value(safe_get(profile, "company_type")))
                st.metric("是否企业主", "是" if safe_get(profile, "is_business_owner") is True else ("否" if safe_get(profile, "is_business_owner") is False else "未提及"))

            st.divider()

            # 家庭结构
            st.markdown("#### 家庭结构")
            family = safe_get(s1, "family_structure", default={})
            st.write(f"**婚姻状况**: {format_value(safe_get(family, 'marital_status'))}")

            spouse = safe_get(family, "spouse", default={})
            if isinstance(spouse, dict) and any(v for v in spouse.values() if v and v != "null"):
                st.write(f"**配偶**: 年龄 {format_value(safe_get(spouse, 'age'))}，职业 {format_value(safe_get(spouse, 'occupation'))}，收入 {format_value(safe_get(spouse, 'income'))}")

            children = safe_get(family, "children", default=[])
            if isinstance(children, list) and children:
                st.write("**子女**:")
                for i, child in enumerate(children, 1):
                    if isinstance(child, dict):
                        st.write(f"  - 第{i}个孩子: 年龄 {format_value(safe_get(child, 'age'))}，教育阶段 {format_value(safe_get(child, 'education_stage'))}，教育规划 {format_value(safe_get(child, 'education_plan'))}")
            else:
                st.write("**子女**: 无/未提及")

            parents = safe_get(family, "parents", default={})
            if isinstance(parents, dict):
                st.write(f"**父母赡养**: {'需要' if safe_get(parents, 'need_support') is True else ('不需要' if safe_get(parents, 'need_support') is False else '未提及')}，健康状况 {format_value(safe_get(parents, 'health_status'))}")

            st.divider()

            # 收入与资产
            st.markdown("#### 收入状况")
            income = safe_get(s1, "income_sources", default={})
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**主要收入**: {format_value(safe_get(income, 'primary_income'))}")
                st.write(f"**其他收入**: {format_value(safe_get(income, 'secondary_income'))}")
            with col2:
                annual = safe_get(income, "annual_income_estimate")
                st.metric("年收入估算", f"{annual}万元" if annual and annual != "未提及" else "未提及")
                st.write(f"**稳定性**: {format_value(safe_get(income, 'income_stability'))}")

            st.markdown("#### 资产负债")
            assets = safe_get(s1, "assets_liabilities", default={})

            # 房产
            real_estate = safe_get(assets, "real_estate", default=[])
            if isinstance(real_estate, list) and real_estate:
                st.write("**房产**:")
                for i, prop in enumerate(real_estate, 1):
                    if isinstance(prop, dict):
                        mortgage = "有贷款" if safe_get(prop, "has_mortgage") is True else ("无贷款" if safe_get(prop, "has_mortgage") is False else "贷款情况未知")
                        st.write(f"  - {safe_get(prop, 'type', default='房产')}{i}: 估值 {format_value(safe_get(prop, 'estimated_value'), '万')}，{mortgage}")

            fin = safe_get(assets, "financial_assets", default={})
            if isinstance(fin, dict):
                st.write(f"**存款**: {format_value(safe_get(fin, 'savings'))}")
                st.write(f"**投资**: {format_value(safe_get(fin, 'investments'))}")
                st.write(f"**现有保险**: {format_value(safe_get(fin, 'existing_insurance'))}")

            liab = safe_get(assets, "liabilities", default={})
            if isinstance(liab, dict):
                st.write(f"**房贷**: {format_value(safe_get(liab, 'mortgage_total'))}")
                st.write(f"**其他负债**: {format_value(safe_get(liab, 'other_debts'))}")

            net = safe_get(assets, "net_worth_estimate")
            if net and net != "未提及":
                st.metric("净资产估算", f"{net}万元")

            st.divider()

            # 风险偏好
            st.markdown("#### 风险偏好")
            risk_pref = safe_get(s1, "risk_preference", default={})
            st.write(f"**投资态度**: {format_value(safe_get(risk_pref, 'investment_attitude'))}")
            st.write(f"**保险认知**: {format_value(safe_get(risk_pref, 'insurance_awareness'))}")
            evidence = safe_get(risk_pref, "evidence")
            if evidence and evidence != "未提及":
                st.info(f"判断依据: {evidence}")

            # 核心关切
            st.markdown("#### 核心关切")
            concerns = safe_get(s1, "core_concerns", default=[])
            if isinstance(concerns, list):
                for c in concerns:
                    if isinstance(c, dict):
                        urgency_color = {"高": "🔴", "中": "🟡", "低": "🟢"}.get(safe_get(c, "urgency", default="中"), "⚪")
                        source_tag = "📌" if safe_get(c, "source") == "明确提及" else "🔍"
                        st.write(f"{urgency_color} {source_tag} **{safe_get(c, 'concern')}** ({safe_get(c, 'type')}) — 紧迫度: {safe_get(c, 'urgency')}")

            st.divider()

            # 高净值指标（条件展示）
            wealth_ind = safe_get(s1, "wealth_indicators", default={})
            succession_ind = safe_get(s1, "succession_indicators", default={})
            risk_sig = safe_get(s1, "risk_signals", default={})
            
            has_hnw_data = (isinstance(wealth_ind, dict) and wealth_ind.get("asset_scale_tier")) or \
                           (isinstance(succession_ind, dict) and succession_ind.get("inheritance_concern_level"))
            
            if has_hnw_data:
                st.markdown("#### 🏦 高净值专属指标")
                
                if isinstance(wealth_ind, dict) and any(v for v in wealth_ind.values() if v and v not in ("null", "未提及", None)):
                    st.write("**财富指标**")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        tier = safe_get(wealth_ind, "asset_scale_tier", default="未评估")
                        st.metric("资产规模层级", tier)
                    with col2:
                        cross = "是" if wealth_ind.get("cross_border_assets") is True else ("否" if wealth_ind.get("cross_border_assets") is False else "未提及")
                        st.metric("跨境资产", cross)
                    with col3:
                        guarantee = "是" if wealth_ind.get("personal_guarantee") is True else ("否" if wealth_ind.get("personal_guarantee") is False else "未提及")
                        st.metric("个人担保", guarantee)
                
                if isinstance(succession_ind, dict) and any(v for v in succession_ind.values() if v and v not in ("null", "未提及", None)):
                    st.write("**传承指标**")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        concern = safe_get(succession_ind, "inheritance_concern_level", default="未评估")
                        st.metric("传承关注度", concern)
                    with col2:
                        has_will = "有" if succession_ind.get("has_will") is True else ("无" if succession_ind.get("has_will") is False else "未提及")
                        st.metric("遗嘱", has_will)
                    with col3:
                        trust_aware = safe_get(succession_ind, "trust_awareness", default="未评估")
                        st.metric("信托认知", trust_aware)
                
                if isinstance(risk_sig, dict) and any(v for v in risk_sig.values() if v and v not in ("null", "未提及", None)):
                    st.write("**风险信号**")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        mixing = safe_get(risk_sig, "asset_mixing", default="未评估")
                        color = "🔴" if mixing == "有" else "🟢"
                        st.write(f"资产混同：{color} {mixing}")
                    with col2:
                        key_person = safe_get(risk_sig, "key_person_risk", default="未评估")
                        kp_color = {"高": "🔴", "中": "🟡", "低": "🟢"}.get(key_person, "⚪")
                        st.write(f"关键人风险：{kp_color} {key_person}")
                    with col3:
                        marriage = safe_get(risk_sig, "marriage_stability", default="未评估")
                        st.write(f"婚姻稳定性：{marriage}")

            # 备注
            notes = safe_get(s1, "extraction_notes")
            if notes and notes != "未提及":
                st.caption(f"📝 提取备注: {notes}")

    # ------ Tab 2: 风险缺口 ------
    with tab2:
        s2 = st.session_state.stage2_result
        if s2:
            # 分析基础
            basis = safe_get(s2, "analysis_basis", default={})
            st.markdown("#### 分析基础")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("年收入", f"{safe_get(basis, 'annual_income')}万元")
            with col2:
                st.metric("年支出", f"{safe_get(basis, 'annual_expense')}万元")
            with col3:
                st.metric("总负债", f"{safe_get(basis, 'total_liabilities')}万元")

            completeness = safe_get(basis, "data_completeness", default="一般")
            st.write(f"**数据完整度**: {completeness}")

            assumptions = safe_get(basis, "assumptions", default=[])
            if isinstance(assumptions, list) and assumptions:
                with st.expander("查看分析假设条件"):
                    for a in assumptions:
                        st.write(f"- {a}")

            st.divider()

            # 四大缺口
            gaps = [
                ("life_insurance_gap", "🛡️ 寿险保障缺口"),
                ("critical_illness_gap", "🏥 重疾险保障缺口"),
                ("education_fund_gap", "🎓 教育金缺口"),
                ("retirement_fund_gap", "🏖️ 养老金缺口"),
            ]

            for gap_key, gap_title in gaps:
                gap_data = safe_get(s2, gap_key, default={})
                if not isinstance(gap_data, dict):
                    continue

                # 教育金特殊处理
                if gap_key == "education_fund_gap":
                    applicable = safe_get(gap_data, "applicable", default=False)
                    if applicable is False or applicable == "false":
                        st.markdown(f"#### {gap_title}")
                        st.write("不适用（无子女或子女已成年）")
                        st.divider()
                        continue

                st.markdown(f"#### {gap_title}")

                if gap_key == "education_fund_gap":
                    children_plans = safe_get(gap_data, "children_plans", default=[])
                    if isinstance(children_plans, list):
                        for cp in children_plans:
                            if isinstance(cp, dict):
                                st.write(f"- {safe_get(cp, 'child_desc')}: 预估费用 {format_value(safe_get(cp, 'estimated_total_cost'), '万')}，缺口 {format_value(safe_get(cp, 'gap'), '万')}，每年需储蓄 {format_value(safe_get(cp, 'annual_saving_needed'), '万')}")
                    total_gap = safe_get(gap_data, "total_gap")
                    if total_gap and total_gap != "未提及":
                        st.metric("教育金总缺口", f"{total_gap}万元")
                else:
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("现有保额", f"{safe_get(gap_data, 'current_coverage', default=0)}万元")
                    with col2:
                        st.metric("建议保额", f"{safe_get(gap_data, 'recommended_coverage', default=0)}万元")
                    with col3:
                        gap_val = safe_get(gap_data, "gap", default=0)
                        st.metric("缺口", f"{gap_val}万元", delta=f"-{gap_val}万" if gap_val and gap_val != 0 else None, delta_color="inverse")

                # 计算逻辑
                calc = safe_get(gap_data, "calculation", default={})
                if isinstance(calc, dict) and calc:
                    formula = safe_get(calc, "formula", default="")
                    if formula and formula != "未提及":
                        with st.expander("查看计算逻辑"):
                            st.write(formula)

                urgency = safe_get(gap_data, "urgency", default="中")
                note = safe_get(gap_data, "note")
                urgency_badge = {"高": "🔴 高", "中": "🟡 中", "低": "🟢 低"}.get(urgency, urgency)
                st.write(f"**紧迫度**: {urgency_badge}")
                if note and note != "未提及":
                    st.caption(note)

                st.divider()

            # 额外风险
            additional = safe_get(s2, "additional_risks", default=[])
            if isinstance(additional, list) and additional:
                applicable_risks = [r for r in additional if isinstance(r, dict) and safe_get(r, "applicable") is True]
                if applicable_risks:
                    st.markdown("#### ⚠️ 其他风险提示")
                    for r in applicable_risks:
                        severity_badge = {"高": "🔴", "中": "🟡", "低": "🟢"}.get(safe_get(r, "severity", default="中"), "⚪")
                        st.write(f"{severity_badge} **{safe_get(r, 'risk_type')}**: {safe_get(r, 'description')}")

            # 风险优先级
            ranking = safe_get(s2, "risk_priority_ranking", default=[])
            if isinstance(ranking, list) and ranking:
                st.markdown("#### 📋 风险优先级排序")
                for r in ranking:
                    if isinstance(r, dict):
                        st.write(f"**{safe_get(r, 'rank')}. {safe_get(r, 'risk_name')}** — {safe_get(r, 'reason')}")

            # 保费预算
            budget = safe_get(s2, "annual_premium_budget", default={})
            if isinstance(budget, dict):
                bmin = safe_get(budget, "suggested_range_min")
                bmax = safe_get(budget, "suggested_range_max")
                if bmin and bmax:
                    st.info(f"💰 建议年保费预算: {bmin}~{bmax}万元 | {safe_get(budget, 'basis', default='')}")

    # ------ Tab 3: 风险预警 ------
    with tab3:
        risk_data = st.session_state.risk_data
        if risk_data:
            # 健康度评分
            st.markdown("#### 🏥 家族财富健康度评估")
            health_scores = risk_data.get('health_scores', {})
            if health_scores:
                cols = st.columns(len(health_scores))
                total_score = 0
                for i, (dim, score) in enumerate(health_scores.items()):
                    with cols[i]:
                        st.metric(dim, f"{score:.1f}/5")
                    total_score += score
                
                st.progress(total_score / (len(health_scores) * 5))
                st.write(f"**综合评分：{total_score:.1f} / {len(health_scores) * 5} 分**")
            
            st.divider()
            
            # 风险情景分析
            st.markdown("#### ⚠️ 风险情景分析")
            st.caption("以下情景分析帮助您理解潜在风险的影响程度，以便更好地进行财务规划")
            
            # 情景1：身故
            scenario_death = risk_data.get('scenario_death', {})
            if scenario_death:
                with st.expander("🔴 情景一：家庭经济支柱意外身故", expanded=True):
                    st.write(scenario_death.get('scenario_description', ''))
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("月收入缺口", f"{scenario_death.get('monthly_income_loss', 0):.1f}万")
                    with col2:
                        sustainability = scenario_death.get('family_financial_sustainability', 0)
                        st.metric("可支撑时间", f"{sustainability}个月" if sustainability < 999 else "充足")
                    with col3:
                        st.metric("生活水平影响", f"下降{scenario_death.get('living_standard_decline', 0)}%")
                    
                    expense_impacts = scenario_death.get('expense_impacts', {})
                    if expense_impacts:
                        st.write("**各项支出受影响程度：**")
                        for area, impact in expense_impacts.items():
                            st.write(f"- {area}：{impact}")
            
            # 情景2：重疾
            scenario_illness = risk_data.get('scenario_critical_illness', {})
            if scenario_illness:
                with st.expander("🟠 情景二：主要收入者罹患重大疾病", expanded=True):
                    st.write(scenario_illness.get('scenario_description', ''))
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("治疗费用估算", f"{scenario_illness.get('treatment_cost_estimate', 0):.0f}万")
                    with col2:
                        st.metric("康复期收入损失", f"{scenario_illness.get('income_loss_during_recovery', 0):.0f}万")
                    with col3:
                        st.metric("储蓄可支撑", f"{scenario_illness.get('savings_depletion_months', 0):.0f}个月")
                    
                    debt_risk = scenario_illness.get('debt_risk_assessment', '')
                    if debt_risk:
                        risk_level = scenario_illness.get('debt_risk_level', '中')
                        risk_color = {'高': 'red', '中': 'orange', '低': 'green'}.get(risk_level, 'gray')
                        st.markdown(f"**债务风险评估：** :{risk_color}[{debt_risk}]")
            
            # 情景3：不改善
            scenario_no_action = risk_data.get('scenario_no_action', {})
            if scenario_no_action:
                with st.expander("🟡 情景三：不采取改善措施的10年后预测", expanded=True):
                    st.write(scenario_no_action.get('scenario_description', ''))
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        current_gap = scenario_no_action.get('current_total_gap', 0)
                        projected_gap = scenario_no_action.get('projected_total_gap', 0)
                        expansion_rate = scenario_no_action.get('gap_expansion_rate', 0)
                        st.metric("当前总缺口", f"{current_gap:.0f}万")
                        st.metric("10年后预计缺口", f"{projected_gap:.0f}万", delta=f"+{expansion_rate:.0f}%", delta_color="inverse")
                    with col2:
                        st.write(f"**退休生活水平：** {scenario_no_action.get('retirement_living_standard', '待评估')}")
                        st.write(f"**子女教育影响：** {scenario_no_action.get('children_education_compromise', '待评估')}")
                    
                    # 缺口扩大明细
                    gap_expansion = scenario_no_action.get('gap_expansion_10years', {})
                    if gap_expansion:
                        st.write("**各项缺口10年后预测：**")
                        for gap_type, value in gap_expansion.items():
                            st.write(f"- {gap_type}：{value:.0f}万元")

            # 情景4：企业债务危机（高净值企业主专属）
            scenario_enterprise = risk_data.get('scenario_enterprise_crisis', {})
            if scenario_enterprise and scenario_enterprise.get('applicable'):
                with st.expander("🔴 情景四：企业债务危机与资产追索", expanded=True):
                    st.write(scenario_enterprise.get('scenario_description', ''))
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("风险资产", f"{scenario_enterprise.get('asset_at_risk', 0):.0f}万")
                    with col2:
                        st.metric("企业债务暴露", f"{scenario_enterprise.get('enterprise_debt_exposure', 0):.0f}万")
                    with col3:
                        st.metric("保护状态", scenario_enterprise.get('protection_status', '无'))
                    
                    key_risks = scenario_enterprise.get('key_risks', [])
                    if key_risks:
                        st.write("**关键风险点：**")
                        for kr in key_risks:
                            st.write(f"- 🔴 {kr}")
                    
                    recommendations = scenario_enterprise.get('recommendations', [])
                    if recommendations:
                        st.write("**紧急建议：**")
                        for rec in recommendations:
                            st.write(f"- ✅ {rec}")

            # 情景5：传承失败（高净值家庭专属）
            scenario_inheritance = risk_data.get('scenario_inheritance_failure', {})
            if scenario_inheritance and scenario_inheritance.get('applicable'):
                with st.expander("🟠 情景五：财富传承失败与家族纠纷", expanded=True):
                    st.write(scenario_inheritance.get('scenario_description', ''))
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("风险财富", f"{scenario_inheritance.get('wealth_at_risk', 0):.0f}万")
                    with col2:
                        st.metric("传承成熟度", f"{scenario_inheritance.get('inheritance_planning_maturity', 0):.0f}/5分")
                    with col3:
                        st.metric("婚姻财产风险", f"{scenario_inheritance.get('marriage_property_risk_score', 0):.0f}/10分")
                    
                    triggers = scenario_inheritance.get('trigger_events', [])
                    if triggers:
                        st.write("**风险触发事件：**")
                        for t in triggers:
                            st.write(f"- ⚠️ {t}")
                    
                    gaps = scenario_inheritance.get('prevention_gaps', [])
                    if gaps:
                        st.write("**防护缺口：**")
                        for g in gaps:
                            st.write(f"- 🔴 {g}")
            
            st.divider()
            
            # 现金流预测
            st.markdown("#### 📈 现金流压力测试")
            cashflow = risk_data.get('cashflow_projection', {})
            if cashflow:
                years = cashflow.get('years', [])
                normal_flow = cashflow.get('normal_flow', [])
                stress_flow = cashflow.get('stress_flow', [])
                
                if years and normal_flow and stress_flow:
                    import pandas as pd
                    df = pd.DataFrame({
                        '年份': years,
                        '正常情况': normal_flow,
                        '风险情况': stress_flow,
                    })
                    st.line_chart(df.set_index('年份'))
                    st.caption("图表展示正常情况与风险发生后的年度现金流对比（单位：万元）")
        else:
            st.info("风险预测数据正在计算中，请稍候...")

    # ------ Tab 4: 信托与传承规划（新增高净值专属） ------
    with tab4:
        s3 = st.session_state.stage3_result
        s2 = st.session_state.stage2_result
        if s3:
            # 信托规划
            trust = safe_get(s3, "trust_planning", default={})
            if isinstance(trust, dict) and trust.get("applicable") is True:
                st.markdown("#### 🏛️ 信托规划方案")
                
                overall = safe_get(trust, "overall_strategy")
                if overall and overall != "未提及":
                    st.markdown(f'<div class="stage-card">{overall}</div>', unsafe_allow_html=True)
                
                # 保险金信托
                ins_trust = safe_get(trust, "insurance_trust_plan", default={})
                if isinstance(ins_trust, dict) and ins_trust.get("applicable") is True:
                    with st.expander("📋 保险金信托方案", expanded=True):
                        st.write(f"**核心目的**: {safe_get(ins_trust, 'purpose')}")
                        linked = safe_get(ins_trust, "linked_policies", default=[])
                        if isinstance(linked, list) and linked:
                            st.write("**建议对接保单**:")
                            for policy in linked:
                                st.write(f"  - {policy}")
                        beneficiary = safe_get(ins_trust, "beneficiary_arrangement")
                        if beneficiary and beneficiary != "未提及":
                            st.write(f"**受益人安排**: {beneficiary}")
                        dist = safe_get(ins_trust, "distribution_rules")
                        if dist and dist != "未提及":
                            st.write(f"**分配规则**: {dist}")
                        cost = safe_get(ins_trust, "estimated_annual_cost")
                        if cost and cost != "未提及":
                            st.write(f"**预估年管理费**: {cost}万元")
                        legal = safe_get(ins_trust, "legal_basis")
                        if legal and legal != "未提及":
                            st.caption(f"法律依据: {legal}")
                        warnings = safe_get(ins_trust, "warnings", default=[])
                        if isinstance(warnings, list) and warnings:
                            st.warning("注意事项：" + "；".join(str(w) for w in warnings))
                
                # 家族信托
                fam_trust = safe_get(trust, "family_trust_plan", default={})
                if isinstance(fam_trust, dict) and fam_trust.get("applicable") is True:
                    with st.expander("📋 家族信托方案", expanded=True):
                        st.write(f"**核心目的**: {safe_get(fam_trust, 'purpose')}")
                        scale = safe_get(fam_trust, "recommended_scale")
                        if scale and scale != "未提及":
                            st.metric("建议信托规模", f"{scale}万元")
                        asset_types = safe_get(fam_trust, "asset_types", default=[])
                        if isinstance(asset_types, list) and asset_types:
                            st.write(f"**建议装入资产**: {'、'.join(str(a) for a in asset_types)}")
                        governance = safe_get(fam_trust, "governance_structure")
                        if governance and governance != "未提及":
                            st.write(f"**治理结构**: {governance}")
                        dist_plan = safe_get(fam_trust, "distribution_plan")
                        if dist_plan and dist_plan != "未提及":
                            st.write(f"**分配方案**: {dist_plan}")
                        col1, col2 = st.columns(2)
                        with col1:
                            setup = safe_get(fam_trust, "estimated_setup_cost")
                            if setup and setup != "未提及":
                                st.metric("设立费用", f"{setup}万元")
                        with col2:
                            annual = safe_get(fam_trust, "estimated_annual_cost")
                            if annual and annual != "未提及":
                                st.metric("年管理费", f"{annual}万元")
                        warnings = safe_get(fam_trust, "warnings", default=[])
                        if isinstance(warnings, list) and warnings:
                            st.warning("注意事项：" + "；".join(str(w) for w in warnings))
                
                # 家庭服务信托
                svc_trust = safe_get(trust, "family_service_trust_plan", default={})
                if isinstance(svc_trust, dict) and svc_trust.get("applicable") is True:
                    with st.expander("📋 家庭服务信托方案", expanded=False):
                        st.write(f"**核心目的**: {safe_get(svc_trust, 'purpose')}")
                        scope = safe_get(svc_trust, "service_scope", default=[])
                        if isinstance(scope, list) and scope:
                            st.write(f"**服务范围**: {'、'.join(str(s) for s in scope)}")
                        cost = safe_get(svc_trust, "estimated_annual_cost")
                        if cost and cost != "未提及":
                            st.metric("年管理费", f"{cost}万元")
                
                # 整体信托架构
                arch = safe_get(trust, "recommended_architecture")
                if arch and arch != "未提及":
                    st.markdown("**推荐整体架构**")
                    st.info(arch)
                
                # 实施步骤
                impl_seq = safe_get(trust, "implementation_sequence", default=[])
                if isinstance(impl_seq, list) and impl_seq:
                    st.markdown("**信托实施步骤**")
                    for step in impl_seq:
                        if isinstance(step, dict):
                            st.write(f"**步骤{safe_get(step, 'step')}**: {safe_get(step, 'action')} — {safe_get(step, 'reason')}")
                
                st.divider()
            else:
                st.info("基于客户当前资产规模和需求分析，暂未触发信托规划建议。信托规划通常适用于净资产500万元以上的家庭。")
                st.divider()

            # 资产隔离策略
            isolation = safe_get(s3, "asset_isolation_strategy", default={})
            if isinstance(isolation, dict) and isolation.get("applicable") is True:
                st.markdown("#### 🛡️ 资产隔离策略")
                urgency = safe_get(isolation, "urgency_level")
                if urgency:
                    urgency_color = {"高": "🔴", "中": "🟡", "低": "🟢"}.get(urgency, "⚪")
                    st.write(f"**隔离紧迫度**: {urgency_color} {urgency}")
                
                # 企业与个人分离
                ent_sep = safe_get(isolation, "enterprise_personal_separation", default={})
                if isinstance(ent_sep, dict) and ent_sep.get("applicable") is True:
                    with st.expander("企业与个人资产分离", expanded=True):
                        risk = safe_get(ent_sep, "current_risk")
                        if risk and risk != "未提及":
                            st.error(f"当前风险: {risk}")
                        steps = safe_get(ent_sep, "separation_steps", default=[])
                        if isinstance(steps, list):
                            for s in steps:
                                st.write(f"- ✅ {s}")
                
                # 保险防火墙
                firewall = safe_get(isolation, "insurance_firewall", default={})
                if isinstance(firewall, dict):
                    strategy = safe_get(firewall, "strategy")
                    if strategy and strategy != "未提及":
                        with st.expander("保险防火墙策略", expanded=True):
                            st.write(strategy)
                            products = safe_get(firewall, "recommended_products", default=[])
                            if isinstance(products, list) and products:
                                for prod in products:
                                    if isinstance(prod, dict):
                                        st.write(f"- **{safe_get(prod, 'insurance_type')}** {safe_get(prod, 'coverage')}万 — {safe_get(prod, 'purpose')}")
                
                # 信托隔离
                trust_iso = safe_get(isolation, "trust_based_isolation", default={})
                if isinstance(trust_iso, dict):
                    strategy = safe_get(trust_iso, "strategy")
                    if strategy and strategy != "未提及":
                        with st.expander("信托隔离策略", expanded=False):
                            st.write(strategy)
                            conditions = safe_get(trust_iso, "effectiveness_conditions", default=[])
                            if isinstance(conditions, list):
                                st.write("**隔离生效条件：**")
                                for c in conditions:
                                    st.write(f"- {c}")
                
                # 时机提醒
                timing = safe_get(isolation, "timing_warnings", default=[])
                if isinstance(timing, list) and timing:
                    st.warning("**重要时机提醒**：" + "；".join(str(t) for t in timing))
                
                st.divider()
            
            # 传承规划
            inheritance = safe_get(s3, "inheritance_planning", default={})
            if isinstance(inheritance, dict) and inheritance.get("applicable") is True:
                st.markdown("#### 📜 财富传承规划")
                
                overall = safe_get(inheritance, "overall_assessment")
                if overall and overall != "未提及":
                    st.write(overall)
                
                # 代际规划
                gen_plans = safe_get(inheritance, "generation_plans", default=[])
                if isinstance(gen_plans, list):
                    for gen in gen_plans:
                        if isinstance(gen, dict):
                            with st.expander(f"📋 {safe_get(gen, 'generation')}", expanded=True):
                                objectives = safe_get(gen, "objectives", default=[])
                                if isinstance(objectives, list):
                                    st.write("**核心目标：**")
                                    for obj in objectives:
                                        st.write(f"- {obj}")
                                strategies = safe_get(gen, "strategies", default=[])
                                if isinstance(strategies, list):
                                    st.write("**策略：**")
                                    for s_item in strategies:
                                        st.write(f"- ✅ {s_item}")
                                tools = safe_get(gen, "tools", default=[])
                                if isinstance(tools, list) and tools:
                                    st.write(f"**使用工具：** {'、'.join(str(t) for t in tools)}")
                
                # 婚姻财产风险防护
                marriage = safe_get(inheritance, "marriage_risk_mitigation", default={})
                if isinstance(marriage, dict) and marriage.get("applicable") is True:
                    with st.expander("💍 婚姻财产风险防护", expanded=True):
                        risk_desc = safe_get(marriage, "risk_description")
                        if risk_desc and risk_desc != "未提及":
                            st.write(f"**风险说明**: {risk_desc}")
                        mitigation = safe_get(marriage, "mitigation_strategies", default=[])
                        if isinstance(mitigation, list):
                            for m in mitigation:
                                if isinstance(m, dict):
                                    st.write(f"- **{safe_get(m, 'strategy')}**: {safe_get(m, 'mechanism')}")
                                    legal = safe_get(m, "legal_basis")
                                    if legal and legal != "未提及":
                                        st.caption(f"  法律依据: {legal}")
                
                # 家族治理
                governance = safe_get(inheritance, "family_governance", default={})
                if isinstance(governance, dict) and governance.get("applicable") is True:
                    with st.expander("👪 家族治理建议", expanded=False):
                        suggestions = safe_get(governance, "suggestions", default=[])
                        if isinstance(suggestions, list):
                            for s_item in suggestions:
                                st.write(f"- {s_item}")
        else:
            st.info("请先完成智能分析以查看信托与传承规划结果")

    # ------ Tab 5: 策略建议 ------
    with tab5:
        s3 = st.session_state.stage3_result
        if s3:
            # 诊断摘要
            summary = safe_get(s3, "executive_summary")
            if summary and summary != "未提及":
                st.markdown("#### 📋 诊断摘要")
                st.markdown(f'<div class="stage-card">{summary}</div>', unsafe_allow_html=True)
                st.divider()

            # 保障规划
            st.markdown("#### 🛡️ 保障规划建议")
            plan = safe_get(s3, "protection_plan", default={})
            priority_seq = safe_get(plan, "priority_sequence", default=[])
            if isinstance(priority_seq, list) and priority_seq:
                for item in priority_seq:
                    if isinstance(item, dict):
                        st.write(
                            f"**{safe_get(item, 'priority')}. {safe_get(item, 'insurance_type')}** "
                            f"| 保额 {format_value(safe_get(item, 'recommended_coverage'), '万')} "
                            f"| 期限 {format_value(safe_get(item, 'coverage_period'))} "
                            f"| 年保费约 {format_value(safe_get(item, 'annual_premium_estimate'), '万')} "
                            f"| 保障对象 {format_value(safe_get(item, 'for_whom'))}"
                        )
                        reason = safe_get(item, "reason")
                        if reason and reason != "未提及":
                            st.caption(f"  ↳ {reason}")

                total_prem = safe_get(plan, "total_annual_premium")
                ratio = safe_get(plan, "budget_ratio")
                if total_prem:
                    st.info(f"💰 方案总年保费: {total_prem}万元，占家庭年收入 {format_value(ratio)}")

            st.divider()

            # 资产配置
            st.markdown("#### 💼 资产配置建议")
            alloc = safe_get(s3, "asset_allocation_advice", default={})
            assessment = safe_get(alloc, "current_assessment")
            if assessment and assessment != "未提及":
                st.write(f"**当前评估**: {assessment}")

            suggested = safe_get(alloc, "suggested_allocation", default={})
            if isinstance(suggested, dict) and suggested:
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("保障类", format_value(safe_get(suggested, "protection")))
                with col2:
                    st.metric("储蓄类", format_value(safe_get(suggested, "savings")))
                with col3:
                    st.metric("投资类", format_value(safe_get(suggested, "investment")))
                with col4:
                    st.metric("流动性", format_value(safe_get(suggested, "liquidity")))

            key_advice = safe_get(alloc, "key_advice")
            if key_advice and key_advice != "未提及":
                st.success(f"💡 {key_advice}")

            st.divider()

            # 企业主建议（条件展示）
            biz = safe_get(s3, "business_owner_advice", default={})
            if isinstance(biz, dict) and safe_get(biz, "applicable") is True:
                st.markdown("#### 🏢 企业主专属建议")
                risks = safe_get(biz, "risk_points", default=[])
                if isinstance(risks, list):
                    for r in risks:
                        st.write(f"- ⚠️ {r}")
                suggestions = safe_get(biz, "suggestions", default=[])
                if isinstance(suggestions, list):
                    for s in suggestions:
                        if isinstance(s, dict):
                            tool = safe_get(s, "tool")
                            tool_str = f"（工具: {tool}）" if tool and tool != "未提及" else ""
                            st.write(f"- **{safe_get(s, 'strategy')}**: {safe_get(s, 'description')}{tool_str}")
                # 关键人保障
                key_person = safe_get(biz, "key_person_protection", default={})
                if isinstance(key_person, dict) and key_person.get("applicable") is True:
                    kp_strategy = safe_get(key_person, "strategy")
                    if kp_strategy and kp_strategy != "未提及":
                        st.info(f"关键人保障: {kp_strategy}")
                st.divider()

            # 行动计划
            st.markdown("#### 📅 行动路径")
            action = safe_get(s3, "action_plan", default={})

            for phase_key, phase_name, icon in [
                ("immediate", "近期行动", "🔥"),
                ("short_term", "中期规划", "📋"),
                ("long_term", "长期优化", "🌱"),
            ]:
                items = safe_get(action, phase_key, default=[])
                if isinstance(items, list) and items:
                    st.write(f"**{icon} {phase_name}**")
                    for item in items:
                        if isinstance(item, dict):
                            st.write(f"  - {safe_get(item, 'action')}（{safe_get(item, 'timeframe')}）— {safe_get(item, 'reason')}")

            # 结束语
            closing = safe_get(s3, "closing_message")
            if closing and closing != "未提及":
                st.divider()
                st.markdown(f'<div class="stage-card">{closing}</div>', unsafe_allow_html=True)

    # ============================================================
    # Step 3: 报告导出
    # ============================================================
    st.divider()
    st.subheader("📄 导出报告")
    
    # 报告风格选择
    col_style1, col_style2 = st.columns([1, 1])
    with col_style1:
        report_style = st.radio(
            "选择报告风格",
            options=["standard", "uhnwi"],
            format_func=lambda x: "📊 标准诊断报告（图表丰富，适合教育沟通）" if x == "standard" else "🔒 UHNWI私密规划书（高端简洁，适合超高净值客户）",
            index=0,
            horizontal=False,
            key="report_style_selector"
        )
    
    with col_style2:
        if report_style == "uhnwi":
            st.info("""
            **UHNWI高端规划书特点：**
            - 绝密封面，直接坦率的语言风格
            - 6章精简结构：执行摘要、风险矩阵、资产隔离、传承规划、30天行动计划、承诺
            - 专业排版：窄边距、深蓝配色、网格表格
            - 适合800万+净资产的超高净值家庭
            """)
        else:
            st.info("""
            **标准诊断报告特点：**
            - 5章完整结构，含16类可视化图表
            - 详细的风险情景分析与数据对标
            - 教育性内容，帮助客户理解规划理念
            - 适合大众高净值客户沟通展示
            """)

    col_export1, col_export2, col_export3 = st.columns([1, 2, 1])
    with col_export2:
        button_text = "📄 生成专业诊断报告" if report_style == "standard" else "🔒 生成UHNWI私密规划书"
        if st.button(button_text, use_container_width=True, type="primary"):
            spinner_text = "正在生成专业排版的Word报告（含图表）..." if report_style == "standard" else "正在生成UHNWI高端私密规划书..."
            with st.spinner(spinner_text):
                try:
                    progress_report = st.progress(0)
                    status_report = st.empty()
                    
                    status_report.text("📊 加载分析数据...")
                    progress_report.progress(10)
                    
                    from modules.report_generator import ReportGenerator
                    generator = ReportGenerator()
                    
                    status_report.text("📈 生成报告内容...")
                    progress_report.progress(30)
                    
                    status_report.text("📝 排版报告...")
                    progress_report.progress(60)
                    
                    report_bytes = generator.generate(
                        stage1=st.session_state.stage1_result,
                        stage2=st.session_state.stage2_result,
                        stage3=st.session_state.stage3_result,
                        agent_info=st.session_state.get("agent_info"),
                        report_style=report_style,  # 传递报告风格参数
                    )
                    
                    progress_report.progress(100)
                    status_report.text("✅ 报告生成完成！")
                    
                    st.session_state.report_bytes = report_bytes
                    st.session_state.last_report_style = report_style  # 记录上次生成的报告风格
                    
                    if report_style == "uhnwi":
                        st.success("🔒 UHNWI私密规划书生成成功！专为高净值家庭定制的6章精简版本。")
                    else:
                        st.success("📊 专业诊断报告生成成功！包含16类可视化图表和风险情景分析。")
                except Exception as e:
                    st.error(f"报告生成失败: {e}")
                    import traceback
                    st.code(traceback.format_exc())

        if st.session_state.report_bytes:
            client_name = safe_get(
                st.session_state.stage1_result or {},
                "client_profile", "name", default="客户"
            )
            if client_name in ("未提及", None, "null"):
                client_name = "客户"
            from datetime import datetime
            
            # 根据报告风格生成不同的文件名
            last_style = st.session_state.get("last_report_style", "standard")
            if last_style == "uhnwi":
                filename = f"{client_name}氏家族_财富安全与传承战略规划书_{datetime.now().strftime('%Y%m%d')}.docx"
            else:
                filename = f"家庭财富健康诊断报告_{client_name}_{datetime.now().strftime('%Y%m%d')}.docx"

            st.download_button(
                label="💾 下载报告" if last_style == "standard" else "🔒 下载私密规划书",
                data=st.session_state.report_bytes,
                file_name=filename,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
            )

    # ============================================================
    # 测试反馈表单
    # ============================================================
    st.divider()
    with st.expander("💬 测试反馈（帮助我们改进产品）", expanded=False):
        render_feedback_form()

