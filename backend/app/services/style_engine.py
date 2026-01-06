"""
风格模仿引擎
解析多种格式的小说文件，分析文风特征
"""

import re
import math
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import json
from app.core.config import get_settings
import chardet

settings = get_settings()


class FileParser:
    """文件解析器 - 支持多种格式"""

    @staticmethod
    def detect_encoding(file_path: str) -> str:
        """检测文件编码"""
        with open(file_path, 'rb') as f:
            result = chardet.detect(f.read())
        return result['encoding'] or 'utf-8'

    @staticmethod
    def parse_txt(file_path: str) -> str:
        """解析 TXT 文件"""
        encoding = FileParser.detect_encoding(file_path)
        with open(file_path, 'r', encoding=encoding) as f:
            return f.read()

    @staticmethod
    def parse_docx(file_path: str) -> str:
        """解析 DOCX 文件"""
        try:
            from docx import Document
            doc = Document(file_path)
            return "\n".join([para.text for para in doc.paragraphs])
        except ImportError:
            raise ImportError("请安装 python-docx: pip install python-docx")

    @staticmethod
    def parse_pdf(file_path: str) -> str:
        """解析 PDF 文件"""
        try:
            import PyPDF2
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except ImportError:
            raise ImportError("请安装 PyPDF2: pip install PyPDF2")

    @staticmethod
    def parse_epub(file_path: str) -> str:
        """解析 EPUB 文件"""
        try:
            import ebooklib
            from ebooklib import epub
            from bs4 import BeautifulSoup

            book = epub.read_epub(file_path)
            text = ""

            for item in book.get_items():
                if item.get_type() == ebooklib.ITEM_DOCUMENT:
                    soup = BeautifulSoup(item.get_content(), 'html.parser')
                    text += soup.get_text() + "\n"

            return text
        except ImportError:
            raise ImportError("请安装 ebooklib 和 beautifulsoup4: pip install ebooklib beautifulsoup4")

    @classmethod
    def parse_file(cls, file_path: str) -> Tuple[str, str]:
        """自动识别格式并解析文件"""
        path = Path(file_path)
        ext = path.suffix.lower()

        parsers = {
            '.txt': cls.parse_txt,
            '.docx': cls.parse_docx,
            '.doc': cls.parse_docx,
            '.pdf': cls.parse_pdf,
            '.epub': cls.parse_epub,
        }

        if ext not in parsers:
            raise ValueError(f"不支持的文件格式: {ext}")

        return parsers[ext](file_path), ext[1:]


