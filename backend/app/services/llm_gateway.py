"""
LLM 网关服务
管理多个 LLM 提供商，统一 API 调用接口
"""

from openai import AsyncOpenAI, OpenAIError
from typing import Optional, List, Dict, Any, Union
import time
import json
from app.core.config import get_settings
from app.models.database import LLMProvider
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

settings = get_settings()


class LLMGateway:
    """LLM 网关 - 统一 LLM 调用接口"""

    def __init__(self):
        self.clients = {}
        self._default_provider = None

    async def get_client(self, provider: LLMProvider) -> AsyncOpenAI:
        """获取 OpenAI 客户端"""
        if provider.id not in self.clients:
            self.clients[provider.id] = AsyncOpenAI(
                api_key=provider.api_key,
                base_url=provider.base_url,
            )
        return self.clients[provider.id]

    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        provider: Optional[LLMProvider] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
        **kwargs
    ) -> str:
        """聊天补全"""
        # 使用默认提供商
        if provider is None:
            provider = self._default_provider

        if provider is None:
            raise ValueError("No LLM provider configured")

        client = await self.get_client(provider)
        model = model or settings.DEFAULT_MODEL

        start_time = time.time()

        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream,
                **kwargs
            )

            latency = time.time() - start_time

            if stream:
                return response
            else:
                content = response.choices[0].message.content
                return content

        except OpenAIError as e:
            raise RuntimeError(f"LLM API error: {str(e)}")

    async def generate_story(
        self,
        prompt: str,
        context: str = "",
        style_guide: str = "",
        provider: Optional[LLMProvider] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        """生成故事内容"""
        system_prompt = self._build_story_generation_system_prompt(
            context=context,
            style_guide=style_guide
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ]

        return await self.chat_completion(
            messages=messages,
            provider=provider,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    async def generate_outline(
        self,
        prompt: str,
        project_context: Dict[str, Any],
        provider: Optional[LLMProvider] = None,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """生成大纲"""
        system_prompt = """你是一位专业的大纲创作助手。请根据用户的要求，生成详细的章节大纲。

大纲应包含：
1. 章节标题
2. 核心冲突
3. 关键情节节点
4. 场景设定
5. 角色发展

请以 JSON 格式返回，结构如下：
{
    "title": "章节标题",
    "summary": "章节概要",
    "scenes": [
        {
            "location": "场景地点",
            "characters": ["角色1", "角色2"],
            "action": "发生的事件",
            "conflict": "冲突点"
        }
    ],
    "climax": "高潮描述",
    "ending": "结尾描述"
}"""

        context_str = json.dumps(project_context, ensure_ascii=False, indent=2)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"项目上下文：\n{context_str}\n\n请求：{prompt}"},
        ]

        response = await self.chat_completion(
            messages=messages,
            provider=provider,
            model=model,
            temperature=0.6,
        )

        # 尝试解析 JSON
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "title": "大纲生成失败",
                "summary": response,
                "scenes": [],
            }

    async def polish_text(
        self,
        text: str,
        mode: str = "show_dont_tell",
        provider: Optional[LLMProvider] = None,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """润色文本"""
        mode_prompts = {
            "show_dont_tell": """你是一位文字润色专家。请将以下文字改写，遵循 "Show, Don't Tell" 原则。

将抽象的情绪和状态转化为具体的动作、对话和感官描写。例如：
- "他很生气" → "他把咖啡杯重重地摔在桌上，滚烫的液体溅到了手背上也浑然不觉"
- "她很伤心" → "她低下头，肩膀微微颤抖，一滴泪水悄然滑落

请返回 JSON 格式：
{
    "polished": "润色后的文字",
    "changes": ["修改说明1", "修改说明2"]
}""",
            "descriptive": """你是一位描写大师。请增强以下文字的画面感和感官体验。

添加更多细节描写：视觉、听觉、嗅觉、触觉、味觉。
使用比喻、拟人等修辞手法增强表现力。

请返回 JSON 格式：
{
    "polished": "润色后的文字",
    "changes": ["修改说明1", "修改说明2"]
}""",
            "dialogue": """你是对话优化专家。请优化以下对话，使其更自然、更符合角色性格。

- 每个角色应有独特的说话方式
- 避免过于直白的说明性对话
- 使用打断、停顿、语气词等增强真实感

请返回 JSON 格式：
{
    "polished": "润色后的对话",
    "changes": ["修改说明1", "修改说明2"]
}""",
        }

        system_prompt = mode_prompts.get(mode, mode_prompts["show_dont_tell"])

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text},
        ]

        response = await self.chat_completion(
            messages=messages,
            provider=provider,
            model=model,
            temperature=0.7,
        )

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "polished": response,
                "changes": ["AI 返回格式错误，直接返回原始结果"],
            }

    async def analyze_tension(
        self,
        content: str,
        provider: Optional[LLMProvider] = None,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """分析内容张力"""
        system_prompt = """你是故事张力分析专家。请分析以下内容的张力等级和冲突点。

返回 JSON 格式：
{
    "tension_level": 0.7,  // 0-1 之间的数值
    "conflict_points": ["冲突点1", "冲突点2"],
    "suggestions": ["建议1", "建议2"]
}

张力等级评估标准：
- 0.0-0.3: 低张力，平淡叙述
- 0.4-0.6: 中张力，有一定冲突
- 0.7-0.9: 高张力，紧张刺激
- 1.0: 极致张力，高潮爆发"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": content},
        ]

        response = await self.chat_completion(
            messages=messages,
            provider=provider,
            model=model,
            temperature=0.3,
        )

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "tension_level": 0.5,
                "conflict_points": [],
                "suggestions": ["解析失败"],
            }

    async def character_chat(
        self,
        character_name: str,
        character_profile: str,
        chat_history: List[Dict[str, str]],
        user_message: str,
        provider: Optional[LLMProvider] = None,
        model: Optional[str] = None,
    ) -> str:
        """角色扮演聊天"""
        system_prompt = f"""你正在扮演小说角色「{character_name}」。

角色设定：
{character_profile}

请保持角色的语气、性格和说话方式。不要出戏。"""

        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(chat_history)
        messages.append({"role": "user", "content": user_message})

        return await self.chat_completion(
            messages=messages,
            provider=provider,
            model=model,
            temperature=0.8,
            max_tokens=500,
        )

    async def extract_settings(
        self,
        content: str,
        provider: Optional[LLMProvider] = None,
        model: Optional[str] = None,
    ) -> Dict[str, Any]:
        """从内容中提取设定"""
        system_prompt = """你是设定提取专家。请从以下内容中提取所有世界观、人物、物品等设定。

返回 JSON 格式：
{
    "world_settings": ["世界观设定1", "世界观设定2"],
    "characters": [{"name": "角色名", "description": "描述"}],
    "items": [{"name": "物品名", "description": "描述"}],
    "locations": [{"name": "地点名", "description": "描述"}],
    "rules": ["规则1", "规则2"]
}"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": content},
        ]

        response = await self.chat_completion(
            messages=messages,
            provider=provider,
            model=model,
            temperature=0.3,
        )

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            return {
                "world_settings": [],
                "characters": [],
                "items": [],
                "locations": [],
                "rules": [],
            }

    def _build_story_generation_system_prompt(
        self,
        context: str = "",
        style_guide: str = ""
    ) -> str:
        """构建故事生成系统提示词"""
        prompt = """你是一位专业的小说创作助手。请根据用户提供的大纲和上下文，生成高质量的章节内容。

写作要求：
1. 保持情节连贯性，与前后章节逻辑一致
2. 使用生动的描写，"Show, Don't Tell"原则
3. 对话自然流畅，符合角色性格
4. 把握好叙事节奏，张弛有度
5. 字数控制在要求范围内"""

        if context:
            prompt += f"\n\n上下文信息：\n{context}"

        if style_guide:
            prompt += f"\n\n风格指导：\n{style_guide}"

        return prompt

    def set_default_provider(self, provider: LLMProvider):
        """设置默认提供商"""
        self._default_provider = provider


# 全局单例
_llm_gateway: Optional[LLMGateway] = None


def get_llm_gateway() -> LLMGateway:
    """获取 LLM 网关单例"""
    global _llm_gateway
    if _llm_gateway is None:
        _llm_gateway = LLMGateway()
    return _llm_gateway


async def get_default_provider(db: AsyncSession) -> Optional[LLMProvider]:
    """获取默认的 LLM 提供商"""
    result = await db.execute(
        select(LLMProvider)
        .where(LLMProvider.is_active == True, LLMProvider.is_default == True)
        .order_by(LLMProvider.id)
        .limit(1)
    )
    return result.scalar_one_or_none()


async def get_any_active_provider(db: AsyncSession) -> Optional[LLMProvider]:
    """获取任意一个活跃的提供商"""
    result = await db.execute(
        select(LLMProvider)
        .where(LLMProvider.is_active == True)
        .order_by(LLMProvider.id)
        .limit(1)
    )
    return result.scalar_one_or_none()
