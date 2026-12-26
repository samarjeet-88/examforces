import re
from pathlib import Path

import pymupdf

from backend.modules.core.logging import BaseLogger
from backend.modules.pipeline.schemas import QuestionCrop

_QUESTION_MARKER_RE = re.compile(
    r"^(?:Question\s+Number\s*:\s*|Q\.?\s*No\.?\s*|Q\.\s*|Q\s+)(\d{1,3})\b",
    re.IGNORECASE,
)
_SECTION_BANNER_RE = re.compile(
    r"^Q\.?\s*\d{1,3}\s*(?:[-–—]|to)\s*Q\.?\s*\d{1,3}\b",
    re.IGNORECASE,
)
_GA_HEADER_RE = re.compile(r"\bGeneral\s+Aptitude\b|^GA\s*[-–—]", re.IGNORECASE)


class GatePdfSplitter(BaseLogger):
    def __init__(self, render_dpi: int = 300) -> None:
        self._render_dpi = render_dpi
        self._zoom = render_dpi / 72.0

    def split_pdf(self, pdf_path: Path) -> list[QuestionCrop]:
        doc = pymupdf.open(str(pdf_path))
        try:
            crops: list[QuestionCrop] = []
            seen_keys: set[tuple[str | None, int]] = set()
            current_section: str | None = None
            seen_in_section: set[int] = set()
            for page_index in range(len(doc)):
                page = doc[page_index]
                page_text = page.get_text("text")
                if _GA_HEADER_RE.search(page_text) and current_section is None:
                    current_section = "GA"
                markers = self._find_question_markers(page)
                if not markers:
                    continue
                margin_bottom = page.rect.height - 28.0
                for idx, (q_num, y_top) in enumerate(markers):
                    if (
                        current_section == "GA"
                        and q_num == 1
                        and len(seen_in_section) >= 10
                        and 1 in seen_in_section
                    ):
                        current_section = "CS"
                        seen_in_section = set()
                    key = (current_section, q_num)
                    if key in seen_keys:
                        continue
                    y_bottom = (
                        markers[idx + 1][1] - 4.0 if idx + 1 < len(markers) else margin_bottom
                    )
                    crop_top = max(0.0, y_top - 6.0)
                    crop_bottom = min(page.rect.height, max(crop_top + 20.0, y_bottom))
                    clip = pymupdf.Rect(0.0, crop_top, page.rect.width, crop_bottom)
                    pix = page.get_pixmap(
                        matrix=pymupdf.Matrix(self._zoom, self._zoom), clip=clip, alpha=False
                    )
                    text_layer = page.get_text("text", clip=clip).strip()
                    crops.append(
                        QuestionCrop(
                            question_number=q_num,
                            section=current_section,
                            page_number=page_index,
                            rect_coords=(clip.x0, clip.y0, clip.x1, clip.y1),
                            png_bytes=pix.tobytes("png"),
                            width=pix.width,
                            height=pix.height,
                            text_layer=text_layer,
                        )
                    )
                    seen_keys.add(key)
                    seen_in_section.add(q_num)
            self.log.info("pdf_split_complete", pdf=pdf_path.name, questions=len(crops))
            return crops
        finally:
            doc.close()

    def crop_figure(
        self,
        pdf_path: Path,
        crop: QuestionCrop,
        bbox: list[int],
    ) -> tuple[bytes, int, int]:
        ymin, xmin, ymax, xmax = bbox
        x0, y0, x1, y1 = crop.rect_coords
        crop_w = x1 - x0
        crop_h = y1 - y0
        fig_rect = pymupdf.Rect(
            x0 + (xmin / 1000.0) * crop_w,
            y0 + (ymin / 1000.0) * crop_h,
            x0 + (xmax / 1000.0) * crop_w,
            y0 + (ymax / 1000.0) * crop_h,
        )
        doc = pymupdf.open(str(pdf_path))
        try:
            page = doc[crop.page_number]
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(self._zoom, self._zoom),
                clip=fig_rect & page.rect,
                alpha=False,
            )
            return pix.tobytes("png"), pix.width, pix.height
        finally:
            doc.close()

    @staticmethod
    def _find_question_markers(page: pymupdf.Page) -> list[tuple[int, float]]:
        markers: list[tuple[int, float]] = []
        blocks = page.get_text("blocks")
        for block in blocks:
            x0, y0, _x1, _y1, text, _block_no, block_type = block
            if block_type != 0 or x0 > 130:
                continue
            collapsed = " ".join(text.strip().split())
            if collapsed.lower().startswith("question number") and ":" in collapsed:
                match = _QUESTION_MARKER_RE.match(collapsed)
                if match:
                    markers.append((int(match.group(1)), float(y0)))
                    continue
            for raw_line in text.strip().splitlines():
                line = raw_line.strip()
                if not line or _SECTION_BANNER_RE.match(line):
                    continue
                match = _QUESTION_MARKER_RE.match(line)
                if match:
                    markers.append((int(match.group(1)), float(y0)))
                    break
        markers.sort(key=lambda item: item[1])
        return markers
