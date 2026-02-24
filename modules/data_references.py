"""
高净值客户数据引用模块
集中管理2025-2026年度真实市场数据，供Prompt和报告引用
所有数据来源于公开报告和权威机构，不使用CFNA数据
数据更新日期：2026年2月
"""


# ==================== 高净值人群统计数据 ====================
# 来源：2024胡润财富报告（2025年2月发布）+ 2026胡润至尚优品报告
HNW_STATS = {
    "hnw_households_1000w": "206.6万户",
    "hnw_households_1000w_change": "-0.8%",
    "hnw_households_1y": "12万户",  # 2026胡润至尚优品更新
    "hnw_households_1y_change": "-1.7%",
    "wealthy_households_600w": "512.8万户",
    "hnw_population_1000w": "超300万人",  # 2025年上半年数据
    "source": "2024胡润财富报告/2026胡润至尚优品",
    "publish_date": "2026-02",

    # 地域分布（千万资产家庭）
    "top_regions": {
        "北京": "72.8万户",
        "广东": "70.3万户",
        "上海": "62.4万户",
        "浙江": "54.9万户",
        "香港": "52.4万户",
    },

    # 构成
    "enterprise_owner_pct": "54%",
    "golden_collar_pct": "34%",
    "stock_investor_pct": "7%",
    "real_estate_investor_pct": "5%",

    # 财富传承规模预测
    "wealth_succession_10yr": "20万亿元",
    "wealth_succession_20yr": "45万亿元",
    "wealth_succession_30yr": "79万亿元",
}

# 来源：2026中国银行高净值白皮书 + 2025胡润金融投资白皮书
HNW_BEHAVIOR = {
    "overseas_asset_pct": "45%",  # 2025胡润更新
    "overseas_asset_ratio": "20%",  # 占总资产比例
    "overseas_top_destinations": ["中国香港(52%)", "新加坡(40%)", "美国(35%)"],
    "insurance_as_tool_pct": "超70%",
    "insurance_annual_premium_avg": "59万元",  # 年均保费支出
    "insurance_for_wealth_planning_pct": "68%",  # 长期财富规划
    "insurance_for_asset_isolation_pct": "59%",  # 资产安全隔离
    "insurance_for_inheritance_pct": "51%",  # 家庭财富传承
    "insurance_increase_plan_pct": "47%",  # 未来一年计划增配
    "trust_consideration_pct": "近40%",
    "succession_planning_young_pct": "32.2%",  # 35岁以下
    "bank_as_primary_pct": "74.2%",
    "multi_bank_strategy_pct": "75.3%",
    "ai_acceptance_pct": "69.6%",
    "risk_tolerance_10pct": "超六成",  # 本金波动容忍度10%以内
    "overseas_increase_plan_pct": "56%",  # 计划增配境外产品
    "source": "2026中国银行高净值白皮书/2025胡润金融投资白皮书",
}


# ==================== 保险金信托数据 ====================
# 来源：2025中国私人银行业发展报告（2026-01）、21世纪经济报道、平安信托公开数据
INSURANCE_TRUST_DATA = {
    "total_scale": "4200亿元",  # 2025年Q3最新数据
    "scale_date": "2025年第三季度",
    "companies_count": "40余家",
    "client_avg_age": 48,
    "threshold_range": "100-300万元",
    "threshold_trend": "部分机构拟降至100万以下",
    "annual_fee_rate": "0.1%-0.3%（或固定年费）",
    "pension_distribution_pct": "91%",

    # 典型费用示例
    "typical_setup_fee": "0-5万元",
    "typical_annual_fee": "年缴保费的0.1%-0.3%",
    "min_policy_value": "保单现金价值200万元以上",

    # 2.0模式说明（来源：中信信托学习案例集）
    "mode_2_description": "将已缴费保单的投保人变更为信托公司，实现资产隔离",
    "mode_2_cash_requirement": "追加100万现金即可装入2.0模式",
    "mode_2_fee_rate": "追加现金的0.5%/年",

    "source": "2025中国私人银行业发展报告/21世纪经济报道/中信信托",
}


