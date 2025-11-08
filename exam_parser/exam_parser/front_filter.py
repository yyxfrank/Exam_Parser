import re

class FrontMatterFilter:
    """
    跳过试卷开头的标题页、说明页或考场须知。
    """
    @staticmethod
    def remove_front_matter(text: str) -> str:
        """
        检测并删除题目前的说明部分。
        """
        if not text:
            return text

        # 常见题目开头特征
        question_start_patterns = [
            r'\bQuestion\s*1\b',       # Question 1
            r'^\s*1\.',                # 1.
            r'^\s*\(1\)',              # (1)
            r'^\s*1\s+[A-Za-z]',       # 1 What / 1 Find / 1 Calculate
            r'\bWhat\s+is\b',
            r'\bFind\b',
            r'\bDetermine\b',
            r'\bShow\s+that\b',
        ]

        # 找出第一个题目特征位置
        idx = len(text)
        for pat in question_start_patterns:
            m = re.search(pat, text, flags=re.IGNORECASE | re.MULTILINE)
            if m:
                idx = min(idx, m.start())

        # 如果找到了题目开始位置，则截取从那里开始的文本
        if idx < len(text):
            return text[idx:]
        else:
            # 如果没找到，就返回原文（避免误删）
            return text
