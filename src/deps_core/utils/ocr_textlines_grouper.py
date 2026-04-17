from typing import List, Tuple

import numpy as np

from deps_core.domain.entities.ocr_types import Point, Rectangle, TextLine, WordBox


class TextLinesGrouper(object):
    @classmethod
    def _add_margin_word_box(cls, word_box: WordBox, margin: int) -> WordBox:
        box = word_box.bbox
        x_min = max(0, box.left_top_point.x - margin)
        x_max = box.right_bottom_point.x + margin
        y_min = max(0, box.left_top_point.y - margin)
        y_max = box.right_bottom_point.y + margin
        return WordBox(
            content=word_box.content,
            bbox=Rectangle(
                left_top_point=Point(x=x_min, y=y_min),
                right_bottom_point=Point(x=x_max, y=y_max),
            ),
            confidence=word_box.confidence,
        )

    @classmethod
    def _add_margin(cls, poly: TextLine, margin: int) -> TextLine:
        assert margin >= 0
        if margin == 0:
            return poly
        word_boxes = [
            cls._add_margin_word_box(bbox, margin) for bbox in poly.word_boxes
        ]
        return TextLine(id=poly.id, word_boxes=word_boxes)

    def _group_text_box(
        self,
        textlines: List[TextLine],
        ycenter_ths=0.5,
        height_ths=0.5,
        width_ths=1.0,
        add_margin=0.05,
        sort_output=True,
    ) -> List[TextLine]:
        if not textlines:
            return textlines

        horizontal_list: List[Tuple[int, int, int, int, float, int, TextLine]] = []

        for textline in textlines:
            x_min = min([i.bbox.left_top_point.x for i in textline.word_boxes])
            x_max = max([i.bbox.right_bottom_point.x for i in textline.word_boxes])
            y_min = min([i.bbox.left_top_point.y for i in textline.word_boxes])
            y_max = max([i.bbox.right_bottom_point.y for i in textline.word_boxes])
            horizontal_list.append(
                (
                    x_min,
                    x_max,
                    y_min,
                    y_max,
                    0.5 * (y_min + y_max),
                    y_max - y_min,
                    textline,
                )
            )

        if sort_output:
            horizontal_list = sorted(horizontal_list, key=lambda item: item[4])

        # combine box
        combined_list: List[List[Tuple[int, int, int, int, float, int, TextLine]]] = []
        poly = horizontal_list[0]
        b_height = [poly[5]]
        b_ycenter = [poly[4]]
        new_box = [poly]
        for poly in horizontal_list[1:]:
            # comparable height and comparable y_center level up to ths*height
            if abs(np.mean(b_ycenter) - poly[4]) < ycenter_ths * np.mean(b_height):
                b_height.append(poly[5])
                b_ycenter.append(poly[4])
                new_box.append(poly)
            else:
                combined_list.append(new_box)
                b_height = [poly[5]]
                b_ycenter = [poly[4]]
                new_box = [poly]
        combined_list.append(new_box)

        merged_list: List[TextLine] = []
        # merge list use sort again
        for boxes in combined_list:
            if len(boxes) == 1:
                # one box per line
                box = boxes[0]
                line = box[6]
                margin = int(add_margin * min(box[1] - box[0], box[5]))
                line = self._add_margin(line, margin)
                merged_list.append(line)
            else:
                # multiple boxes per line
                boxes = sorted(boxes, key=lambda item: item[0])

                merged_box: List[
                    List[Tuple[int, int, int, int, float, int, TextLine]]
                ] = []
                box = boxes[0]
                b_height = [box[5]]
                b_ycenter = [box[4]]
                x_max = box[1]
                new_box = [box]
                for box in boxes[1:]:
                    if (
                        abs(np.mean(b_height) - box[5]) < height_ths * np.mean(b_height)
                        or abs(box[0] - x_max) < width_ths * (box[3] - box[2])
                    ) and abs(np.mean(b_ycenter) - box[4]) < ycenter_ths * np.mean(
                        b_height
                    ):
                        # merge boxes
                        b_height.append(box[5])
                        b_ycenter.append(box[4])
                        x_max = box[1]
                        new_box.append(box)
                    else:
                        merged_box.append(new_box)
                        b_height = [box[5]]
                        b_ycenter = [box[4]]
                        x_max = box[1]
                        new_box = [box]
                merged_box.append(new_box)

                for mbox in merged_box:
                    if len(mbox) != 1:
                        # adjacent box in same line
                        curr_mbox = []
                        for box in mbox:
                            curr_mbox += box[6].word_boxes
                        merged_list.append(
                            TextLine(id=mbox[-1][6].id, word_boxes=curr_mbox)
                        )
                    else:
                        # non adjacent box in same line
                        box = mbox[0]
                        line = box[6]
                        margin = int(add_margin * min(box[1] - box[0], box[5]))
                        line = self._add_margin(line, margin)
                        merged_list.append(line)
        if len(merged_list) < len(textlines):
            merged_list = [
                TextLine(id=i + 1, word_boxes=line.word_boxes)
                for (i, line) in enumerate(merged_list)
            ]
        return merged_list

    def group_lines(
        self,
        textlines: List[TextLine],
        ycenter_ths=0.5,
        height_ths=0.5,
        width_ths=1.0,
        add_margin=0.1,
        sort_output=True,
    ) -> List[TextLine]:
        textlines = self._group_text_box(
            textlines, ycenter_ths, height_ths, width_ths, add_margin, sort_output
        )
        return self._group_text_box(
            textlines,
            ycenter_ths + 0.1,
            height_ths,
            width_ths,
            add_margin=0,
            sort_output=sort_output,
        )