# ==================== 家族信托数据 ====================
# 来源：2025中国私人银行业发展报告
FAMILY_TRUST_DATA = {
    "min_threshold": "1000万元",
    "annual_fee_rate": "0.3%-0.8%",
    "setup_fee": "50-100万元",
    "typical_duration": "长期(50年+)",
    "total_scale": "9500亿元",  # 2025年Q3最新数据
    "scale_date": "2025年第三季度",
    "projected_scale_2030": "万亿级别",

    "source": "2025中国私人银行业发展报告/用益信托网/中国信托业协会",
}


# ==================== 家庭服务信托数据 ====================
FAMILY_SERVICE_TRUST_DATA = {
    "min_threshold": "500万元（部分100万起）",
    "annual_fee_rate": "0.2%-0.5%",
    "setup_fee": "20-50万元",
    "typical_duration": "中长期(10-30年)",
    "core_services": ["养老金分配", "子女教育金管理", "医疗费用管理", "房产事务管理"],

    "source": "信托行业公开资料(2025)",
}


# ==================== 法律法规引用 ====================
LEGAL_REFERENCES = {
    "civil_code_1062": {
        "title": "《民法典》第1062条",
        "content": "夫妻在婚姻关系存续期间所得的继承或者受赠的财产，为夫妻共同财产",
        "impact": "子女继承的财产默认属于夫妻共同财产，离婚时配偶可主张分割",
        "countermeasure": "通过家族信托设定独立受益权，明确受益权不属于夫妻共同财产",
    },
    "trust_law_15": {
        "title": "《信托法》第15条",
        "content": "信托财产与委托人未设立信托的其他财产相区别。委托人死亡或被宣告破产时，"
                   "信托财产不属于其遗产或清算财产",
        "impact": "信托一旦合法设立，信托财产即独立于委托人个人财产，具有破产隔离效力",
        "countermeasure": "企业主应在经营状况良好时提前设立信托，实现资产隔离",
    },
    "trust_law_16": {
        "title": "《信托法》第16条",
        "content": "信托财产与属于受托人所有的财产相区别，不得归入受托人的固有财产或者成为"
                   "固有财产的一部分",
        "impact": "信托财产受双重保护——既独立于委托人，也独立于受托人",
    },
    "insurance_law_42": {
        "title": "《保险法》第42条",
        "content": "被保险人死亡后，没有指定受益人或受益人指定不明的，保险金作为被保险人的遗产；"
                   "指定了受益人的，保险金不作为被保险人的遗产",
        "impact": "明确指定受益人的保险金不纳入遗产，可避免继承纠纷和债务追索",
        "countermeasure": "所有保单务必明确指定受益人，并定期复核",
    },
    "civil_code_1153": {
        "title": "《民法典》第1153条",
        "content": "遗产分割时，应当保留胎儿的继承份额",
        "impact": "遗产分割需考虑特殊继承人权益",
    },
}


