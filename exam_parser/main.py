from exam_parser.pipeline import ExamParserPipeline
import json
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def main():
    pipeline = ExamParserPipeline(use_ocr=False)
    parsed = pipeline.process_file("D:\exam_parser\exam_parser\examples\ENGAA_2020_S1_QuestionPaper.pdf")
    # 将结果写入 parsed.json
    out = 'parsed.json'
    with open(out, 'w', encoding='utf-8') as f:
        json.dump([p.__dict__ for p in parsed], f, ensure_ascii=False, indent=2)
    if parsed:
        print(f"解析完成，已写入 {out}")
    else:
        print("未解析到题目（可能示例 PDF 为空）。请替换为真实试卷后重试。")

if __name__ == '__main__':
    main()
