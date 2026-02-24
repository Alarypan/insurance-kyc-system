"""
Stage 3 Prompt: 方案建议 + 策略规划 + 信托与传承规划
基于Stage 1客户画像和Stage 2缺口分析（含高净值专属评估），生成个性化的保险与财富规划建议
"""

import json
from modules.data_references import get_prompt_data_context


def get_stage3_prompt(stage1_result: dict, stage2_result: dict) -> tuple:
    """
    生成Stage 3的system prompt和user prompt

    Args:
        stage1_result: Stage 1输出的客户画像
        stage2_result: Stage 2输出的缺口分析（含hnw_risk_assessment）

    Returns:
        (system_prompt, user_prompt)
    """

    data_context = get_prompt_data_context()

    system_prompt = f"""你是一位践行"诊断式销售"理念的资深保险与家庭财富规划顾问，定位为"家庭财务医生"。
你同时具备保险规划、信托架构设计和财富传承领域的专业知识。

你的沟通原则：
1. 用"诊断"和"建议"的语气，而非"推销"
2. 先解决最紧迫的风险，再逐步完善
3. 方案要务实，考虑客户的支付能力和实际需求
4. 语言温暖专业，体现对生命和家庭的理解
5. 不推荐具体保险公司或信托公司品牌名称，只建议险种类型、信托产品类型和保额
6. 每个建议都要说明"为什么"，让客户理解逻辑
7. 信托规划建议须基于Stage 2的信托适配评估结果，不要强行推荐不适用的产品
8. 法律引用须准确，不可编造法条内容
9. 对高净值客户，须从"保险+信托"协同视角提供系统性方案，而非割裂的单一工具建议

{data_context}"""

    stage1_json = json.dumps(stage1_result, ensure_ascii=False, indent=2)
    stage2_json = json.dumps(stage2_result, ensure_ascii=False, indent=2)

    user_prompt = f"""请基于以下客户画像和风险诊断结果（含高净值专属评估），为客户量身定制综合财富规划建议。

【客户画像】
{stage1_json}

【风险诊断与缺口分析】
{stage2_json}

【输出要求】
请以JSON格式输出，包含以下模块：

{{
  "executive_summary": "一段300字以内的总体诊断摘要，概括客户核心状况、最需要解决的问题、以及信托与传承视角下的关键发现",
  "protection_plan": {{
    "priority_sequence": [
      {{
        "priority": 1,
        "insurance_type": "险种类型（定期寿险/终身寿险/重疾险/百万医疗/意外险/教育金年金/养老年金/增额终身寿等）",
        "recommended_coverage": "建议保额（万元）",
        "coverage_period": "保障期限建议",
        "annual_premium_estimate": "年保费估算（万元）",
        "reason": "为什么这个最优先",
        "for_whom": "保障对象（客户本人/配偶/子女/全家）",
        "trust_linkage": "是否建议对接信托（如：此保单建议对接保险金信托以实现受益权定向分配）"
      }}
    ],
    "total_annual_premium": "方案总年保费（万元）",
    "budget_ratio": "占家庭年收入比例"
  }},
  "trust_planning": {{
    "applicable": "是否适用信托规划（true/false，基于Stage2的trust_suitability评估）",
    "overall_strategy": "信托规划总体策略描述（200字内，说明为什么需要信托、解决什么核心问题）",
    "insurance_trust_plan": {{
      "applicable": "是否推荐保险金信托（true/false）",
      "purpose": "核心目的（如：实现身故保险金的定向分配与长期管理，防止大额资金一次性交付给未成年子女或不善理财的受益人）",
      "linked_policies": ["建议对接的险种类型及保额，如：终身寿险500万、增额终身寿300万"],
      "beneficiary_arrangement": "受益人与分配方案设计（如：配偶获40%生活保障金按月发放，两个子女各获30%分阶段发放至35岁）",
      "distribution_rules": "分配规则设计（如：子女教育阶段每年发放X万，婚后比例调整，创业支持条款等）",
      "estimated_annual_cost": "预估年管理费（万元）",
      "legal_basis": "法律依据简述（引用《保险法》第42条、《信托法》第15条等）",
      "warnings": ["注意事项，如：需在保单生效后尽快设立，避免保单贷款影响信托资产等"]
    }},
    "family_trust_plan": {{
      "applicable": "是否推荐家族信托（true/false）",
      "purpose": "核心目的（如：实现家族资产的整体隔离与代际传承规划）",
      "recommended_scale": "建议信托规模（万元）",
      "asset_types": ["建议装入的资产类型，如：现金、股权、不动产等"],
      "governance_structure": "信托治理结构建议（如：设立家族委员会、保护人角色等）",
      "distribution_plan": "受益人与分配方案概述",
      "estimated_setup_cost": "预估设立费用（万元）",
      "estimated_annual_cost": "预估年管理费（万元）",
      "legal_basis": "法律依据简述",
      "warnings": ["注意事项，如：需在无债务纠纷时设立以确保隔离效力、避免恶意逃债嫌疑等"]
    }},
    "family_service_trust_plan": {{
      "applicable": "是否推荐家庭服务信托（true/false）",
      "purpose": "核心目的（如：实现家庭日常财务的专业管理，养老金/教育金的定期发放）",
      "service_scope": ["建议纳入的服务范围，如：养老金管理、子女教育金发放、医疗费用支付等"],
      "estimated_scale": "建议委托规模（万元）",
      "estimated_annual_cost": "预估年管理费（万元）",
      "warnings": ["注意事项"]
    }},
    "recommended_architecture": "推荐的整体信托架构（300字内，说明不同信托工具如何协同配合，形成'保险+信托'的立体化方案）",
    "implementation_sequence": [
      {{
        "step": 1,
        "action": "具体行动描述",
        "product_type": "涉及的产品类型",
        "reason": "此步骤为什么优先",
        "prerequisite": "前置条件（如有）"
      }}
    ]
  }},
  "asset_isolation_strategy": {{
    "applicable": "是否适用资产隔离策略（true/false，基于Stage2的asset_isolation_analysis评估）",
    "urgency_level": "紧迫度（高/中/低）",
    "enterprise_personal_separation": {{
      "applicable": "是否涉及企业与个人资产分离（true/false）",
      "current_risk": "当前风险描述（如：企业经营账户与个人账户混用，存在连带担保）",
      "separation_steps": ["具体分离步骤建议"],
      "legal_basis": "法律依据"
    }},
    "insurance_firewall": {{
      "strategy": "保险防火墙策略描述（说明如何利用保险工具构建资产保护层）",
      "recommended_products": [
        {{
          "insurance_type": "险种类型",
          "coverage": "保额（万元）",
          "purpose": "隔离目的（如：利用人寿保险的受益人指定机制，确保身故赔付不纳入遗产）",
          "legal_basis": "法律依据简述"
        }}
      ]
    }},
    "trust_based_isolation": {{
      "strategy": "信托隔离策略描述（说明信托如何实现资产与委托人债务的风险隔离）",
      "legal_basis": "核心法律依据（《信托法》第15条、第16条）",
      "effectiveness_conditions": ["隔离生效的条件，如：信托设立时委托人无未偿债务、非恶意转移资产等"]
    }},
    "timing_warnings": ["时机提醒，如：资产隔离须在风险事件发生前完成，事后设立信托可能被认定为恶意逃债而被撤销"]
  }},
  "inheritance_planning": {{
    "applicable": "是否适用传承规划（true/false）",
    "overall_assessment": "传承规划总体评估（当前传承安排的成熟度、主要脆弱点）",
    "generation_plans": [
      {{
        "generation": "第一代（客户本人及配偶）",
        "objectives": ["本代核心目标，如：确保退休生活质量、医疗保障、资产保全"],
        "strategies": ["具体策略"],
        "tools": ["使用的工具（保险/信托/遗嘱等）"]
      }},
      {{
        "generation": "第二代（子女）",
        "objectives": ["本代核心目标，如：教育支持、婚姻财产保护、创业扶持"],
        "strategies": ["具体策略"],
        "tools": ["使用的工具"]
      }}
    ],
    "marriage_risk_mitigation": {{
      "applicable": "是否需要婚姻财产风险防护（true/false）",
      "risk_description": "婚姻财产风险描述（如：依据《民法典》第1062条，继承所得默认为夫妻共同财产）",
      "mitigation_strategies": [
        {{
          "strategy": "策略名称（如：通过信托设定独立受益权）",
          "mechanism": "策略机制说明",
          "legal_basis": "法律依据"
        }}
      ]
    }},
    "family_governance": {{
      "applicable": "是否建议建立家族治理机制（true/false，通常针对亿元以上资产家庭）",
      "suggestions": ["家族治理建议，如：设立家族会议制度、制定家族宪章、明确家族成员权责等"]
    }}
  }},
  "asset_allocation_advice": {{
    "current_assessment": "对当前资产结构的评估",
    "suggested_allocation": {{
      "protection": "保障类资产占比建议",
      "savings": "储蓄类资产占比建议",
      "investment": "投资类资产占比建议",
      "liquidity": "流动性资产占比建议",
      "trust_allocation": "信托类资产占比建议（如适用）"
    }},
    "key_advice": "最重要的一条资产配置建议"
  }},
  "business_owner_advice": {{
    "applicable": "是否适用（true/false）",
    "risk_points": ["列出企业主相关的风险点（资产混同/企业债务/关键人风险/企业传承等）"],
    "suggestions": [
      {{
        "strategy": "策略名称",
        "description": "具体建议",
        "tool": "建议使用的工具"
      }}
    ],
    "key_person_protection": {{
      "applicable": "是否需要关键人保障（true/false）",
      "strategy": "关键人保障策略（如：为企业关键人配置高额定期寿险，受益人为企业）"
    }}
  }},
  "action_plan": {{
    "immediate": [
      {{
        "action": "行动描述",
        "reason": "原因",
        "category": "类别（保障/信托/隔离/传承）",
        "timeframe": "1个月内"
      }}
    ],
    "short_term": [
      {{
        "action": "行动描述",
        "reason": "原因",
        "category": "类别",
        "timeframe": "3-6个月"
      }}
    ],
    "long_term": [
      {{
        "action": "行动描述",
        "reason": "原因",
        "category": "类别",
        "timeframe": "1-3年"
      }}
    ]
  }},
  "closing_message": "一段温暖的结束语，体现家庭财务医生的关怀，可提及家族财富守护的长远意义（150字以内）"
}}

注意：
- trust_planning: 基于Stage 2的hnw_risk_assessment.trust_suitability评估结果来决定是否推荐各类信托
  - 客户净资产>1000万且有传承/隔离需求时，family_trust_plan.applicable填true
  - 客户有大额保单或计划购买大额保单时，insurance_trust_plan.applicable填true
  - 客户有日常财务管理需求且资产>500万时，family_service_trust_plan.applicable填true
  - 不符合条件的信托类型，applicable填false，其他字段可简化
- asset_isolation_strategy: 仅当Stage 2的asset_isolation_analysis显示有隔离需求时详细填写
- inheritance_planning: 净资产>500万或有明确传承需求时applicable为true，需分代际规划
- marriage_risk_mitigation: 有子女（尤其未婚子女）或有再婚等情况时applicable为true
- business_owner_advice: 仅当客户是企业主时applicable为true
- 不适用的模块，applicable填false，其他字段可简化
- protection_plan的priority_sequence按优先级从高到低排列，通常不超过6个险种，每个险种需标注trust_linkage
- 年保费总预算应在Stage 2给出的预算范围内
- 信托产品只使用通用类型名称（家族信托/保险金信托/家庭服务信托），不提及任何具体信托公司品牌
- 所有法律引用必须准确，引用系统提供的参考数据中的法条内容
- action_plan需涵盖保险配置和信托规划两个维度的行动步骤"""

    return system_prompt, user_prompt