# ==================== 中信信托典型案例库 ====================
# 来源：中信信托学习案例集（2026年1月）
CITIC_TRUST_CASES = {
    "case_1_asset_frozen": {
        "title": "股权与保单被冻结后无法设立信托",
        "key_lesson": "信托是'防火墙'必须在'火起之前'修建，不能作为'消防队'",
        "core_principle": "资产隔离功能具有'事前防范'性质，必须在资产面临法律风险之前设立",
        "warning": "资产被冻结后再设立信托，属于'事后补救'，在法律上无法实现风险隔离",
    },
    "case_2_marriage_protection": {
        "title": "规避子女婚变析产与特殊目的婚姻",
        "key_lesson": "信托受益权独立性条款可从根本上堵住婚变析产的法律漏洞",
        "core_clause": "受益人根据信托合同享有的信托受益权及因此所获财产属于个人财产，不属于夫妻共同财产",
        "mechanism_1": "受益权独立性条款：财产性质从'继承所得'变为'个人财产'",
        "mechanism_2": "受益人流转规则：可约定受益人身故后受益权流转给指定人员而非配偶",
        "mechanism_3": "灵活分配条款：分期给付、条件给付，避免一次性给付风险",
    },
    "case_3_enterprise_isolation": {
        "title": "企业家大额保单转入信托实现资产隔离",
        "key_lesson": "用极小成本为巨额资产购买法律'防火墙'",
        "example": "2.16亿保单通过追加100万现金装入2.0模式，年管理费约5000元",
        "core_benefit": "保单所有权转移至信托后，不再属于个人可执行财产，债权人无法追索",
        "cost_benefit": "100万撬动2.16亿资产隔离",
    },
    "case_4_civil_servant": {
        "title": "公务员身份客户的严格审查",
        "key_lesson": "保单作为'合规媒介'，降低信托公司直接承接敏感客户的风险",
        "principle": "审查严格程度与委托人身份、资产类型、资金来源复杂度高度相关",
        "solution": "以保单资产替代现金资产，将审查责任部分转移给保险公司",
    },
    "case_5_confidential_distribution": {
        "title": "信托实现'信息保密'与'背靠背'分配",
        "key_lesson": "信托是解决不均等分配引发家庭矛盾的唯一有效工具",
        "mechanism": "为每个受益人制定彼此独立、互不知情的信托利益分配册",
        "advantage": "从信息源头上消灭比较和攀比的可能性",
        "legal_protection": "信托合同效力优先于法定继承，子女无法通过诉讼推翻分配结果",
    },
    "case_6_behavior_incentive": {
        "title": "山东淄博生育激励信托",
        "key_lesson": "信托可将财富的'分配权'升维为对受益人的'行为引导权'",
        "example": "设立1088万×3的'生育祝福金'条款，成功促使儿媳怀孕",
        "application": "生育祝福金、婚姻和谐奖励金、入学奖励金等正向激励条款",
        "value": "财富不仅是'保险箱'，更是引导下一代幸福人生的'定向能量包'",
    },
}


# ==================== 信托核心功能说明 ====================
TRUST_CORE_FUNCTIONS = {
    "asset_isolation": {
        "name": "资产隔离",
        "description": "信托财产独立于委托人个人财产，具有破产隔离效力",
        "legal_basis": "《信托法》第15条",
        "timing": "必须在资产'干净'、未被司法限制时设立",
        "key_point": "事前防范，非事后补救",
    },
    "directional_inheritance": {
        "name": "定向传承",
        "description": "通过合同条款固化委托人意志，实现财富定向流转",
        "advantage_vs_will": "执行依据是合同条款，不需要全体继承人同意",
        "advantage_vs_prenup": "无需受益人事先同意，避免情感伤害和家庭矛盾",
    },
    "information_privacy": {
        "name": "信息保密",
        "description": "背靠背分配，受益人彼此不知晓分配比例",
        "benefit": "避免因分配不均引发的家庭矛盾",
    },
    "behavior_guidance": {
        "name": "行为引导",
        "description": "通过分配条款设计正向激励机制",
        "examples": ["生育祝福金", "教育奖励金", "创业支持金", "婚姻和谐奖励"],
    },
}


# ==================== 行业标准参考 ====================
INDUSTRY_STANDARDS = {
    "life_insurance_coverage": "家庭年收入的10-20倍",
    "critical_illness_coverage": "年收入的3-5倍，最低50万元",
    "education_domestic": "本科4年约40-60万元",
    "education_international": "本科4年约150-300万元（含生活费）",
    "retirement_monthly_expense": "退休前月支出的70-80%",
    "life_expectancy": "85岁",
    "premium_budget_ratio": "家庭年收入的10-15%",
    "critical_illness_cost": "50-100万元（含后续康复）",
    "recovery_income_loss": "2-3年无法全职工作",

    "wealth_decay_stats": {
        "second_generation_shrink": "70%家族财富在第二代缩水",
        "third_generation_gone": "90%家族财富在第三代消失",
        "source": "全球家族企业研究（Williams & Preisser）",
    },
}


