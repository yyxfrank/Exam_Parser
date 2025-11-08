import re, logging
logger = logging.getLogger(__name__)

class QuestionSplitter:
    """
    智能分题：支持 Question N、N.、(N)、N + 空格 以及“G £72 2 A ...”等紧连题号样式。
    """

    SPLIT_PATTERNS = [
        r'(?=\bQuestion\s+\d+\b)',           # Question 1
        r'(?=\bQUESTION\s+\d+\b)',
        r'(?=\n\s*\d+\.\s+)',                # 换行+数字+点
        r'(?=\n\s*\(\d+\))',                 # (1)
        r'(?=\n\s*\d+\s+[A-Za-z])',          # 换行+数字+空格+字母（1 A What）
        r'(?<=\b[G-H]\s*[£\dA-Za-z]*)\s+(?=\d+\s+[A-Za-z])',  # G £72 后直接 2 A ...
    ]

    def split(self, text: str):
        # 删除孤立页码行
        text = re.sub(r'(?m)^\s*\d{1,3}\s*$', '', text)

        for pat in self.SPLIT_PATTERNS:
            parts = re.split(pat, text)
            parts = [p.strip() for p in parts if p.strip()]
            if len(parts) >= 2:
                logger.info(f'使用分割模式: {pat} -> 拆出 {len(parts)} 块')
                return parts

        # 退化：按两段以上空行分
        parts = [p.strip() for p in re.split(r'\n\s*\n', text) if len(p.strip()) > 20]
        logger.info(f'退化分割 -> 拆 {len(parts)} 块')
        return parts
