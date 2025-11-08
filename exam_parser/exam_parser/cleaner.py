import re

class TextCleaner:
    @staticmethod
    def clean(text: str) -> str:
        if not text:
            return ''
        # 统一换行
        t = text.replace('\r\n', '\n').replace('\r', '\n')

        # 删除常见页脚或页码 —— 行内仅包含 1~3 位数字的行（很可能是页码）
        t = re.sub(r'(?m)^\s*\d{1,3}\s*$', '', t)

        # 把极短的拆行（例如“5.0m\n30N\nbox\nWhat is ...”）合并：
        # 如果一行长度小于等于 8 且下一行首字母为小写或数字则合并（启发式）
        lines = t.split('\n')
        merged = []
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            # 合并连续的非常短行（启发式阈值可调整）
            if len(line) <= 8 and i+1 < len(lines):
                nxt = lines[i+1].strip()
                # 如果下一行以小写字母、数字或单词连接，合并
                if nxt and (nxt[0].islower() or nxt[0].isdigit() or len(nxt.split())==1):
                    line = (line + ' ' + nxt).strip()
                    i += 1
                    # 可能还要继续合并多行（循环）
                    while i+1 < len(lines) and len(lines[i+1].strip()) <= 8:
                        line = (line + ' ' + lines[i+1].strip()).strip()
                        i += 1
            merged.append(line)
            i += 1
        t = '\n'.join([l for l in merged if l != ''])

        # 压缩重复空白，但保留段落换行
        t = re.sub(r'[ \t]+', ' ', t)
        t = re.sub(r'\n{3,}', '\n\n', t)

        return t.strip()
