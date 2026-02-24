"""
通义千问 API 客户端
基于阿里云百炼平台 OpenAI兼容接口
"""

import os
import json
import asyncio
import aiohttp
from typing import Optional, Dict
from pathlib import Path


class TongyiClient:
    """通义千问 API 客户端"""

    def __init__(self, api_key: str = None, model: str = None):
        self.api_key = api_key or os.environ.get("TONGYI_API_KEY")
        self.base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
        self.model = model or os.environ.get("TONGYI_MODEL", "qwen-plus")

        if not self.api_key:
            env_paths = [
                Path(__file__).parent.parent / ".env",
                Path(__file__).parent / ".env",
                Path.home() / "Desktop" / "潘冰清内容工作台" / ".env",
                Path.home() / "Desktop" / "insurance-kyc-system" / ".env",
            ]
            for env_path in env_paths:
                if env_path.exists():
                    self._load_env(env_path)
                    if self.api_key:
                        break

        if not self.api_key:
            raise ValueError("未找到API Key，请在.env文件中配置TONGYI_API_KEY")

    def _load_env(self, env_path: Path):
        """从.env文件加载配置"""
        with open(env_path, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    key = key.strip()
                    value = value.strip()
                    if key == "TONGYI_API_KEY":
                        self.api_key = value
                    elif key == "TONGYI_MODEL":
                        self.model = value

    async def generate(self, prompt: str, system_prompt: str = None,
                       max_tokens: int = 4000, temperature: float = 0.7) -> str:
        """
        调用通义千问API生成内容

        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            max_tokens: 最大生成长度
            temperature: 生成温度

        Returns:
            生成的文本内容
        """
        url = f"{self.base_url}/chat/completions"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        data = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "enable_thinking": False,
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=data,
                                    timeout=aiohttp.ClientTimeout(total=180)) as resp:
                if resp.status == 200:
                    result = await resp.json()
                    content = result["choices"][0]["message"]["content"]
                    usage = result.get("usage", {})
                    return content, usage
                else:
                    error_text = await resp.text()
                    raise Exception(f"通义API调用失败 ({resp.status}): {error_text}")

    async def generate_json(self, prompt: str, system_prompt: str = None,
                            max_tokens: int = 4000, max_retries: int = 2) -> Dict:
        """
        调用通义千问API，强制返回JSON格式

        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            max_tokens: 最大生成长度
            max_retries: JSON解析失败重试次数

        Returns:
            解析后的dict + usage信息
        """
        json_system = (system_prompt or "") + "\n\n请严格以JSON格式输出，不要包含markdown代码块标记。"

        for attempt in range(max_retries):
            content, usage = await self.generate(
                prompt, system_prompt=json_system,
                max_tokens=max_tokens, temperature=0.3
            )

            # 清理可能的markdown代码块标记
            cleaned = content.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()

            try:
                parsed = json.loads(cleaned)
                return parsed, usage
            except json.JSONDecodeError as e:
                # 尝试修复被截断的JSON
                fixed = self._try_fix_truncated_json(cleaned)
                if fixed:
                    try:
                        parsed = json.loads(fixed)
                        return parsed, usage
                    except json.JSONDecodeError:
                        pass
                
                if attempt < max_retries - 1:
                    await asyncio.sleep(1)
                    continue
                else:
                    raise Exception(f"AI返回的内容无法解析为JSON（已重试{max_retries}次）: {e}\n原始内容: {content[:500]}")

    def _try_fix_truncated_json(self, content: str) -> str:
        """
        尝试修复被截断的JSON字符串
        常见问题：字符串未闭合、数组未闭合、对象未闭合
        """
        if not content:
            return None
        
        # 统计未闭合的符号
        stack = []
        in_string = False
        escape_next = False
        
        for char in content:
            if escape_next:
                escape_next = False
                continue
            if char == '\\' and in_string:
                escape_next = True
                continue
            if char == '"' and not escape_next:
                in_string = not in_string
                continue
            if in_string:
                continue
            if char in '{[':
                stack.append(char)
            elif char == '}' and stack and stack[-1] == '{':
                stack.pop()
            elif char == ']' and stack and stack[-1] == '[':
                stack.pop()
        
        # 如果在字符串内被截断，先闭合字符串
        if in_string:
            content += '"'
        
        # 闭合未完成的数组和对象
        while stack:
            bracket = stack.pop()
            if bracket == '{':
                content += '}'
            elif bracket == '[':
                content += ']'
        
        return content