# ==================== 高净值客户资产配置基准 ====================
# 来源：2025胡润金融投资白皮书 + 2026中国银行高净值白皮书 + 招商银行私人银行报告
HNW_ASSET_BENCHMARK = {
    # 资产配置比例基准（千万级高净值客户参考）
    "allocation": {
        "fixed_income": {
            "name": "固定收益类",
            "ratio": "15%",
            "range": "10%-20%",
            "description": "银行存款、国债、高评级债券基金",
            "purpose": "流动性储备与本金安全",
        },
        "equity": {
            "name": "权益类资产",
            "ratio": "20%",
            "range": "15%-30%",
            "description": "股票、股票型基金、私募股权",
            "purpose": "财富增值与通胀对冲",
        },
        "real_estate": {
            "name": "不动产",
            "ratio": "25%",
            "range": "20%-35%",
            "description": "住宅、商业地产、REITs",
            "purpose": "价值储藏与租金收益",
        },
        "insurance": {
            "name": "保险类资产",
            "ratio": "25%",
            "range": "20%-30%",
            "description": "终身寿险、年金险、增额终身寿",
            "purpose": "风险保障与财富传承",
        },
        "alternative": {
            "name": "另类投资",
            "ratio": "15%",
            "range": "10%-20%",
            "description": "私募基金、艺术品、黄金、海外配置",
            "purpose": "风险分散与收益增强",
        },
    },

    # 不同资产级别的配置差异
    "by_wealth_level": {
        "level_1000w": {
            "name": "千万级 (1000万-5000万)",
            "fixed_income": "20%",
            "equity": "20%",
            "real_estate": "30%",
            "insurance": "20%",
            "alternative": "10%",
        },
        "level_5000w": {
            "name": "五千万级 (5000万-1亿)",
            "fixed_income": "15%",
            "equity": "22%",
            "real_estate": "25%",
            "insurance": "25%",
            "alternative": "13%",
        },
        "level_1y": {
            "name": "亿元级 (1亿以上)",
            "fixed_income": "12%",
            "equity": "25%",
            "real_estate": "20%",
            "insurance": "25%",
            "alternative": "18%",
        },
    },

    # 关键配置指标
    "key_metrics": {
        "insurance_premium_ratio": "年收入的10%-15%",
        "life_coverage": "年收入的10-20倍",
        "critical_illness": "年收入的3-5倍 (最低50万)",
        "emergency_fund": "6-12个月家庭支出",
        "overseas_ratio": "总资产的15%-25%",
        "trust_planning_age": "建议45岁前开始规划",
    },

    # 企业主特殊配置建议
    "enterprise_owner_adjustment": {
        "description": "企业主因经营风险较高，应提高保险和信托资产比例",
        "insurance_ratio_add": "+5%-10%",
        "equity_ratio_reduce": "-5%-10%",
        "key_focus": ["资产隔离", "企业债务风险防范", "家企分离"],
    },

    "source": "2025胡润金融投资白皮书/2026中国银行高净值白皮书/招商银行私人银行报告",
    "update_date": "2026-02",
}


# ==================== 数据来源汇总（用于报告附录） ====================
DATA_SOURCES_SUMMARY = [
    {
        "name": "2024胡润财富报告",
        "publisher": "胡润研究院",
        "date": "2025年2月",
        "url": "https://www.hurun.net",
        "usage": "高净值家庭数量、地域分布、构成比例",
    },
    {
        "name": "2026中国高净值人群财富管理白皮书",
        "publisher": "中国银行",
        "date": "2026年1月",
        "usage": "境外资产配置、服务偏好、AI接受度",
    },
    {
        "name": "2025中国高净值人群金融投资需求与趋势白皮书",
        "publisher": "胡润百富",
        "date": "2025年12月",
        "usage": "保险工具使用率、年均保费、传承规划比例",
    },
    {
        "name": "2025中国私人银行业发展报告",
        "publisher": "新浪财经/中国银行业协会",
        "date": "2026年1月",
        "usage": "家族信托规模9500亿、保险金信托规模4200亿",
    },
    {
        "name": "中信信托学习案例集",
        "publisher": "中信信托",
        "date": "2026年1月",
        "usage": "信托典型应用场景、风险隔离案例、分配条款设计",
    },
    {
        "name": "相关法律法规",
        "publisher": "全国人大常委会",
        "date": "现行有效",
        "usage": "《民法典》《信托法》《保险法》相关条款",
    },
]


