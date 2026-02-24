"""
KYC 三阶段分析引擎
编排 Stage1(客户画像) → Stage2(缺口测算) → Stage3(策略建议) 的Prompt链
"""

import asyncio
from typing import Optional
from modules.tongyi_client import TongyiClient
from prompts.stage1_extraction import get_stage1_prompt
from prompts.stage2_gap_analysis import get_stage2_prompt
from prompts.stage3_strategy import get_stage3_prompt


class KYCAnalyzer:
    """KYC三阶段分析引擎"""

    def __init__(self, tongyi_client: TongyiClient = None):
        self.client = tongyi_client or TongyiClient()
        self.total_usage = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }

    def _accumulate_usage(self, usage: dict):
        """累计Token消耗"""
        self.total_usage["prompt_tokens"] += usage.get("prompt_tokens", 0)
        self.total_usage["completion_tokens"] += usage.get("completion_tokens", 0)
        self.total_usage["total_tokens"] += usage.get("total_tokens", 0)

    def get_cost_estimate(self) -> dict:
        """计算API调用成本（元）"""
        input_cost = self.total_usage["prompt_tokens"] / 1_000_000 * 0.8
        output_cost = self.total_usage["completion_tokens"] / 1_000_000 * 2.0
        return {
            "input_tokens": self.total_usage["prompt_tokens"],
            "output_tokens": self.total_usage["completion_tokens"],
            "total_tokens": self.total_usage["total_tokens"],
            "input_cost": round(input_cost, 4),
            "output_cost": round(output_cost, 4),
            "total_cost": round(input_cost + output_cost, 4),
        }

    async def run_stage1(self, text: str, client_info: dict = None) -> dict:
        """
        Stage 1: 客户画像 + 需求诊断

        Args:
            text: 客户会议记录文本
            client_info: 可选的客户基本信息

        Returns:
            结构化的客户画像dict
        """
        system_prompt, user_prompt = get_stage1_prompt(text, client_info)
        result, usage = await self.client.generate_json(
            user_prompt, system_prompt=system_prompt, max_tokens=4000
        )
        self._accumulate_usage(usage)
        return result

    async def run_stage2(self, stage1_result: dict) -> dict:
        """
        Stage 2: 风险分析 + 缺口测算

        Args:
            stage1_result: Stage 1输出的客户画像

        Returns:
            风险缺口分析dict
        """
        system_prompt, user_prompt = get_stage2_prompt(stage1_result)
        # Stage2 JSON Schema较大，需要更多tokens避免截断
        result, usage = await self.client.generate_json(
            user_prompt, system_prompt=system_prompt, max_tokens=8000
        )
        self._accumulate_usage(usage)
        return result

    async def run_stage3(self, stage1_result: dict, stage2_result: dict) -> dict:
        """
        Stage 3: 方案建议 + 策略规划

        Args:
            stage1_result: Stage 1输出的客户画像
            stage2_result: Stage 2输出的缺口分析

        Returns:
            策略建议dict
        """
        system_prompt, user_prompt = get_stage3_prompt(stage1_result, stage2_result)
        # Stage3包含信托规划等复杂内容，需要更多tokens
        result, usage = await self.client.generate_json(
            user_prompt, system_prompt=system_prompt, max_tokens=6000
        )
        self._accumulate_usage(usage)
        return result

    async def analyze(self, text: str, client_info: dict = None,
                      progress_callback=None) -> dict:
        """
        完整的三阶段分析流程

        Args:
            text: 客户会议记录文本
            client_info: 可选的客户基本信息
            progress_callback: 进度回调 callback(stage: int, stage_name: str)

        Returns:
            {"stage1": {...}, "stage2": {...}, "stage3": {...}, "cost": {...}}
        """
        self.total_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

        # Stage 1
        if progress_callback:
            progress_callback(1, "正在提取客户画像...")
        stage1 = await self.run_stage1(text, client_info)

        # Stage 2
        if progress_callback:
            progress_callback(2, "正在进行风险缺口分析...")
        stage2 = await self.run_stage2(stage1)

        # Stage 3
        if progress_callback:
            progress_callback(3, "正在生成策略建议...")
        stage3 = await self.run_stage3(stage1, stage2)

        if progress_callback:
            progress_callback(4, "分析完成")

        return {
            "stage1": stage1,
            "stage2": stage2,
            "stage3": stage3,
            "cost": self.get_cost_estimate(),
        }
