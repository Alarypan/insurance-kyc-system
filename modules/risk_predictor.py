"""
风险情景预测模块
基于客户画像和缺口分析，预测风险情景的财务影响
包含传统三大情景 + 高净值专属情景（企业债务危机、财富传承失败）
"""

from typing import Dict, Any, Optional
from datetime import datetime
from modules.data_references import LEGAL_REFERENCES, INDUSTRY_STANDARDS


def safe_float(value, default=0) -> float:
    """安全转换为浮点数"""
    if value is None or value == "" or value == "—" or value == "null":
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def safe_int(value, default=0) -> int:
    """安全转换为整数"""
    if value is None or value == "" or value == "—" or value == "null":
        return default
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return default


class RiskPredictor:
    """风险情景预测器"""

    def __init__(self):
        # 行业标准参数
        self.params = {
            'critical_illness_treatment_min': 50,  # 重疾治疗费用最低估算（万元）
            'critical_illness_treatment_max': 100,  # 重疾治疗费用最高估算（万元）
            'recovery_period_years': 3,  # 重疾康复期（年）
            'inflation_rate': 0.03,  # 年通胀率
            'life_expectancy': 85,  # 预期寿命
            'retirement_expense_ratio': 0.7,  # 退休后支出比例
            'income_loss_ratio_death': 0.8,  # 身故后收入损失比例
            'education_cost_increase_rate': 0.05,  # 教育费用年增长率
        }

    def predict_all_scenarios(self, stage1: Dict, stage2: Dict) -> Dict[str, Any]:
        """
        预测所有风险情景
        
        Args:
            stage1: 第一阶段分析结果（客户画像）
            stage2: 第二阶段分析结果（缺口分析，含hnw_risk_assessment）
            
        Returns:
            风险情景的完整预测结果（含高净值专属情景）
        """
        result = {
            'scenario_death': self.predict_death_scenario(stage1, stage2),
            'scenario_critical_illness': self.predict_critical_illness_scenario(stage1, stage2),
            'scenario_no_action': self.predict_no_action_scenario(stage1, stage2),
            'health_scores': self.calculate_health_scores(stage1, stage2),
            'risk_impact_matrix': self.calculate_risk_impact_matrix(stage1, stage2),
            'cashflow_projection': self.generate_cashflow_projection(stage1, stage2),
        }

        # 高净值专属情景
        enterprise_crisis = self.predict_enterprise_crisis(stage1, stage2)
        if enterprise_crisis.get('applicable'):
            result['scenario_enterprise_crisis'] = enterprise_crisis

        inheritance_failure = self.predict_inheritance_failure(stage1, stage2)
        if inheritance_failure.get('applicable'):
            result['scenario_inheritance_failure'] = inheritance_failure

        return result

    def predict_death_scenario(self, stage1: Dict, stage2: Dict) -> Dict[str, Any]:
        """
        预测家庭经济支柱身故情景
        
        分析维度：
        1. 直接财务影响
        2. 月收入损失
        3. 家庭财务可持续月数
        4. 生活水平下降幅度
        5. 各项支出受影响程度
        """
        # 提取基础数据
        income = self._get_annual_income(stage1, stage2)
        monthly_income = income / 12
        monthly_expense = self._estimate_monthly_expense(stage1, stage2)
        total_liabilities = self._get_total_liabilities(stage1, stage2)
        liquid_assets = self._get_liquid_assets(stage1)
        
        # 计算月收入损失（假设主要收入者贡献80%收入）
        monthly_income_loss = monthly_income * self.params['income_loss_ratio_death']
        
        # 计算直接财务影响
        children_support = self._calculate_children_support_cost(stage1)
        elderly_support = self._calculate_elderly_support_cost(stage1)
        family_reserve = monthly_expense * 12 * 5  # 5年家庭支出
        
        immediate_impact = total_liabilities + children_support + elderly_support + family_reserve
        
        # 计算可持续月数
        monthly_gap = monthly_expense - (monthly_income - monthly_income_loss)
        if monthly_gap > 0:
            sustainability_months = liquid_assets / monthly_gap if monthly_gap > 0 else 999
        else:
            sustainability_months = 999  # 无缺口
        
        # 计算生活水平下降幅度
        if sustainability_months < 12:
            living_decline = 60  # 严重下降
            decline_level = "严重"
        elif sustainability_months < 36:
            living_decline = 40
            decline_level = "明显"
        elif sustainability_months < 60:
            living_decline = 25
            decline_level = "中等"
        else:
            living_decline = 10
            decline_level = "轻微"
        
        # 各项支出影响评估
        expense_impacts = self._evaluate_expense_impacts(stage1, living_decline)
        
        # 生成情景描述
        description = self._generate_death_scenario_description(
            monthly_income_loss, sustainability_months, living_decline, 
            children_support > 0, elderly_support > 0
        )
        
        return {
            'immediate_financial_impact': round(immediate_impact, 1),
            'monthly_income_loss': round(monthly_income_loss, 2),
            'family_financial_sustainability': min(int(sustainability_months), 999),
            'living_standard_decline': living_decline,
            'decline_level': decline_level,
            'expense_impacts': expense_impacts,
            'scenario_description': description,
            'impact_scores': {
                '家庭收入': min(10, int(living_decline / 6)),
                '生活水平': min(10, int(living_decline / 6)),
                '子女教育': 8 if children_support > 0 else 3,
                '父母赡养': 7 if elderly_support > 0 else 2,
                '资产安全': 6 if total_liabilities > 0 else 3,
                '心理压力': 9,
            }
        }

    def predict_critical_illness_scenario(self, stage1: Dict, stage2: Dict) -> Dict[str, Any]:
        """
        预测罹患重疾情景
        
        分析维度：
        1. 治疗费用估算
        2. 康复期收入损失
        3. 储蓄消耗速度
        4. 债务风险
        """
        income = self._get_annual_income(stage1, stage2)
        liquid_assets = self._get_liquid_assets(stage1)
        monthly_expense = self._estimate_monthly_expense(stage1, stage2)
        total_liabilities = self._get_total_liabilities(stage1, stage2)
        
        # 治疗费用估算（取中间值）
        treatment_cost = (self.params['critical_illness_treatment_min'] + 
                         self.params['critical_illness_treatment_max']) / 2
        
        # 康复期收入损失
        recovery_years = self.params['recovery_period_years']
        income_loss = income * recovery_years * 0.7  # 假设康复期只能维持30%收入
        
        # 总财务冲击
        total_impact = treatment_cost + income_loss
        
        # 储蓄消耗速度（月）
        monthly_deficit = monthly_expense + treatment_cost / (recovery_years * 12)
        if liquid_assets > 0:
            depletion_months = liquid_assets / monthly_deficit
        else:
            depletion_months = 0
        
        # 债务风险评估
        if total_liabilities > liquid_assets:
            debt_risk = "高风险：负债超过流动资产，可能面临资产被迫变现"
            debt_risk_level = "高"
        elif total_liabilities > liquid_assets * 0.5:
            debt_risk = "中等风险：负债较高，需要合理安排偿还计划"
            debt_risk_level = "中"
        else:
            debt_risk = "风险可控：负债在合理范围内"
            debt_risk_level = "低"
        
        # 生成情景描述
        description = f"若罹患重大疾病，预计治疗费用约{treatment_cost:.0f}万元，" \
                     f"康复期{recovery_years}年内收入损失约{income_loss:.0f}万元。" \
                     f"现有储蓄预计可支撑{depletion_months:.0f}个月，{debt_risk}"
        
        return {
            'treatment_cost_estimate': round(treatment_cost, 1),
            'recovery_period_months': recovery_years * 12,
            'income_loss_during_recovery': round(income_loss, 1),
            'total_financial_impact': round(total_impact, 1),
            'savings_depletion_months': round(depletion_months, 0),
            'debt_risk_assessment': debt_risk,
            'debt_risk_level': debt_risk_level,
            'scenario_description': description,
            'impact_scores': {
                '家庭收入': 7,
                '生活水平': 6,
                '子女教育': 5,
                '父母赡养': 5,
                '资产安全': 7 if debt_risk_level == "高" else 4,
                '心理压力': 8,
            }
        }

    def predict_no_action_scenario(self, stage1: Dict, stage2: Dict) -> Dict[str, Any]:
        """
        预测不采取改善措施的10年后情景
        
        分析维度：
        1. 保障缺口的复利扩大
        2. 退休后生活水平预测
        3. 子女教育妥协程度
        4. 总体风险敞口
        """
        income = self._get_annual_income(stage1, stage2)
        
        # 获取当前缺口
        life_gap = safe_float(stage2.get('life_insurance_gap', {}).get('gap', 0))
        critical_gap = safe_float(stage2.get('critical_illness_gap', {}).get('gap', 0))
        education_gap = safe_float(stage2.get('education_fund_gap', {}).get('total_gap', 0))
        retirement_gap = safe_float(stage2.get('retirement_fund_gap', {}).get('gap', 0))
        
        # 10年后缺口预测（考虑通胀）
        inflation_factor = (1 + self.params['inflation_rate']) ** 10
        
        projected_gaps = {
            '寿险缺口': round(life_gap * inflation_factor, 0),
            '重疾缺口': round(critical_gap * inflation_factor, 0),
            '教育金缺口': round(education_gap * (1 + self.params['education_cost_increase_rate']) ** 10, 0),
            '养老金缺口': round(retirement_gap * inflation_factor * 1.5, 0),  # 养老金缺口增长更快
        }
        
        total_current_gap = life_gap + critical_gap + education_gap + retirement_gap
        total_projected_gap = sum(projected_gaps.values())
        gap_expansion_rate = (total_projected_gap / total_current_gap - 1) * 100 if total_current_gap > 0 else 0
        
        # 退休后生活水平预测
        retirement_gap_data = stage2.get('retirement_fund_gap', {})
        retirement_need = safe_float(retirement_gap_data.get('total_retirement_need', 0))
        current_savings = safe_float(retirement_gap_data.get('current_retirement_savings', 0))
        
        if retirement_need > 0:
            coverage_ratio = (current_savings / retirement_need) * 100
            if coverage_ratio < 30:
                retirement_living = "严重不足：可能仅能维持基本生活"
                retirement_level = "低"
            elif coverage_ratio < 60:
                retirement_living = "明显不足：生活品质将显著下降"
                retirement_level = "中低"
            elif coverage_ratio < 80:
                retirement_living = "略有不足：需要调整生活预期"
                retirement_level = "中"
            else:
                retirement_living = "基本充足：可维持当前生活水平"
                retirement_level = "良好"
        else:
            retirement_living = "数据不足，无法准确评估"
            retirement_level = "待评估"
        
        # 子女教育妥协程度
        education_gap_data = stage2.get('education_fund_gap', {})
        if education_gap_data.get('applicable') and education_gap > 0:
            if education_gap > income * 3:
                education_compromise = "可能需要显著降低教育期望，如放弃国际教育计划"
            elif education_gap > income * 1.5:
                education_compromise = "可能需要调整部分教育计划"
            else:
                education_compromise = "影响有限，通过合理规划可以弥补"
        else:
            education_compromise = "暂无教育金规划需求"
        
        # 生成情景描述
        description = f"若在未来10年不采取改善措施，家庭财务缺口将从当前的{total_current_gap:.0f}万元" \
                     f"扩大至约{total_projected_gap:.0f}万元，增幅约{gap_expansion_rate:.0f}%。" \
                     f"退休后生活水平预测：{retirement_living}。"
        
        return {
            'current_total_gap': round(total_current_gap, 0),
            'projected_total_gap': round(total_projected_gap, 0),
            'gap_expansion_rate': round(gap_expansion_rate, 1),
            'gap_expansion_10years': projected_gaps,
            'retirement_living_standard': retirement_living,
            'retirement_level': retirement_level,
            'children_education_compromise': education_compromise,
            'scenario_description': description,
            'impact_scores': {
                '家庭收入': 3,  # 不改善对当前收入影响较小
                '生活水平': 5,
                '子女教育': 7 if education_gap > 0 else 2,
                '父母赡养': 4,
                '资产安全': 6,
                '心理压力': 5,
            }
        }

    def calculate_health_scores(self, stage1: Dict, stage2: Dict) -> Dict[str, float]:
        """
        计算家族财富健康度评分（增强版）
        
        维度：
        1. 资产配置 - 分散度、流动性、跨境配置
        2. 法律架构 - 遗嘱、信托、受益人安排
        3. 风险管理 - 保障充足度、应急储备
        4. 家族治理 - 沟通机制、传承规划
        5. 教育传承 - 教育储备、价值观传递
        6. 资产隔离 - 企业与个人资产分离、信托隔离
        """
        scores = {}
        
        # 1. 资产配置维度（满分5分）
        assets = stage1.get('assets_liabilities', {})
        real_estate = assets.get('real_estate', [])
        financial_assets = assets.get('financial_assets', {})
        
        asset_score = 2.5  # 基础分
        if real_estate:
            asset_score += 0.5
        if financial_assets.get('investments'):
            asset_score += 0.5
        if financial_assets.get('savings'):
            asset_score += 0.5
        net_worth = safe_float(assets.get('net_worth_estimate', 0))
        if net_worth > 500:
            asset_score += 0.5
        # 跨境资产配置（高净值指标）
        wealth_indicators = stage1.get('wealth_indicators', {})
        if wealth_indicators.get('cross_border_assets'):
            asset_score += 0.3  # 有境外资产分散配置
        scores['资产配置'] = min(5, round(asset_score, 1))
        
        # 2. 法律架构维度（满分5分）
        legal_score = 2.0
        profile = stage1.get('client_profile', {})
        succession = stage1.get('succession_indicators', {})
        if profile.get('is_business_owner'):
            legal_score -= 0.5  # 企业主法律架构需求更高
        # 基于传承指标评估
        if succession.get('has_will'):
            legal_score += 1.0
        if succession.get('has_trust'):
            legal_score += 1.5
        trust_awareness = succession.get('trust_awareness', '低')
        if trust_awareness == '高':
            legal_score += 0.5
        scores['法律架构'] = max(1, min(5, round(legal_score, 1)))
        
        # 3. 风险管理维度（满分5分）
        risk_score = 2.0
        life_gap = stage2.get('life_insurance_gap', {})
        critical_gap = stage2.get('critical_illness_gap', {})
        
        life_current = safe_float(life_gap.get('current_coverage', 0))
        life_recommended = safe_float(life_gap.get('recommended_coverage', 0))
        if life_recommended > 0:
            life_coverage_ratio = life_current / life_recommended
            risk_score += life_coverage_ratio * 1.5
        
        critical_current = safe_float(critical_gap.get('current_coverage', 0))
        critical_recommended = safe_float(critical_gap.get('recommended_coverage', 0))
        if critical_recommended > 0:
            critical_coverage_ratio = critical_current / critical_recommended
            risk_score += critical_coverage_ratio * 1.5
        
        scores['风险管理'] = max(1, min(5, round(risk_score, 1)))
        
        # 4. 家族治理维度（满分5分）
        governance_score = 2.5
        family = stage1.get('family_structure', {})
        
        if family.get('spouse'):
            governance_score += 0.5
        children = family.get('children', [])
        if children:
            if len(children) > 1:
                governance_score -= 0.5  # 多子女家庭治理复杂度更高
            else:
                governance_score += 0.5
        # 传承规划成熟度加成
        hnw_assessment = stage2.get('hnw_risk_assessment', {})
        inheritance_analysis = hnw_assessment.get('inheritance_risk_analysis', {})
        maturity = safe_float(inheritance_analysis.get('inheritance_planning_maturity', 0))
        governance_score += maturity * 0.3  # 0-5分映射为0-1.5加成
        scores['家族治理'] = max(1, min(5, round(governance_score, 1)))
        
        # 5. 教育传承维度（满分5分）
        education_score = 3.0
        education_gap = stage2.get('education_fund_gap', {})
        
        if education_gap.get('applicable'):
            total_gap = safe_float(education_gap.get('total_gap', 0))
            if total_gap == 0:
                education_score = 4.5
            elif total_gap < 50:
                education_score = 3.5
            elif total_gap < 100:
                education_score = 2.5
            else:
                education_score = 1.5
        
        scores['教育传承'] = max(1, min(5, round(education_score, 1)))
        
        # 6. 资产隔离维度（满分5分，替代原社会责任维度，更具实用价值）
        isolation_score = 3.0  # 基础分（无特殊隔离需求的客户默认中等）
        isolation_analysis = hnw_assessment.get('asset_isolation_analysis', {})
        
        # 有企业主身份但无隔离措施，扣分
        is_business_owner = profile.get('is_business_owner')
        risk_signals = stage1.get('risk_signals', {})

        if is_business_owner:
            isolation_score -= 1.0  # 企业主本身有更高隔离需求
            # 资产混同情况
            mixing_severity = isolation_analysis.get('asset_mixing_severity', '不适用')
            if mixing_severity == '高':
                isolation_score -= 1.0
            elif mixing_severity == '中':
                isolation_score -= 0.5
            # 个人担保
            if wealth_indicators.get('personal_guarantee') or risk_signals.get('asset_mixing') == '有':
                isolation_score -= 0.5
        
        # 有信托等隔离工具加分
        current_tools = isolation_analysis.get('current_isolation_tools', '无')
        if current_tools and current_tools not in ('无', '不适用'):
            isolation_score += 1.5
        
        scores['资产隔离'] = max(1, min(5, round(isolation_score, 1)))
        
        return scores

    def calculate_risk_impact_matrix(self, stage1: Dict, stage2: Dict) -> Dict[str, Dict]:
        """计算风险情景对各维度的影响矩阵（含高净值专属情景）"""
        death_scenario = self.predict_death_scenario(stage1, stage2)
        illness_scenario = self.predict_critical_illness_scenario(stage1, stage2)
        no_action_scenario = self.predict_no_action_scenario(stage1, stage2)
        
        matrix = {
            'scenario_death': death_scenario.get('impact_scores', {}),
            'scenario_critical_illness': illness_scenario.get('impact_scores', {}),
            'scenario_no_action': no_action_scenario.get('impact_scores', {}),
        }

        enterprise_crisis = self.predict_enterprise_crisis(stage1, stage2)
        if enterprise_crisis.get('applicable'):
            matrix['scenario_enterprise_crisis'] = enterprise_crisis.get('impact_scores', {})

        inheritance_failure = self.predict_inheritance_failure(stage1, stage2)
        if inheritance_failure.get('applicable'):
            matrix['scenario_inheritance_failure'] = inheritance_failure.get('impact_scores', {})

        return matrix

    def generate_cashflow_projection(self, stage1: Dict, stage2: Dict) -> Dict[str, list]:
        """
        生成现金流预测数据（正常vs压力情景）
        
        Returns:
            包含年份、正常现金流、压力现金流的字典
        """
        income = self._get_annual_income(stage1, stage2)
        expense = self._estimate_monthly_expense(stage1, stage2) * 12
        
        current_year = datetime.now().year
        years = list(range(current_year, current_year + 11))
        
        normal_flow = []
        stress_flow = []
        
        for i, year in enumerate(years):
            # 正常情况：收入稳定增长，支出也增长
            normal_income = income * (1.03 ** i)  # 3%年增长
            normal_expense = expense * (1.02 ** i)  # 2%支出增长
            normal_flow.append(round(normal_income - normal_expense, 1))
            
            # 压力情况：第2年发生风险，收入大幅下降
            if i == 0:
                stress_flow.append(round(normal_income - normal_expense, 1))
            elif i == 1:
                # 风险发生年
                stress_income = income * 0.3  # 收入降至30%
                stress_expense = expense * 1.5  # 支出增加50%（治疗等）
                stress_flow.append(round(stress_income - stress_expense, 1))
            else:
                # 逐步恢复
                recovery_ratio = min(1, 0.3 + (i - 1) * 0.15)
                stress_income = income * recovery_ratio * (1.02 ** i)
                stress_expense = expense * (1.02 ** i)
                stress_flow.append(round(stress_income - stress_expense, 1))
        
        return {
            'years': years,
            'normal_flow': normal_flow,
            'stress_flow': stress_flow,
        }

    # ========== 高净值专属情景预测 ==========

    def predict_enterprise_crisis(self, stage1: Dict, stage2: Dict) -> Dict[str, Any]:
        """
        预测企业债务危机情景（高净值企业主专属）
        
        分析维度：
        1. 企业债务对个人资产的追索风险
        2. 个人担保连带责任
        3. 资产混同导致的法人人格否认风险
        4. 现有隔离措施的有效性
        """
        profile = stage1.get('client_profile', {})
        is_business_owner = profile.get('is_business_owner', False)
        
        if not is_business_owner:
            return {'applicable': False}
        
        wealth_indicators = stage1.get('wealth_indicators', {})
        risk_signals = stage1.get('risk_signals', {})
        hnw_assessment = stage2.get('hnw_risk_assessment', {})
        isolation_analysis = hnw_assessment.get('asset_isolation_analysis', {})
        
        # 提取关键数据
        net_worth = safe_float(
            stage1.get('assets_liabilities', {}).get('net_worth_estimate', 0)
        )
        enterprise_debt = safe_float(
            isolation_analysis.get('enterprise_debt_exposure_amount', 0)
        )
        personal_guarantee = safe_float(
            isolation_analysis.get('personal_guarantee_amount', 0)
        )
        
        has_personal_guarantee = wealth_indicators.get('personal_guarantee', False)
        has_asset_mixing = risk_signals.get('asset_mixing') == '有'
        mixing_severity = isolation_analysis.get('asset_mixing_severity', '不适用')
        current_tools = isolation_analysis.get('current_isolation_tools', '无')
        
        # 计算可能被追索的个人资产
        # 企业债务中涉及个人担保的部分 + 资产混同可能导致被追索的部分
        asset_at_risk = personal_guarantee
        if has_asset_mixing or mixing_severity in ('高', '中'):
            # 资产混同情况下，可能导致全部个人资产被追索
            mixing_risk_ratio = 0.8 if mixing_severity == '高' else 0.4
            asset_at_risk = max(asset_at_risk, net_worth * mixing_risk_ratio)
        
        # 保护措施有效性评估
        if current_tools and current_tools not in ('无', '不适用'):
            protection_status = "中"
            protected_ratio = 0.3  # 有部分保护
        else:
            protection_status = "无" if has_personal_guarantee or has_asset_mixing else "弱"
            protected_ratio = 0
        
        # 家庭影响评估
        family = stage1.get('family_structure', {})
        children = family.get('children', [])
        
        family_impacts = []
        if asset_at_risk > net_worth * 0.5:
            family_impacts.append("家庭主要资产面临被冻结或执行风险")
        if children:
            family_impacts.append("子女教育金可能因资产冻结而受影响")
        family_impacts.append("家庭日常生活可能因账户冻结而出现流动性困难")
        if has_personal_guarantee:
            family_impacts.append("个人担保可能导致配偶名下共同财产也被追索")
        
        family_impact_desc = "；".join(family_impacts)
        
        # 风险评分
        risk_key_points = []
        if has_personal_guarantee:
            risk_key_points.append("存在个人连带担保，企业债务可直接追索个人资产")
        if has_asset_mixing:
            risk_key_points.append(f"资产混同程度{mixing_severity}，可能导致法人人格被否认（参见《公司法》第20条）")
        if enterprise_debt > 0:
            risk_key_points.append(f"企业债务暴露约{enterprise_debt:.0f}万元")
        if not risk_key_points:
            risk_key_points.append("企业主身份本身即存在经营风险向家庭传导的可能")
        
        # 建议措施
        recommendations = []
        if has_asset_mixing:
            recommendations.append("立即完善企业与个人财务账户分离")
        if current_tools in ('无', '不适用'):
            recommendations.append("建议通过家族信托实现核心资产的隔离保护（《信托法》第15条）")
            recommendations.append("为家庭成员配置以配偶/子女为投保人的保险产品，降低债务追索风险")
        recommendations.append("定期审视企业担保状况，逐步减少个人担保比例")
        
        # 生成情景描述
        description = (
            f"若企业遭遇债务危机，预计约{asset_at_risk:.0f}万元个人资产面临被追索风险"
            f"（占家庭净资产的{(asset_at_risk/net_worth*100):.0f}%）。" if net_worth > 0 else
            f"若企业遭遇债务危机，个人资产面临被追索风险。"
        )
        description += f"当前保护措施：{protection_status}。{family_impact_desc}。"
        
        return {
            'applicable': True,
            'asset_at_risk': round(asset_at_risk, 0),
            'asset_at_risk_ratio': round(asset_at_risk / net_worth * 100, 1) if net_worth > 0 else 100,
            'enterprise_debt_exposure': round(enterprise_debt, 0),
            'personal_guarantee_amount': round(personal_guarantee, 0),
            'protection_status': protection_status,
            'protected_asset_ratio': round(protected_ratio * 100, 1),
            'family_impact': family_impact_desc,
            'key_risks': risk_key_points,
            'recommendations': recommendations,
            'scenario_description': description,
            'legal_references': [
                LEGAL_REFERENCES['trust_law_15']['title'] + "：" + "信托财产独立于委托人破产财产",
                LEGAL_REFERENCES['insurance_law_42']['title'] + "：" + "指定受益人的保险金不作为遗产",
            ],
            'impact_scores': {
                '家庭收入': 8,
                '生活水平': 7,
                '子女教育': 6 if children else 3,
                '父母赡养': 5,
                '资产安全': 9 if has_personal_guarantee else 7,
                '心理压力': 9,
            }
        }

    def predict_inheritance_failure(self, stage1: Dict, stage2: Dict) -> Dict[str, Any]:
        """
        预测财富传承失败情景（高净值家庭专属）
        
        分析维度：
        1. 婚姻财产风险（子女婚姻导致财富外流）
        2. 代际传承失败（无遗嘱/无信托导致财富缩水）
        3. 家族纠纷风险（多子女分配不均）
        4. 关键人风险（突发身故导致企业/资产管理断层）
        """
        succession = stage1.get('succession_indicators', {})
        wealth_indicators = stage1.get('wealth_indicators', {})
        risk_signals = stage1.get('risk_signals', {})
        family = stage1.get('family_structure', {})
        children = family.get('children', [])
        
        net_worth = safe_float(
            stage1.get('assets_liabilities', {}).get('net_worth_estimate', 0)
        )
        
        # 资产低于300万且无明确传承需求的，不适用
        concern_level = succession.get('inheritance_concern_level', '低')
        if net_worth < 300 and concern_level == '低':
            return {'applicable': False}
        
        hnw_assessment = stage2.get('hnw_risk_assessment', {})
        inheritance_analysis = hnw_assessment.get('inheritance_risk_analysis', {})
        
        # 婚姻财产风险评估
        marriage_risk_score = safe_float(
            inheritance_analysis.get('marriage_property_risk_score', 0)
        )
        children_marriage_risk = succession.get('children_marriage_risk', '无')
        
        # 可能流失或被分割的财富计算
        wealth_at_risk = 0
        trigger_events = []
        prevention_gaps = []
        
        # 1. 婚姻财产外流风险
        if children and (children_marriage_risk == '有' or marriage_risk_score >= 5):
            # 依据民法典1062条，继承所得默认为夫妻共同财产
            inheritance_per_child = net_worth / max(len(children), 1)
            marriage_loss = inheritance_per_child * 0.5  # 离婚分割50%
            wealth_at_risk += marriage_loss * len(children)
            trigger_events.append(
                f"子女婚姻变动——依据《民法典》第1062条，继承所得默认为夫妻共同财产，"
                f"每位子女约{marriage_loss:.0f}万元面临分割风险"
            )
        
        # 2. 无遗嘱继承导致的财富缩水
        has_will = succession.get('has_will', False)
        has_trust = succession.get('has_trust', False)
        if not has_will and not has_trust:
            # 法定继承可能导致财富被非预期继承人分割
            # 加上继承税务成本（虽然中国暂无遗产税，但有相关交易税费）
            inheritance_cost_ratio = 0.15  # 继承过程中的各种税费和损耗
            wealth_at_risk += net_worth * inheritance_cost_ratio
            trigger_events.append("无遗嘱情况下的法定继承——可能导致资产分配不符合意愿，且继承过程中产生约15%的税费损耗")
            prevention_gaps.append("未设立遗嘱或信托，缺乏基本的传承安排")
        
        # 3. 多子女家族纠纷
        if len(children) > 1:
            trigger_events.append("多子女家庭的继承纷争——缺乏明确的分配方案可能导致家族矛盾")
            if not has_will and not has_trust:
                prevention_gaps.append("多子女家庭未设立分配方案，纠纷风险较高")
        
        # 4. 关键人突发风险
        key_person_risk = risk_signals.get('key_person_risk', '低')
        profile = stage1.get('client_profile', {})
        if key_person_risk in ('高', '中') or profile.get('is_business_owner'):
            trigger_events.append("关键人突发意外——企业经营可能中断，家族资产管理出现真空期")
            if key_person_risk == '高':
                wealth_at_risk += net_worth * 0.3  # 企业价值可能大幅缩水
        
        # 5. 代际财富衰减统计
        generation_loss = INDUSTRY_STANDARDS['wealth_decay_stats']
        trigger_events.append(
            f"代际财富自然衰减——全球数据显示{generation_loss['second_generation_shrink']}，"
            f"{generation_loss['third_generation_gone']}"
        )
        
        # 传承规划成熟度
        maturity = safe_float(inheritance_analysis.get('inheritance_planning_maturity', 0))
        if maturity <= 1:
            prevention_gaps.append("传承规划成熟度极低，几乎无任何系统性安排")
        elif maturity <= 3:
            prevention_gaps.append("传承规划仍处于初级阶段，缺乏信托等核心工具")
        
        if not prevention_gaps:
            prevention_gaps.append("传承规划尚有优化空间，可考虑引入信托工具增强保护力度")
        
        # 建议措施
        recommendations = []
        if not has_will:
            recommendations.append("尽快设立遗嘱，明确资产分配意愿")
        if not has_trust and net_worth >= 500:
            recommendations.append("考虑设立家族信托或保险金信托，实现资产的定向传承与婚姻财产保护")
        if children_marriage_risk == '有':
            recommendations.append("通过信托受益权设计，确保传承给子女的财产不因婚变而流失（可约定受益权不属于夫妻共同财产）")
        if len(children) > 1:
            recommendations.append("制定明确的家族财富分配方案，减少代际纷争风险")
        
        # 生成情景描述
        description = (
            f"在当前传承安排下，预计约{wealth_at_risk:.0f}万元家族财富面临流失或被分割风险"
            f"（占家庭净资产的{(wealth_at_risk/net_worth*100):.0f}%）。" if net_worth > 0 else
            f"在当前传承安排下，家族财富面临流失或被分割风险。"
        )
        description += f"传承规划成熟度评分{maturity:.0f}/5分。"
        if trigger_events:
            description += f"主要风险触发事件包括：{'、'.join(t.split('——')[0] for t in trigger_events[:3])}等。"
        
        return {
            'applicable': True,
            'wealth_at_risk': round(wealth_at_risk, 0),
            'wealth_at_risk_ratio': round(wealth_at_risk / net_worth * 100, 1) if net_worth > 0 else 100,
            'marriage_property_risk_score': marriage_risk_score,
            'inheritance_planning_maturity': maturity,
            'trigger_events': trigger_events,
            'prevention_gaps': prevention_gaps,
            'recommendations': recommendations,
            'scenario_description': description,
            'legal_references': [
                LEGAL_REFERENCES['civil_code_1062']['title'] + "：" + LEGAL_REFERENCES['civil_code_1062']['content'],
                LEGAL_REFERENCES['trust_law_15']['title'] + "：" + "信托财产独立于委托人破产财产",
                LEGAL_REFERENCES['insurance_law_42']['title'] + "：" + "指定受益人的保险金不纳入遗产",
            ],
            'impact_scores': {
                '家庭收入': 4,
                '生活水平': 5,
                '子女教育': 6 if children else 3,
                '父母赡养': 3,
                '资产安全': 8 if marriage_risk_score >= 5 else 6,
                '心理压力': 7,
            }
        }

    # ========== 辅助方法 ==========
    
    def _get_annual_income(self, stage1: Dict, stage2: Dict) -> float:
        """获取年收入"""
        # 优先从stage2获取
        basis = stage2.get('analysis_basis', {})
        income = safe_float(basis.get('annual_income', 0))
        
        if income == 0:
            # 从stage1获取
            income_sources = stage1.get('income_sources', {})
            income = safe_float(income_sources.get('annual_income_estimate', 0))
        
        return max(income, 30)  # 最低假设30万

    def _estimate_monthly_expense(self, stage1: Dict, stage2: Dict) -> float:
        """估算月支出"""
        basis = stage2.get('analysis_basis', {})
        annual_expense = safe_float(basis.get('annual_expense', 0))
        
        if annual_expense > 0:
            return annual_expense / 12
        
        # 根据收入估算（假设支出为收入的60%）
        income = self._get_annual_income(stage1, stage2)
        return income * 0.6 / 12

    def _get_total_liabilities(self, stage1: Dict, stage2: Dict) -> float:
        """获取总负债"""
        basis = stage2.get('analysis_basis', {})
        liabilities = safe_float(basis.get('total_liabilities', 0))
        
        if liabilities == 0:
            assets = stage1.get('assets_liabilities', {})
            liabilities_data = assets.get('liabilities', {})
            mortgage = safe_float(liabilities_data.get('mortgage_total', 0))
            car_loan = safe_float(liabilities_data.get('car_loan', 0))
            other = safe_float(liabilities_data.get('other_debts', 0))
            liabilities = mortgage + car_loan + other
        
        return liabilities

    def _get_liquid_assets(self, stage1: Dict) -> float:
        """获取流动资产"""
        assets = stage1.get('assets_liabilities', {})
        financial = assets.get('financial_assets', {})
        
        # 存款和投资视为较高流动性资产
        savings_str = str(financial.get('savings', '0'))
        investments_str = str(financial.get('investments', '0'))
        
        # 尝试从字符串中提取数字
        savings = self._extract_number(savings_str)
        investments = self._extract_number(investments_str) * 0.7  # 投资按70%流动性计算
        
        return savings + investments

    def _extract_number(self, text: str) -> float:
        """从文本中提取数字"""
        if not text:
            return 0
        import re
        numbers = re.findall(r'[\d.]+', str(text))
        if numbers:
            try:
                return float(numbers[0])
            except ValueError:
                return 0
        return 0

    def _calculate_children_support_cost(self, stage1: Dict) -> float:
        """计算子女抚养成本"""
        family = stage1.get('family_structure', {})
        children = family.get('children', [])
        
        if not children:
            return 0
        
        total_cost = 0
        for child in children:
            age = safe_int(child.get('age', 10))
            years_to_adult = max(0, 22 - age)  # 假设22岁成年
            
            education_plan = child.get('education_plan', '国内')
            if '国际' in str(education_plan):
                annual_cost = 30  # 国际教育年均30万
            else:
                annual_cost = 10  # 国内教育年均10万
            
            total_cost += years_to_adult * annual_cost
        
        return total_cost

    def _calculate_elderly_support_cost(self, stage1: Dict) -> float:
        """计算父母赡养成本"""
        family = stage1.get('family_structure', {})
        parents = family.get('parents', {})
        
        if not parents or not parents.get('need_support'):
            return 0
        
        # 假设父母需要赡养15年，每年10万
        return 15 * 10

    def _evaluate_expense_impacts(self, stage1: Dict, living_decline: float) -> Dict[str, str]:
        """评估各项支出受影响程度"""
        family = stage1.get('family_structure', {})
        children = family.get('children', [])
        parents = family.get('parents', {})
        
        impacts = {}
        
        # 日常生活
        if living_decline >= 50:
            impacts['日常生活'] = "需大幅压缩，可能影响基本生活质量"
        elif living_decline >= 30:
            impacts['日常生活'] = "需要明显调整，减少非必要支出"
        else:
            impacts['日常生活'] = "略有影响，通过合理调整可维持"
        
        # 子女教育
        if children:
            if living_decline >= 50:
                impacts['子女教育'] = "可能需要放弃较高教育规划"
            elif living_decline >= 30:
                impacts['子女教育'] = "需要调整教育预期和计划"
            else:
                impacts['子女教育'] = "影响有限，可继续执行原计划"
        
        # 父母赡养
        if parents and parents.get('need_support'):
            if living_decline >= 50:
                impacts['父母赡养'] = "可能需要降低赡养标准"
            else:
                impacts['父母赡养'] = "基本可以维持赡养责任"
        
        # 房贷还款
        assets = stage1.get('assets_liabilities', {})
        real_estate = assets.get('real_estate', [])
        has_mortgage = any(prop.get('has_mortgage') for prop in real_estate if isinstance(prop, dict))
        
        if has_mortgage:
            if living_decline >= 50:
                impacts['房贷还款'] = "可能面临还款压力，需与银行协商"
            elif living_decline >= 30:
                impacts['房贷还款'] = "还款压力增大，需要优化支出结构"
            else:
                impacts['房贷还款'] = "基本可以维持正常还款"
        
        return impacts

    def _generate_death_scenario_description(self, monthly_loss: float, sustainability: float,
                                            decline: float, has_children: bool, 
                                            has_elderly: bool) -> str:
        """生成身故情景描述"""
        desc = f"若家庭主要收入者不幸离世，家庭将面临月均{monthly_loss:.1f}万元的收入缺口"
        
        if sustainability < 999:
            desc += f"，现有储蓄仅可支撑约{int(sustainability)}个月"
        
        desc += f"。预计生活水平将下降{decline:.0f}%"
        
        impacts = []
        if has_children:
            impacts.append("子女教育计划可能受到影响")
        if has_elderly:
            impacts.append("父母赡养可能面临困难")
        
        if impacts:
            desc += "，" + "，".join(impacts)
        
        desc += "。建议尽早完善家庭保障体系，为家人的未来提供更好的保护。"
        
        return desc
