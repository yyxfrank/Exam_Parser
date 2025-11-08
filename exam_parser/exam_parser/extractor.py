import logging
try:
    import pdfplumber
except Exception:
    pdfplumber = None
logger = logging.getLogger(__name__)
class PDFTextExtractor:
    def __init__(self, ocr=False, ocr_dpi=200):
        self.ocr = ocr
        self.ocr_dpi = ocr_dpi
        if pdfplumber is None:
            logger.warning('pdfplumber 未安装或不可用，文本提取可能失败。')

    def extract_text(self, file_path: str) -> str:
        text_parts = []
        if pdfplumber is not None:
            try:
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text: text_parts.append(page_text)
            except Exception as e:
                logger.warning(f'pdfplumber 提取失败: {e}')
        full_text = "\n".join(text_parts).strip()
        # 若没有文本且未启用 OCR，返回空字符串（上层决定是否启用 OCR）
        return full_text