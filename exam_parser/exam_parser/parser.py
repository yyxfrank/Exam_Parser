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
    # 正则定义
    OPTION_LINE_REGEX = re.compile(r'(?m)^\s*([A-G])[\.\)\uFF0E]?\s*(.+)$', flags=re.I)
    OPTION_INLINE_REGEX = re.compile(
        r'([A-G])\s+([^A-G\n]*?(?:\d|£|J|N)[^A-G\n]*)(?=(?:\s+[A-G]\s)|\s*$)',
        flags=re.I
    )
    ANSWER_REGEX = re.compile(r'\b(?:Answer|Ans)\b[:：]?\s*(.+)', flags=re.I)
    SOLUTION_REGEX = re.compile(r'\b(?:Solution|Working|Explanation)\b[:：]?\s*(.+)', flags=re.I | re.S)
    NUMBER_REGEX = re.compile(r'(?:Question\s*(\d+))|(?:^\s*(\d+)\.)|(?:^\s*(\d+)\s+)', flags=re.I | re.M)

    def parse_multi(self, raw_text: str) -> List[ParsedQuestion]:
        """
        将整页文本切分成多道题，并分别解析。
        """
        results = []
        remaining_text = raw_text.strip()

        while remaining_text:
            q = self.parse(remaining_text)
            if q and (q.stem or q.options):
                results.append(q)

            # 如果 parse 检测到下一题片段，则继续解析
            if getattr(self, "_next_question_text", None):
                remaining_text = self._next_question_text
                self._next_question_text = None
            else:
                break
        return results

    def parse(self, block: str) -> ParsedQuestion:
        """
        解析单个题块；若检测到合并题，记录下一题文本但不递归。
        """
        raw = block.strip()
        self._next_question_text = None  # 初始化下一题文本
        number = None

        # 提取题号
        num_match = self.NUMBER_REGEX.search(raw)
        if num_match:
            number = next((g for g in num_match.groups() if g), None)

        # 提取单行选项
        options = []
        for line in raw.splitlines():
            line = line.strip()
            if re.match(r'^[A-G][\.\)\uFF0E]?\s+', line):
                after = line.split(maxsplit=1)[1] if len(line.split(maxsplit=1)) > 1 else ''
                if re.match(r'[a-z]', after):  # 排除“A car”、“A person”等
                    continue
                if re.search(r'\d|£|N|J|s|m|°', after):
                    after = re.sub(r'\s+', ' ', after).strip()
                    options.append(after)

        # 提取行内连续选项
        inline_opts = []
        for m in self.OPTION_INLINE_REGEX.finditer(raw):
            label = m.group(1).upper()
            content = m.group(2).strip()
            if re.search(r'\d|£|J|N|s|m|°', content):
                content = re.sub(r'\s+', ' ', content)
                inline_opts.append((label, content))
        for _, c in inline_opts:
            if c not in options:
                options.append(c)

        # ---- ✨ 异常选项长度检测 + 切分下一题 ----
        if len(options) >= 4:
            lengths = [len(o) for o in options]
            avg_len = sum(lengths) / len(lengths)
            threshold = avg_len * 2.5  # 阈值倍数，可调整

            # 🧭 调试打印：初始选项统计
            print(">>> START parse block preview:", raw[:200].replace("\n", "\\n"))
            print("detected number:", number)
            print("initial options:", options)
            print("lengths:", lengths, "avg_len:", avg_len, "threshold:", threshold)

            # 找下一题的题号线索
            m = re.search(r'\s+(\d{1,2})\s+A\s+[A-Za-z][a-z]', raw)
            if not m:
                m = re.search(r'\s+(\d{1,2})\s+(?=[A-Z]\b)', raw)

            # 🧭 打印正则匹配结果
            print("next-question regex match m:", bool(m), "m.span:", m.span() if m else None,
                  "m.group(0):", m.group(0) if m else None)

            if m:
                cut_pos = m.start(1)
                current_text = raw[:cut_pos].strip()
                next_question_text = raw[cut_pos:].strip()
                self._next_question_text = next_question_text  # ✅ 保存给 parse_multi

                # 🧭 打印切割结果预览
                print("cut_pos:", cut_pos)
                print("current_text preview:", current_text[:200].replace("\n", "\\n"))
                print("next_question_text preview:", next_question_text[:200].replace("\n", "\\n"))

                # 重新在当前题中提取选项（防止带入后面题的选项）
                options = []
                for line in current_text.splitlines():
                    line = line.strip()
                    if re.match(r'^[A-G][\.\)\uFF0E]?\s+', line):
                        after = line.split(maxsplit=1)[1] if len(line.split(maxsplit=1)) > 1 else ''
                        if re.match(r'[a-z]', after):
                            continue
                        if re.search(r'\d|£|N|J|s|m|°', after):
                            after = re.sub(r'\s+', ' ', after).strip()
                            options.append(after)
                raw = current_text  # ⚡ 更新原文

                # 🧭 打印重新提取后的选项
                print("re-extracted options from current_text:", options)

        # 提取解答 / 答案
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

        # 若末尾是独立答案（A-G）
        if not answer and options:
            m = re.search(r'\b([A-G])\b\s*$', raw, flags=re.I)
            if m:
                answer = m.group(1).upper()

        # 清理题干
        stem = re.sub(r'^\s*Question\s*\d+[:\.]?\s*', '', stem_part, flags=re.I)
        stem = re.sub(r'^\s*\d+\.[ \t]*', '', stem)
        for opt in options:
            stem = re.sub(re.escape(opt), '', stem, flags=re.I)
        stem = re.sub(r'\s+', ' ', stem).strip()

        return ParsedQuestion(
            number=number,
            stem=stem,
            options=options,
            answer=answer,
            solution=solution,
            raw=raw
        )
