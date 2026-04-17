import pytest

from deps_core.domain.entities import OCRV3ResultModel
from factories.text_line import BboxFactory, TextLineFactory, WordBoxFactory

area = BboxFactory(y=0.1, x=0.1, w=0.8, h=0.8, page=1)

bbox_in_area1 = BboxFactory(y=0.1, x=0.1, w=0.3, h=0.3, page=1)
bbox_in_area2 = BboxFactory(y=0.1, x=0.4, w=0.4, h=0.3, page=1)
bbox_in_area3 = BboxFactory(y=0.4, x=0.1, w=0.3, h=0.4, page=1)
bbox_in_area4 = BboxFactory(y=0.4, x=0.4, w=0.4, h=0.4, page=1)
bbox_not_in_area = BboxFactory(y=0, x=0, w=0.1, h=0.1, page=1)

word_box1 = WordBoxFactory(bbox=bbox_in_area1, confidence=0.5)
word_box2 = WordBoxFactory(bbox=bbox_in_area2, confidence=1.0)
word_box3 = WordBoxFactory(bbox=bbox_in_area3, confidence=0.2)
word_box4 = WordBoxFactory(bbox=bbox_in_area4, confidence=0)
word_box5 = WordBoxFactory(bbox=bbox_in_area1, confidence=1.0)
word_box6 = WordBoxFactory(bbox=bbox_in_area3, confidence=0)
word_box7 = WordBoxFactory(bbox=bbox_not_in_area, confidence=0.4)

test_case1 = [TextLineFactory(word_boxes=[word_box1, word_box2])]
test_case2 = [TextLineFactory(word_boxes=[word_box1, word_box7])]
test_case3 = [TextLineFactory(word_boxes=[word_box5, word_box2])]
test_case4 = [TextLineFactory(word_boxes=[word_box4, word_box6])]
test_case5 = [TextLineFactory(word_boxes=[word_box1])]
test_case6 = [TextLineFactory(word_boxes=[word_box1, word_box2, word_box4])]
test_case7 = [TextLineFactory(word_boxes=[])]
test_case8 = [TextLineFactory(word_boxes=[word_box1, word_box2, word_box3, word_box4])]

test_cases = [test_case1, test_case2, test_case3, test_case4, test_case5, test_case6, test_case7, test_case8]
expected_results = [
    (" ".join([word_box1.content, word_box2.content]), 0.75),
    (word_box1.content, 0.5),
    (" ".join([word_box5.content, word_box2.content]), 1.0),
    (" ".join([word_box6.content, word_box4.content]), 0),
    (word_box1.content, 0.5),
    (" ".join([word_box1.content, word_box2.content]) + "\n" + word_box4.content, 0.5),
    ("", 0),
    (" ".join([word_box1.content, word_box2.content]) + "\n" + " ".join([word_box3.content, word_box4.content]), 0.425),
]


@pytest.mark.parametrize("textlines, expected_results", zip(test_cases, expected_results))
def test_extract_text_in_area__valid_response(textlines, expected_results):
    ocrv3result = OCRV3ResultModel(textlines=textlines)
    result = ocrv3result.extract_text_in_area(area)

    assert result[0] == expected_results[0]
    assert result[1] == expected_results[1] 
