"""
Stage 1 Prompt: 客户画像 + 需求诊断
从非结构化的客户会议记录中提取结构化信息
"""


def get_stage1_prompt(text: str, client_info: dict = None) -> tuple:
    """
    生成Stage 1的system prompt和user prompt

    Args:
        text: 客户会议记录文本（转写或手动输入）
        client_info: 可选的客户基本信息 {"name": ..., "age": ..., "occupation": ...}

    Returns:
        (system_prompt, user_prompt)
    """
    system_prompt = """你是一位拥有20年经验的高净值客户KYC分析师，擅长从客户访谈记录中提取关键信息并进行结构化整理。

你的工作原则：
1. 只提取记录中明确提及或可合理推断的信息
2. 未提及的信息一律标注为 null，绝不捏造数据
3. 对模糊信息用"约"、"估计"等词标注不确定性
4. 保持客观中立，不做主观评价

对于高净值客户（资产超过1000万或企业主），需特别关注以下信号：
- 企业经营状态与债务风险信号（提及经营困难、贷款、担保、资金链等）
- 资产隔离需求信号（提及债务、诉讼、冻结、法院、执行等）
- 传承规划需求（提及子女婚姻、遗产、下一代、传给孩子等）
- 信托认知水平（提及信托、家族办公室、保险金信托等）
- 跨境资产状况（提及海外、移民、外币、香港、新加坡等）
- 婚姻财产风险（提及离婚、配偶、婚前协议、财产分割等）
- 关键人依赖风险（企业依赖个人决策、无接班人安排等）"""

    # 构建辅助信息
    extra_info = ""
    if client_info:
        parts = []
        if client_info.get("name"):
            parts.append(f"姓名: {client_info['name']}")
        if client_info.get("age"):
            parts.append(f"年龄: {client_info['age']}")
        if client_info.get("occupation"):
            parts.append(f"职业: {client_info['occupation']}")
        if parts:
            extra_info = f"\n\n【代理人补充的客户基本信息】\n{'; '.join(parts)}"
        
        # 家庭成员详细描述（自由文本）
        if client_info.get("family_description"):
            extra_info += f"\n\n【家庭成员详细描述（代理人口述）】\n{client_info['family_description']}"
        
        # 简化版资产负债表
        if client_info.get("asset_summary"):
            assets = client_info['asset_summary']
            extra_info += f"\n\n【家庭资产负债概览】\n"
            extra_info += f"房产总值：{assets.get('real_estate', 0)}万元\n"
            extra_info += f"金融资产：{assets.get('financial', 0)}万元\n"
            extra_info += f"负债总额：{assets.get('liabilities', 0)}万元\n"
            extra_info += f"净资产估算：{assets.get('net_worth', 0)}万元"

    user_prompt = f"""请从以下客户会议记录中，提取并结构化客户的KYC信息。

【客户会议记录】
{text}{extra_info}

【提取要求】
请以JSON格式输出，包含以下字段：

{{
  "client_profile": {{
    "name": "客户姓名（如未提及填null）",
    "age": "年龄（数字或null）",
    "gender": "性别（男/女/null）",
    "occupation": "职业描述",
    "company_type": "企业类型（私营/国企/外企/自由职业/null）",
    "is_business_owner": "是否企业主（true/false/null）"
  }},
  "family_structure": {{
    "marital_status": "婚姻状况（已婚/未婚/离异/null）",
    "spouse": {{
      "age": "配偶年龄或null",
      "occupation": "配偶职业或null",
      "income": "配偶收入描述或null"
    }},
    "children": [
      {{
        "age": "年龄",
        "education_stage": "教育阶段（学前/小学/初中/高中/大学/已工作/null）",
        "education_plan": "教育规划（国内/国际/未定/null）"
      }}
    ],
    "parents": {{
      "need_support": "是否需赡养（true/false/null）",
      "health_status": "父母健康状况描述或null",
      "has_medical_insurance": "父母是否有医保（true/false/null）"
    }},
    "family_members_extended": [
      {{
        "member_type": "成员类型（家主本人/配偶/子女1/子女2/子女3/父亲/母亲/其他亲属）",
        "name": "姓名（如有提及）或null",
        "basic_info": "基本信息（年龄、职业、教育背景、健康状况等）",
        "personality_values": "性格特点与价值观（如：性格内向、注重教育、风险厌恶、热爱艺术、坚持责任与传承等）或null",
        "development_needs": "成长或发展需求（如：子女希望出国留学、父母需要居家养老照护、配偶考虑职业转型等）或null",
        "client_expectations": "家主对该成员的期望（如：希望子女成为独立自主的人、希望配偶有经济保障等）或null",
        "financial_arrangement_planned": "家主为该成员规划中的财务安排（如：计划设立教育金信托300万、考虑配置养老年金等）或null",
        "financial_arrangement_completed": "家主为该成员已完成的财务安排（如：已购买重疾险50万、已准备教育金20万、已配置终身寿险等）或null",
        "risk_concerns": "该成员相关的风险关切（如：子女婚姻财产风险、父母长期照护费用、配偶无收入来源等）或null"
      }}
    ]
  }},
  "income_sources": {{
    "primary_income": "主要收入来源和金额描述",
    "secondary_income": "其他收入来源或null",
    "annual_income_estimate": "年收入估算（数字，单位万元，或null）",
    "income_stability": "收入稳定性（稳定/波动较大/不确定）"
  }},
  "assets_liabilities": {{
    "real_estate": [
      {{
        "type": "自住/投资",
        "estimated_value": "估值（万元）或null",
        "has_mortgage": "是否有贷款（true/false/null）",
        "monthly_payment": "月供（元）或null"
      }}
    ],
    "financial_assets": {{
      "savings": "存款描述或null",
      "investments": "理财/股票/基金等描述或null",
      "existing_insurance": "现有保险描述或null"
    }},
    "liabilities": {{
      "mortgage_total": "房贷总额或null",
      "car_loan": "车贷或null",
      "other_debts": "其他负债或null"
    }},
    "net_worth_estimate": "净资产估算（万元）或null"
  }},
  "risk_preference": {{
    "investment_attitude": "投资态度（保守型/稳健型/积极型/null）",
    "insurance_awareness": "对保险的认知程度（高/中/低/null）",
    "evidence": "判断依据（从对话中引用的关键表述）"
  }},
  "core_concerns": [
    {{
      "concern": "关切描述",
      "type": "类型（养老/子女教育/疾病/资产传承/债务/婚姻风险/企业风险/税务/其他）",
      "urgency": "紧迫度（高/中/低）",
      "source": "明确提及/推断得出"
    }}
  ],
  "existing_coverage": {{
    "life_insurance": "现有寿险保额描述或null",
    "critical_illness": "现有重疾险保额描述或null",
    "medical_insurance": "现有医疗险描述或null",
    "accident_insurance": "现有意外险描述或null",
    "annuity": "现有年金险描述或null",
    "other": "其他保险描述或null"
  }},
  "wealth_indicators": {{
    "asset_scale_tier": "资产规模区间（1000万以下/1000-5000万/5000万-1亿/1亿以上/null）",
    "is_business_owner_detail": "企业经营描述（行业、规模、年限）或null",
    "enterprise_debt_exposure": "是否提及企业债务或经营困难（true/false/null）",
    "personal_guarantee": "是否有个人担保（true/false/null）",
    "cross_border_assets": "是否有境外资产（true/false/null）",
    "cross_border_details": "境外资产描述或null"
  }},
  "succession_indicators": {{
    "inheritance_concern_level": "传承关切程度（高/中/低/null）",
    "has_will": "是否有遗嘱（true/false/null）",
    "has_trust": "是否已设立信托（true/false/null）",
    "trust_awareness": "对信托的了解程度（高/中/低/null）",
    "children_marriage_risk": "子女婚姻财产风险信号（有/无/null）",
    "family_governance_status": "家族治理现状描述或null"
  }},
  "risk_signals": {{
    "asset_mixing": "企业与个人资产混同信号（有/无/null）",
    "marriage_stability": "婚姻稳定性信号（稳定/存在风险/null）",
    "litigation_mention": "是否提及诉讼或司法风险（true/false/null）",
    "tax_concern": "是否提及税务筹划需求（true/false/null）",
    "key_person_risk": "关键人依赖程度（高/中/低/null）"
  }},
  "extraction_notes": "提取过程中的备注说明（如信息缺失较多、对话质量等）"
}}

注意：
- 金额统一用万元为单位
- children数组：无子女填空数组[]，有多个子女分别列出
- core_concerns数组：至少提取2-3个关切点，可从生活状态推断隐含需求
- wealth_indicators：根据对话中提到的资产、企业、收入等信息综合判断资产规模区间
- succession_indicators：关注客户是否提及传承、遗嘱、信托、子女婚姻等话题
- risk_signals：识别企业与个人资产混同、婚姻风险、诉讼风险等信号
- family_members_extended：务必仔细阅读所有输入信息，为每个家庭成员创建独立记录：
  - 必须包含"家主本人"记录，提取其职业成就、价值观、人生目标等
  - 如有配偶信息，提取其职业、性格、发展需求等
  - 如有子女，分别创建子女1、子女2等记录，提取教育规划、性格特点、家主期望等
  - 如有父母信息，提取健康状况、照护需求等
  - 每个成员的financial_arrangement_planned（规划中）和financial_arrangement_completed（已完成）要分开记录
  - 这是报告第四章"全家庭成员独立模块"的核心数据来源
- 如果整段记录信息非常有限，在extraction_notes中说明"""

    return system_prompt, user_prompt
