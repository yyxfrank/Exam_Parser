from exam_parser.pipeline import ExamParserPipeline
def test_pipeline_no_file():
    pipeline = ExamParserPipeline()
    res = pipeline.process_file('examples/sample_tmua.pdf')
    assert isinstance(res, list)
