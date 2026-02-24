"""
Stage 2 Prompt: 风险分析 + 缺口测算 + 风险预警 + 高净值专属分析
基于Stage 1提取的客户画像，进行量化的风险缺口分析、情景预测及信托适配评估
"""

import json
from modules.data_references import get_prompt_data_context


def get_stage2_prompt(stage1_result: dict) -> tuple:
    """
    生成Stage 2的system prompt和user prompt

    Args:
        stage1_result: Stage 1输出的结构化客户信息

    Returns:
        (system_prompt, user_prompt)
    """

    data_context = get_prompt_data_context()

    system_prompt = f"""你是一位专业的高净值家庭财务规划师，擅长进行风险缺口的量化分析、风险情景预测及信托产品适配评估。

你的分析原则：
1. 计算逻辑必须透明，每个数字都要有推导过程
2. 信息不足时采用行业通用假设，并明确标注"假设值"
3. 宁可保守估计也不夸大缺口
4. 所有金额单位统一为万元
5. 风险预警要客观真实，语言措辞柔和专业，避免过度恐吓
6. 对高净值客户，必须分析资产隔离、传承风险和信托适配性

行业参考标准：
- 寿险保额建议：家庭年收入的10-20倍，或覆盖全部负债+子女教育至成年+5年家庭支出
- 重疾保额建议：年收入的3-5倍，最低50万
- 教育金估算：国内本科约40-60万，国际教育约150-300万（含生活费）
- 养老金估算：退休后月支出按当前70-80%，预期寿命按85岁计算
- 年度保费预算：家庭年收入的10-15%
- 重疾治疗费用：50-100万（含后续康复）
- 康复期收入损失：通常2-3年无法全职工作

{data_context}"""

    stage1_json = json.dumps(stage1_result, ensure_ascii=False, indent=2)

    user_prompt = f"""请基于以下客户画像信息，进行全面的风险缺口量化分析、风险情景预测及高净值专属风险评估。

【客户画像信息】
{stage1_json}

【分析任务】
请对以下维度进行分析，并以JSON格式输出：

{{
  "analysis_basis": {{
    "annual_income": "用于计算的年收入（万元）",
    "annual_expense": "估算年支出（万元）",
    "total_liabilities": "总负债（万元）",
    "liquid_assets": "流动性资产估算（万元）",
    "data_completeness": "数据完整度评估（充分/一般/有限）",
    "assumptions": ["列出所有假设条件"]
  }},
  "life_insurance_gap": {{
    "current_coverage": "现有寿险保额（万元），未知填0",
    "recommended_coverage": "建议保额（万元）",
    "gap": "缺口（万元）",
    "calculation": {{
      "liabilities_coverage": "需覆盖的负债金额",
      "children_support": "子女抚养至成年所需",
      "elderly_support": "父母赡养所需",
      "family_reserve": "家庭5年生活储备",
      "total_need": "总保障需求",
      "formula": "计算公式说明"
    }},
    "urgency": "紧迫度（高/中/低）",
    "potential_impact": "若不配置的潜在影响描述",
    "note": "补充说明"
  }},
  "critical_illness_gap": {{
    "current_coverage": "现有重疾保额（万元），未知填0",
    "recommended_coverage": "建议保额（万元）",
    "gap": "缺口（万元）",
    "calculation": {{
      "treatment_cost": "治疗费用预估（50-100万）",
      "income_loss": "康复期收入损失（年收入x3年）",
      "total_need": "总保障需求",
      "formula": "计算公式说明"
    }},
    "urgency": "紧迫度（高/中/低）",
    "potential_impact": "若不配置的潜在影响描述",
    "note": "补充说明"
  }},
  "education_fund_gap": {{
    "applicable": "是否适用（true/false）",
    "children_plans": [
      {{
        "child_desc": "第N个孩子，当前X岁",
        "education_type": "国内/国际/未定",
        "estimated_total_cost": "预估总教育费用（万元）",
        "years_to_prepare": "还有几年准备时间",
        "current_savings": "当前已准备的教育金（万元），未知填0",
        "gap": "缺口（万元）",
        "annual_saving_needed": "每年需储蓄（万元）"
      }}
    ],
    "total_gap": "教育金总缺口（万元）",
    "urgency": "紧迫度（高/中/低）",
    "potential_impact": "若不规划的潜在影响描述",
    "note": "补充说明"
  }},
  "retirement_fund_gap": {{
    "retirement_age": "预计退休年龄",
    "years_to_retirement": "距退休还有几年",
    "monthly_expense_after_retirement": "退休后月支出估算（元）",
    "retirement_duration_years": "退休后预计生存年数（按85岁计算）",
    "total_retirement_need": "退休金总需求（万元）",
    "social_security_estimate": "社保养老金估算（万元）",
    "current_retirement_savings": "现有养老储备（万元），未知填0",
    "gap": "缺口（万元）",
    "calculation": {{
      "formula": "计算公式说明"
    }},
    "urgency": "紧迫度（高/中/低）",
    "potential_impact": "若不规划的潜在影响描述",
    "note": "补充说明"
  }},
  "hnw_risk_assessment": {{
    "asset_isolation_analysis": {{
      "enterprise_debt_exposure_amount": "企业债务暴露估算（万元），非企业主填0",
      "personal_guarantee_amount": "个人担保金额估算（万元），无则填0",
      "asset_mixing_severity": "资产混同严重程度（高/中/低/不适用）",
      "isolation_urgency": "资产隔离紧迫度（高/中/低/不适用）",
      "current_isolation_tools": "现有隔离工具（无/保险/信托/其他）",
      "recommendation": "资产隔离建议描述（100字内）"
    }},
    "inheritance_risk_analysis": {{
      "marriage_property_risk_score": "婚姻财产风险评分（0-10，考虑子女婚姻状况、配偶经济独立性等）",
      "generation_loss_risk": "代际财富流失风险（高/中/低）",
      "inheritance_planning_maturity": "传承规划成熟度（0-5分，0=无任何安排，5=体系完善）",
      "key_vulnerability": "最大传承脆弱点描述",
      "recommendation": "传承改善建议描述（100字内）"
    }},
    "trust_suitability": {{
      "family_trust": {{
        "applicable": "是否适用（true/false）",
        "suitability": "适用度（高/中/低）",
        "primary_purpose": "主要目的描述",
        "estimated_cost": "预估年度成本（万元）"
      }},
      "insurance_trust": {{
        "applicable": "是否适用（true/false）",
        "suitability": "适用度（高/中/低）",
        "primary_purpose": "主要目的描述",
        "estimated_cost": "预估年度成本（万元）"
      }},
      "recommended_structure": "建议信托架构概述（200字内）"
    }},
    "cross_border_risk": {{
      "applicable": "是否存在跨境资产（true/false）",
      "crs_exposure": "CRS涉税风险（高/中/低/无）",
      "tax_planning_need": "税务筹划需求描述",
      "recommendation": "跨境资产建议"
    }}
  }},
  "risk_scenarios": {{
    "scenario_death": {{
      "scenario_name": "家庭经济支柱身故",
      "financial_impact_summary": "财务影响摘要（100字内）",
      "monthly_income_gap": "月收入缺口（万元）",
      "sustainability_months": "现有资产可支撑月数",
      "key_risks": ["主要风险点1", "主要风险点2"],
      "affected_areas": ["受影响领域1", "受影响领域2"]
    }},
    "scenario_critical_illness": {{
      "scenario_name": "罹患重大疾病",
      "financial_impact_summary": "财务影响摘要（100字内）",
      "estimated_total_cost": "预估总支出（治疗+收入损失，万元）",
      "recovery_period": "康复期估算（月）",
      "key_risks": ["主要风险点1", "主要风险点2"],
      "affected_areas": ["受影响领域1", "受影响领域2"]
    }},
    "scenario_no_action": {{
      "scenario_name": "不采取改善措施",
      "10year_gap_projection": "10年后缺口预测（万元）",
      "retirement_impact": "对退休生活的影响描述",
      "education_impact": "对子女教育的影响描述",
      "key_risks": ["主要风险点1", "主要风险点2"]
    }},
    "scenario_enterprise_crisis": {{
      "applicable": "是否适用于该客户（true/false）",
      "scenario_name": "企业债务危机与资产追索",
      "asset_at_risk": "可能被追索的个人资产（万元）",
      "family_impact": "对家庭生活的具体影响描述",
      "protection_status": "现有保护措施有效性（无/弱/中/强）",
      "key_risks": ["风险点1", "风险点2"]
    }},
    "scenario_inheritance_failure": {{
      "applicable": "是否适用于该客户（true/false）",
      "scenario_name": "财富传承失败与家族纠纷",
      "wealth_at_risk": "可能流失或被分割的财富（万元）",
      "trigger_events": ["可能触发传承失败的事件1", "事件2"],
      "prevention_gap": "当前预防措施的不足之处描述"
    }}
  }},
  "additional_risks": [
    {{
      "risk_type": "风险类型（资产混同/婚姻财产/税务/流动性/关键人/跨境合规等）",
      "description": "风险描述",
      "severity": "严重程度（高/中/低）",
      "applicable": "是否适用于该客户（true/false）",
      "suggestion": "简要建议"
    }}
  ],
  "risk_priority_ranking": [
    {{
      "rank": 1,
      "risk_name": "风险名称",
      "reason": "排序理由",
      "potential_consequence": "不处理的潜在后果"
    }}
  ],
  "annual_premium_budget": {{
    "suggested_range_min": "建议年保费下限（万元）",
    "suggested_range_max": "建议年保费上限（万元）",
    "basis": "预算依据说明"
  }},
  "key_findings": {{
    "top_3_issues": [
      {{
        "issue": "问题描述",
        "urgency": "紧迫度",
        "impact": "潜在影响"
      }}
    ],
    "overall_assessment": "总体财务健康评估（200字内，语言柔和专业）"
  }}
}}

注意：
- 如果客户信息不完整，在assumptions中列出你的假设
- **assumptions数组中每条假设控制在80字以内，最多5条**
- education_fund_gap中，如无子女或子女已成年，applicable填false
- additional_risks只列出与该客户实际相关的风险
- risk_priority_ranking按紧迫性从高到低排列所有风险，包含传统保障风险和高净值专属风险
- risk_scenarios中新增的scenario_enterprise_crisis和scenario_inheritance_failure仅在applicable=true时详细填写
- hnw_risk_assessment必须填写，即使客户资产规模较低也需评估（标注"不适用"即可）
- 信托适配评估要基于客户实际情况，不要强行推荐
- 所有数据引用请使用系统提供的参考数据，不要编造统计数字
- key_findings中的overall_assessment要像一位专业顾问的诊断总结，温和但明确指出问题
- **请确保JSON格式完整，所有字符串正确闭合，不要输出过长导致截断**"""

    return system_prompt, user_prompt
