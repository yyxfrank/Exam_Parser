import re
from .extractor import PDFTextExtractor
from .cleaner import TextCleaner
from .splitter import QuestionSplitter
from .parser import StructureParser
from .front_filter import FrontMatterFilter

class ExamParserPipeline:

    def __init__(self, use_ocr: bool = False, ocr_dpi: int = 200):
        self.extractor = PDFTextExtractor(ocr=use_ocr, ocr_dpi=ocr_dpi)
        self.cleaner = TextCleaner()
        self.splitter = QuestionSplitter()
        self.struct_parser = StructureParser()
    def process_file(self, file_path: str):
        raw = self.extractor.extract_text(file_path)
        if not raw:
            return []
            # ➕ 新增：跳过试卷说明部分
        filtered_text = FrontMatterFilter.remove_front_matter(raw)
            # 清洗文本
        cleaned = TextCleaner.clean(filtered_text)
        blocks = self.splitter.split(cleaned)
        parsed_list = []
        for b in blocks:
            if len(re.findall(r'\b\d+\s', b)) > 1:
                parsed_questions = self.struct_parser.parse_multi(b)
            else:
                parsed_questions = [self.struct_parser.parse(b)]
            parsed_list.extend(parsed_questions)
        return parsed_list