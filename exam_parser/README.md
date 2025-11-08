# exam_parser

功能版模板：用于解析 ESAT / TMUA 类型试卷（PDF）的示例项目。

## 目录结构
```
exam_parser/
├── exam_parser/
│   ├── __init__.py
│   ├── extractor.py
│   ├── splitter.py
│   ├── parser.py
│   ├── cleaner.py
│   └── pipeline.py
│
├── examples/
│   └── sample_tmua.pdf
│
├── tests/
│   ├── test_parser.py
│   └── test_pipeline.py
│
├── requirements.txt
├── README.md
└── main.py
```

## 快速开始（Windows）
1. 创建并激活虚拟环境（推荐）：
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```
2. 安装依赖：
   ```powershell
   pip install -r requirements.txt
   ```
3. 运行示例（解析 `examples/sample_tmua.pdf` 并输出 `parsed.json`）：
   ```powershell
   python main.py
   ```

## 说明
- 该模板为功能版，包含基础的 PDF 文本提取、题目分割与结构抽取模块。根据你的实际试卷样式，可能需要微调正则模式与清洗逻辑。
- 如果你的 PDF 为扫描件，请安装 `pytesseract` 与 `pdf2image` 并在 `main.py` 中开启 OCR 参数。