def get_prompt_data_context() -> str:
    """生成供Prompt注入的数据上下文字符串"""
    return f"""【2025-2026年度市场参考数据（更新至2026年2月）】
- 中国千万资产高净值家庭{HNW_STATS['hnw_households_1000w']}，高净值人群{HNW_STATS['hnw_population_1000w']}（{HNW_STATS['source']}）
- 亿元资产超高净值家庭{HNW_STATS['hnw_households_1y']}
- 高净值人群中企业主占比{HNW_STATS['enterprise_owner_pct']}
- 未来10年预计{HNW_STATS['wealth_succession_10yr']}财富传承，30年内{HNW_STATS['wealth_succession_30yr']}
- {HNW_BEHAVIOR['insurance_as_tool_pct']}高净值人群将保险作为财富传承工具，年均保费支出{HNW_BEHAVIOR['insurance_annual_premium_avg']}
- {HNW_BEHAVIOR['trust_consideration_pct']}考虑通过家族信托实现资产隔离与传承
- {HNW_BEHAVIOR['overseas_asset_pct']}的人群配置境外资产，平均占总资产{HNW_BEHAVIOR['overseas_asset_ratio']}

【信托产品参考（2025年Q3数据）】
- 保险金信托：市场规模{INSURANCE_TRUST_DATA['total_scale']}，设立门槛{INSURANCE_TRUST_DATA['threshold_range']}，年管理费{INSURANCE_TRUST_DATA['annual_fee_rate']}
- 家族信托：市场规模{FAMILY_TRUST_DATA['total_scale']}，设立门槛{FAMILY_TRUST_DATA['min_threshold']}起，年管理费{FAMILY_TRUST_DATA['annual_fee_rate']}
- 家庭服务信托：设立门槛{FAMILY_SERVICE_TRUST_DATA['min_threshold']}，年管理费{FAMILY_SERVICE_TRUST_DATA['annual_fee_rate']}
- 2.0模式：{INSURANCE_TRUST_DATA['mode_2_description']}，{INSURANCE_TRUST_DATA['mode_2_cash_requirement']}

【信托核心功能】
- 资产隔离：{TRUST_CORE_FUNCTIONS['asset_isolation']['description']}（{TRUST_CORE_FUNCTIONS['asset_isolation']['key_point']}）
- 定向传承：{TRUST_CORE_FUNCTIONS['directional_inheritance']['description']}
- 信息保密：{TRUST_CORE_FUNCTIONS['information_privacy']['description']}
- 行为引导：{TRUST_CORE_FUNCTIONS['behavior_guidance']['description']}

【关键法律依据】
- {LEGAL_REFERENCES['civil_code_1062']['title']}：{LEGAL_REFERENCES['civil_code_1062']['content']}
- {LEGAL_REFERENCES['trust_law_15']['title']}：信托财产独立于委托人破产财产，具有破产隔离效力
- {LEGAL_REFERENCES['insurance_law_42']['title']}：指定受益人的保险金不作为被保险人遗产

【财富传承警示数据】
- {INDUSTRY_STANDARDS['wealth_decay_stats']['second_generation_shrink']}
- {INDUSTRY_STANDARDS['wealth_decay_stats']['third_generation_gone']}

【典型案例提示（来源：中信信托）】
- 资产隔离须"事前防范"：{CITIC_TRUST_CASES['case_1_asset_frozen']['key_lesson']}
- 婚变析产防护：{CITIC_TRUST_CASES['case_2_marriage_protection']['core_clause']}
- 企业家资产保全：{CITIC_TRUST_CASES['case_3_enterprise_isolation']['key_lesson']}"""
