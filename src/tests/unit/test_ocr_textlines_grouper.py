import json

from deps_core.domain.entities import TextLine
from deps_core.utils import TextLinesGrouper


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        file = json.load(f)

    return file


def test_ocr_textlines_grouper():
    init_lines_path = './tests/data/test_lines.json'
    grouped_lines_path = './tests/data/test_lines_grouped.json'

    init_lines = load_json(init_lines_path)
    init_lines = [TextLine(**elem) for elem in init_lines]
    grouped_lines = load_json(grouped_lines_path)
    grouped_lines = [TextLine(**elem) for elem in grouped_lines]

    lines = TextLinesGrouper().group_lines(init_lines)

    assert len(lines) == 32
    assert [[w.content for w in line.word_boxes] for line in lines] == [
        [w.content for w in line.word_boxes] for line in grouped_lines
    ]
    assert lines == grouped_lines