class StyleAnalyzer:
    """风格分析器"""

    def __init__(self):
        self.parser = FileParser()

    def analyze(self, file_path: str) -> Dict[str, Any]:
        """分析文件风格"""
        # 解析文件
        text, file_type = self.parser.parse_file(file_path)

        # 执行各项分析
        result = {
            "source_file": file_path,
            "source_type": file_type,
            "sentence_length_avg": self._analyze_sentence_length(text),
            "sentence_length_std": self._analyze_sentence_length_std(text),
            "paragraph_length_avg": self._analyze_paragraph_length(text),
            "metaphor_usage": self._analyze_metaphor_usage(text),
            "dialogue_ratio": self._analyze_dialogue_ratio(text),
            "description_ratio": self._analyze_description_ratio(text),
            "pacing_style": self._analyze_pacing(text),
            "tense": self._analyze_tense(text),
            "style_tags": self._extract_style_tags(text),
            "writing_patterns": self._extract_writing_patterns(text),
        }

        return result

    def _analyze_sentence_length(self, text: str) -> float:
        """分析平均句长"""
        # 按中英文标点分句
        sentences = re.split(r'[。！？.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        if not sentences:
            return 0

        lengths = [len(s) for s in sentences]
        return sum(lengths) / len(lengths)

    def _analyze_sentence_length_std(self, text: str) -> float:
        """分析句长标准差（句式变化程度）"""
        sentences = re.split(r'[。！？.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]

        if len(sentences) < 2:
            return 0

        lengths = [len(s) for s in sentences]
        avg = sum(lengths) / len(lengths)
        variance = sum((l - avg) ** 2 for l in lengths) / len(lengths)
        return math.sqrt(variance)

    def _analyze_paragraph_length(self, text: str) -> float:
        """分析平均段落长度"""
        paragraphs = re.split(r'\n+', text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]

        if not paragraphs:
            return 0

        lengths = [len(p) for p in paragraphs]
        return sum(lengths) / len(lengths)

    def _analyze_metaphor_usage(self, text: str) -> float:
        """分析比喻使用频率"""
        # 检测明喻标记词
        metaphor_markers = ['像', '如', '似', '仿佛', '好比', '犹如', '宛如', '如同', 'like', 'as', 'seemed']

        count = 0
        for marker in metaphor_markers:
            count += text.count(marker)

        # 按句子数量归一化
        sentences = re.split(r'[。！？.!?]+', text)
        sentence_count = len([s for s in sentences if s.strip()])

        if sentence_count == 0:
            return 0

        return min(count / sentence_count, 1.0)

    def _analyze_dialogue_ratio(self, text: str) -> float:
        """分析对话占比"""
        # 检测对话内容（引号内的内容）
        chinese_dialogue = len(re.findall(r'"[^"]+"', text))
        english_dialogue = len(re.findall(r"'[^']+'", text))

        total = len(text)
        if total == 0:
            return 0

        # 粗略估算（实际应更精确）
        dialogue_chars = chinese_dialogue * 10 + english_dialogue * 10
        return min(dialogue_chars / total, 1.0)

    def _analyze_description_ratio(self, text: str) -> float:
        """分析描写占比"""
        # 通过形容词、副词比例估算
        # 中文形容词标记
        adj_markers = ['的', '地', '得']
        adj_count = sum(text.count(marker) for marker in adj_markers)

        total = len(text)
        if total == 0:
            return 0

        return min(adj_count * 3 / total, 1.0)

    def _analyze_pacing(self, text: str) -> str:
        """分析叙事节奏"""
        avg_sentence_length = self._analyze_sentence_length(text)

        if avg_sentence_length < 15:
            return "fast"  # 短句多，节奏快
        elif avg_sentence_length < 30:
            return "medium"
        else:
            return "slow"  # 长句多，节奏慢

    def _analyze_tense(self, text: str) -> str:
        """分析时态"""
        # 中文主要看标记词
        past_markers = ['了', '过', '曾', '已经']
        present_markers = ['正在', '着', '此刻', '如今']

        past_count = sum(text.count(m) for m in past_markers)
        present_count = sum(text.count(m) for m in present_markers)

        if past_count > present_count:
            return "past"
        elif present_count > past_count:
            return "present"
        else:
            return "past"  # 默认过去时

    def _extract_style_tags(self, text: str) -> List[str]:
        """提取风格标签"""
        tags = []

        # 检查各种特征
        if self._analyze_metaphor_usage(text) > 0.1:
            tags.append("比喻丰富")

        if self._analyze_dialogue_ratio(text) > 0.3:
            tags.append("对话驱动")

        if self._analyze_pacing(text) == "fast":
            tags.append("快节奏")
        elif self._analyze_pacing(text) == "slow":
            tags.append("慢节奏")

        if self._analyze_sentence_length_std(text) > 10:
            tags.append("句式多变")

        # 检查是否有大量成语或古典用语
        if len(re.findall(r'[\u4e00-\u9fff]{4}', text)) > len(text) / 50:
            tags.append("文雅")

        return tags

    def _extract_writing_patterns(self, text: str) -> Dict[str, Any]:
        """提取写作模式"""
        patterns = {
            "common_openings": self._extract_common_openings(text),
            "dialogue_style": self._analyze_dialogue_style(text),
            "narrative_voice": self._analyze_narrative_voice(text),
        }

        return patterns

    def _extract_common_openings(self, text: str) -> List[str]:
        """提取常见开篇模式"""
        paragraphs = re.split(r'\n+', text)
        paragraphs = [p.strip() for p in paragraphs if p.strip()]

        # 取每段前几个字
        beginnings = [p[:5] for p in paragraphs[:min(20, len(paragraphs))]]

        # 统计高频开头
        from collections import Counter
        counter = Counter(beginnings)

        return [item for item, count in counter.most_common(5)]

    def _analyze_dialogue_style(self, text: str) -> str:
        """分析对话风格"""
        # 检查对话标签
        dialogue_tags = ['说', '道', '问', '答', '道', '道', '曰', '说道', '问道', '答道']

        # 统计使用情况
        tag_counts = {tag: text.count(tag) for tag in dialogue_tags}
        total = sum(tag_counts.values())

        if total == 0:
            return "minimal"

        # 最常用的标签
        most_used = max(tag_counts, key=tag_counts.get)

        if most_used in ['说', '道', '说道']:
            return "traditional"
        elif most_used in ['问', '问道']:
            return "questioning"
        else:
            return "varied"

    def _analyze_narrative_voice(self, text: str) -> str:
        """分析叙事视角"""
        # 检查人称代词
        first_person = text.count('我') + text.count('我们')
        third_person = text.count('他') + text.count('她') + text.count('他们') + text.count('她们')

        if first_person > third_person * 2:
            return "first"
        elif third_person > first_person * 2:
            return "third"
        else:
            return "mixed"

    def extract_characters(self, text: str) -> List[Dict[str, Any]]:
        """提取角色信息"""
        characters = []

        # 简单的人名识别（中文）
        # 查找常见格式："XXX说"、"XXX心想"等
        dialogue_patterns = re.findall(r'([\u4e00-\u9fff]{2,4})(?:说|道|问|答|想|念)', text)
        action_patterns = re.findall(r'([\u4e00-\u9fff]{2,4})(?:走|跑|跳|笑|哭|看)', text)

        from collections import Counter
        name_counter = Counter(dialogue_patterns + action_patterns)

        # 取高频名字作为角色
        for name, count in name_counter.most_common(10):
            if count >= 3:  # 至少出现3次
                characters.append({
                    "name": name,
                    "mentions": count,
                    "type": "potential_character"
                })

        return characters

    def extract_world_settings(self, text: str) -> List[str]:
        """提取世界观设定"""
        settings_found = []

        # 查找常见设定描述模式
        # 如："这是一片XXX的大陆"、"这个世界XXX"

        patterns = [
            r'这是一?[篇些片个]([^。，]{5,30})',
            r'这个世界([^。，]{5,30})',
            r'大陆[上之]([^。，]{5,30})',
            r' kingdom ([^。，]{5,30})',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text)
            settings_found.extend(matches[:3])  # 限制数量

        return settings_found[:5]  # 最多返回5个

    def generate_style_prompt(self, analysis: Dict[str, Any]) -> str:
        """生成风格指导提示词"""
        prompt = "请参考以下写作风格：\n\n"

        # 基本信息
        prompt += f"叙事节奏: {analysis.get('pacing_style', 'medium')}\n"
        prompt += f"时态: {analysis.get('tense', 'past')}\n"

        # 风格标签
        if analysis.get('style_tags'):
            prompt += f"风格特征: {', '.join(analysis['style_tags'])}\n"

        # 数值特征
        sentence_len = analysis.get('sentence_length_avg', 20)
        if sentence_len < 15:
            prompt += "句式: 短句为主，节奏明快\n"
        elif sentence_len > 30:
            prompt += "句式: 长句为主，描写细腻\n"
        else:
            prompt += "句式: 长短结合\n"

        # 对话比例
        dialogue_ratio = analysis.get('dialogue_ratio', 0)
        if dialogue_ratio > 0.3:
            prompt += "对话: 对话占比较高\n"
        else:
            prompt += "对话: 叙述为主\n"

        return prompt


# 全局单例
_style_analyzer: Optional[StyleAnalyzer] = None


def get_style_analyzer() -> StyleAnalyzer:
    """获取风格分析器单例"""
    global _style_analyzer
    if _style_analyzer is None:
        _style_analyzer = StyleAnalyzer()
    return _style_analyzer
