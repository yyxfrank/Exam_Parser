import re
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class ParsedQuestion:
    number: Optional[str]
    stem: str
    options: List[str]
    answer: Optional[str]
    solution: Optional[str]
    raw: str

class StructureParser:
    # 单行选项：行首 A-G，内容必须包含数字/货币/单位
    OPTION_LINE_REGEX = re.compile( r'(?m)^\s*([A-G])[\.\)\uFF0E]?\s*(.+)$', flags=re.I )
    # 行内连续选项：内容必须包含数字/货币/单位
    OPTION_INLINE_REGEX = re.compile( r'([A-G])\s+([^A-G\n]*?(?:\d|£|J|N)[^A-G\n]*)(?=(?:\s+[A-G]\s)|\s*$)', flags=re.I )
    ANSWER_REGEX = re.compile(r'\b(?:Answer|Ans)\b[:：]?\s*(.+)', flags=re.I)
    SOLUTION_REGEX = re.compile(r'\b(?:Solution|Working|Explanation)\b[:：]?\s*(.+)', flags=re.I | re.S)
    NUMBER_REGEX = re.compile(r'(?:Question\s*(\d+))|(?:^\s*(\d+)\.)|(?:^\s*(\d+)\s+)', flags=re.I | re.M)
    def parse(self, block: str) -> ParsedQuestion:
        raw = block.strip()
        number = None

        # 提取题号
        num_match = self.NUMBER_REGEX.search(raw)
        if num_match:
            number = next((g for g in num_match.groups() if g), None)

        # 提取单行选项（严格区分句首大写A与选项A）
        options = []
        for line in raw.splitlines():
            line = line.strip()
            # 必须是A–G开头 + 空格/.) + 后面不是小写字母
            if re.match(r'^[A-G][\.\)\uFF0E]?\s+', line):
                # 提取选项内容
                after = line.split(maxsplit=1)[1] if len(line.split(maxsplit=1)) > 1 else ''
                # 忽略 "Admission", "A car" 等句首大写单词（a后为小写）
                if re.match(r'[a-z]', after):
                    continue
                # 要求内容中包含数字、单位或货币符号
                if re.search(r'\d|£|N|J|s|m|°', after):
                    after = re.sub(r'\s+', ' ', after).strip()
                    options.append(after)

        # 提取行内连续选项（如 A £27 B £29 ...）
        inline_opts = []
        for m in self.OPTION_INLINE_REGEX.finditer(raw):
            label = m.group(1).upper()
            content = m.group(2).strip()
            # 内容必须包含数字/单位/货币
            if re.search(r'\d|£|J|N|s|m|°', content):
                content = re.sub(r'\s+', ' ', content)
                inline_opts.append((label, content))

        # 合并选项，避免重复
        for _, c in inline_opts:
            if c not in options:
                options.append(c)

        # 提取 solution / answer
        solution = None
        answer = None
        stem_part = raw
        sol_m = self.SOLUTION_REGEX.search(raw)
        if sol_m:
            solution = sol_m.group(1).strip()
            stem_part = raw[:sol_m.start()]
        else:
            ans_m = self.ANSWER_REGEX.search(raw)
            if ans_m:
                answer = ans_m.group(1).strip()
                stem_part = raw[:ans_m.start()]

            # 若 answer 为空，尝试在末尾寻找独立大写字母（A-G）
        if not answer and options:
            m = re.search(r'\b([A-G])\b\s*$', raw, flags=re.I)
            if m:
                answer = m.group(1).upper()

        # 构造题干：删除题号前缀
        stem = re.sub(r'^\s*Question\s*\d+[:\.]?\s*', '', stem_part, flags=re.I)
        stem = re.sub(r'^\s*\d+\.[ \t]*', '', stem)

        # 删除选项内容在 stem 中的出现
        for opt in options:
            stem = re.sub(re.escape(opt), '', stem, flags=re.I)

        # 清理多余空格
        stem = re.sub(r'\s+', ' ', stem).strip()

        return ParsedQuestion(number=number, stem=stem, options=options, answer=answer, solution=solution, raw=raw)