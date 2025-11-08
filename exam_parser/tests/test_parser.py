from exam_parser.parser import StructureParser
def test_parse_simple_choice():
    text = """Question 1
    A. 1
    B. 2
    C. 3
    D. 4
    Answer: B
    """
    parser = StructureParser()
    parsed = parser.parse(text)
    assert parsed.answer == 'B'
