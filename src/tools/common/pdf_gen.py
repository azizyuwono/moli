"""PDF generator for resumes and proposals using reportlab."""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

OUTPUT_DIR = Path("data/pdfs")


class PDFGenerator:
    def __init__(self) -> None:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    def generate_cover_letter(self, content: str, filename: str = "cover_letter.pdf") -> Path:
        """Generate a cover letter PDF from plain text."""
        output_path = OUTPUT_DIR / filename
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.units import cm
            from reportlab.pdfgen import canvas

            c = canvas.Canvas(str(output_path), pagesize=A4)
            width, height = A4
            margin = 2 * cm
            y = height - margin

            c.setFont("Helvetica", 11)
            for line in content.split("\n"):
                if y < margin:
                    c.showPage()
                    y = height - margin
                    c.setFont("Helvetica", 11)
                c.drawString(margin, y, line)
                y -= 16

            c.save()
            logger.info("PDF generated: %s", output_path)
            return output_path
        except Exception as exc:
            logger.error("PDF generation failed: %s", exc)
            return output_path

    def generate_briefing_pdf(self, briefing_text: str, date_str: str) -> Path:
        """Generate a daily briefing PDF."""
        filename = f"briefing_{date_str}.pdf"
        return self.generate_cover_letter(briefing_text, filename)
