from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, BaseDocTemplate, PageTemplate, Frame, Paragraph, 
    Spacer, Table, TableStyle, PageBreak, FrameBreak, NextPageTemplate
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib import colors
from reportlab.pdfgen import canvas
import re
import os
from typing import Dict, List, Any
from datetime import datetime
from loguru import logger

try:
    from jinja2 import Template
    import markdown2
    import weasyprint
    WEASYPRINT_AVAILABLE = True
except Exception as e:
    logger.warning(f"WeasyPrint or its system dependencies (Gtk+) could not be loaded. Fallback to ReportLab will be active. Error: {e}")
    WEASYPRINT_AVAILABLE = False

# A4 Dimension: 595.27 x 841.89 points
PAGE_WIDTH, PAGE_HEIGHT = A4

def to_roman(val: int) -> str:
    """Helper to convert integer to lower-case Roman numeral."""
    val_map = [(10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')]
    roman = ""
    for num, char in val_map:
        while val >= num:
            roman += char
            val -= num
    return roman

class AcademicNumberedCanvas(canvas.Canvas):
    """
    AcademicNumberedCanvas implements two-pass canvas editing to inject
    total page counts, alternating running headers, Roman numbering for front-matter,
    Arabic numbering for Introduction onwards, and final word counts.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.pages = []

    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        page_count = len(self.pages)
        for page in self.pages:
            self.__dict__.update(page)
            self.draw_decorations(page_count)
            super().showPage()
        super().save()

    def draw_decorations(self, total_pages: int):
        self.saveState()
        self.setFont("Times-Roman", 9)
        self.setFillColor(colors.HexColor("#333333"))

        # Page 1: Cover Sheet (No decoration)
        if self._pageNumber == 1:
            self.restoreState()
            return

        # Margins: Left = 85 (3cm), Right = 71 (2.5cm)
        left_margin = 85
        right_margin = PAGE_WIDTH - 71

        # Alternating running headers on top of pages (y = 800)
        if self._pageNumber > 2:
            self.setStrokeColor(colors.HexColor("#CCCCCC"))
            self.setLineWidth(0.5)
            self.line(left_margin, 805, right_margin, 805)
            
            if self._pageNumber % 2 == 1:
                # Odd page: Right align paper title
                self.drawRightString(right_margin, 812, "ACADEMIC MULTI-AGENT INTELLIGENCE JOURNAL")
            else:
                # Even page: Left align section header
                self.drawString(left_margin, 812, "RESEARCH & FINDINGS REPORT SUMMARY")

        # Running footers with Roman / Arabic numbering (y = 40)
        if self._pageNumber == 2:
            # Roman numbering for Abstract page
            roman_num = to_roman(1)
            self.drawCentredString(PAGE_WIDTH / 2.0, 40, f"{roman_num}")
        elif self._pageNumber >= 3:
            # Arabic numbering starting from 1 (page_number - 2)
            arabic_num = self._pageNumber - 2
            self.drawCentredString(PAGE_WIDTH / 2.0, 40, f"Page {arabic_num} of {total_pages - 2}")

        self.restoreState()


class AcademicPDFService:
    """
    AcademicPDFService compiles structured section Markdown data into a publication-grade,
    two-column academic PDF with formal Times-Roman styles, shaded tables, and headers.
    """
    def __init__(self):
        # Calculate Frames
        # Margin: Left = 85 (3cm), Right = 71 (2.5cm), Top/Bottom = 71 (2.5cm)
        margin_left = 85
        margin_right = PAGE_WIDTH - 71
        margin_top = PAGE_HEIGHT - 71
        margin_bottom = 71
        
        width = margin_right - margin_left
        height = margin_top - margin_bottom

        # Single Column Frame
        self.frame_single = Frame(margin_left, margin_bottom, width, height, id='single', topPadding=20, bottomPadding=20)
        
        # Two Column Frames
        gutter = 18
        col_width = (width - gutter) / 2
        self.frame_left = Frame(margin_left, margin_bottom, col_width, height, id='col1', rightPadding=5, topPadding=15, bottomPadding=15)
        self.frame_right = Frame(margin_left + col_width + gutter, margin_bottom, col_width, height, id='col2', leftPadding=5, topPadding=15, bottomPadding=15)

    def _clean_markdown(self, text: str) -> str:
        """Removes excessive Markdown symbols, replaces headers with simple HTML-like bolding for PDF flowables."""
        text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
        text = re.sub(r'`(.*?)`', r'<font face="Courier">\1</font>', text)
        return text

    def _parse_table(self, table_md: str, style_body: ParagraphStyle, style_header: ParagraphStyle) -> Table:
        """Parses Markdown tables into beautiful ReportLab shaded flowable Tables."""
        lines = [line.strip() for line in table_md.strip().split("\n") if line.strip()]
        if len(lines) < 3:
            return None
            
        raw_headers = [col.strip() for col in lines[0].split("|")[1:-1]]
        
        # Build rows, skipping separators
        rows = []
        for line in lines[2:]:
            if line.startswith("|-") or line.startswith("| -"):
                continue
            cols = [col.strip() for col in line.split("|")[1:-1]]
            if cols:
                rows.append(cols)

        # Wrap everything in paragraphs
        table_data = []
        # Header Row
        table_data.append([Paragraph(f"<b>{h}</b>", style_header) for h in raw_headers])
        # Body Rows
        for row in rows:
            table_data.append([Paragraph(self._clean_markdown(cell), style_body) for cell in row])

        # Style table beautifully
        t = Table(table_data, hAlign='CENTER')
        t_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('TOPPADDING', (0, 0), (-1, 0), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#BDC3C7")),
        ])
        
        # Alternate shaded row backgrounds
        for idx in range(1, len(table_data)):
            bg = colors.HexColor("#F8F9FA") if idx % 2 == 1 else colors.white
            t_style.add('BACKGROUND', (0, idx), (-1, idx), bg)
            t_style.add('TOPPADDING', (0, idx), (-1, idx), 5)
            t_style.add('BOTTOMPADDING', (0, idx), (-1, idx), 5)

        t.setStyle(t_style)
        return t

    def compile_pdf(self, report_sections: Dict[str, str], filepath: str, style_choice: str = "apa7"):
        """
        Compiles academic section dictionary into print-ready A4 PDF.
        Uses WeasyPrint + Jinja2 for publication-quality output.
        Falls back to ReportLab if WeasyPrint dependencies (Gtk+) are missing.
        """
        if WEASYPRINT_AVAILABLE:
            try:
                logger.info(f"Compiling publication-grade PDF using WeasyPrint: {filepath}")
                
                # 1. Render Markdown to HTML for each section
                formatted_html_sections = {}
                for key, content in report_sections.items():
                    if key in ['title', 'abstract']:
                        formatted_html_sections[key] = content
                    else:
                        # Convert markdown to clean HTML using markdown2
                        # Extra 'tables' support ensures markdown tables render as HTML tables!
                        html_content = markdown2.markdown(content, extras=["tables", "fenced-code-blocks", "break-on-newline"])
                        formatted_html_sections[key] = html_content
                
                # 2. Extract abstract keywords if present
                abstract_text = report_sections.get("abstract", "")
                keywords = ""
                abstract_clean = abstract_text
                for line in abstract_text.split("\n"):
                    if line.upper().strip().startswith("KEYWORDS") or "KEYWORDS:" in line.upper():
                        keywords = line.replace("Keywords:", "").replace("KEYWORDS:", "").replace("keywords:", "").strip()
                        abstract_clean = abstract_text.replace(line, "").strip()
                        break
                
                # 3. Read the Jinja2 template
                template_path = os.path.join(os.path.dirname(__file__), "..", "templates", "academic_report.html")
                if not os.path.exists(template_path):
                    # Fallback to loading it relatively from backend/app/templates
                    template_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "app", "templates", "academic_report.html"))
                
                with open(template_path, "r", encoding="utf-8") as f:
                    template_content = f.read()
                
                template = Template(template_content)
                
                # Calculate word count (excluding title, abstract, references, appendices)
                word_count = sum([len(str(v).split()) for k, v in report_sections.items() if k not in ["title", "abstract", "references", "appendices"]])
                
                # Render HTML string
                title_text = report_sections.get("title", "A Multi-Agent Research Framework").strip().replace("#", "")
                
                rendered_html = template.render(
                    title=title_text,
                    date=datetime.now().strftime("%B %d, %Y"),
                    citation_style=style_choice,
                    abstract=abstract_clean,
                    keywords=keywords,
                    sections_order=[
                        "introduction", "literature_review", "research_questions", 
                        "methodology", "results", "discussion", "limitations", 
                        "future_research", "conclusion", "acknowledgements"
                    ],
                    formatted_sections=formatted_html_sections,
                    word_count=word_count
                )
                
                # 4. Generate PDF using WeasyPrint
                weasyprint.HTML(string=rendered_html).write_pdf(filepath)
                logger.info("Publication-grade PDF generated successfully using WeasyPrint!")
                return
            except Exception as e:
                logger.error(f"WeasyPrint compilation failed: {e}. Falling back to ReportLab...")
        
        # Fallback to ReportLab
        self._compile_pdf_reportlab(report_sections, filepath, style_choice)

    def _compile_pdf_reportlab(self, report_sections: Dict[str, str], filepath: str, style_choice: str = "apa7"):
        """
        Fallback ReportLab layout compiler.
        """
        logger.info(f"Compiling Fallback ReportLab PDF layout: {filepath}")
        
        doc = BaseDocTemplate(filepath, pagesize=A4)
        
        # Register Page Templates
        template_single = PageTemplate(id='single_column', frames=self.frame_single)
        template_two = PageTemplate(id='two_column', frames=[self.frame_left, self.frame_right])
        
        doc.addPageTemplates([template_single, template_two])

        # Setup Styles
        styles = getSampleStyleSheet()
        
        # Times-Roman Professional Styles
        style_title = ParagraphStyle(
            name='AcademicTitle',
            parent=styles['Normal'],
            fontName='Times-Bold',
            fontSize=22,
            leading=26,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#1A252C"),
            spaceAfter=15
        )
        
        style_h1 = ParagraphStyle(
            name='AcademicH1',
            parent=styles['Normal'],
            fontName='Times-Bold',
            fontSize=13,
            leading=16,
            spaceBefore=14,
            spaceAfter=6,
            textColor=colors.HexColor("#2C3E50"),
            keepWithNext=True
        )

        style_h2 = ParagraphStyle(
            name='AcademicH2',
            parent=styles['Normal'],
            fontName='Times-BoldItalic',
            fontSize=11,
            leading=14,
            spaceBefore=10,
            spaceAfter=4,
            textColor=colors.HexColor("#34495E"),
            keepWithNext=True
        )

        style_body = ParagraphStyle(
            name='AcademicBody',
            parent=styles['Normal'],
            fontName='Times-Roman',
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY,
            firstLineIndent=20,
            spaceAfter=5
        )

        style_caption = ParagraphStyle(
            name='AcademicCaption',
            parent=styles['Normal'],
            fontName='Times-BoldItalic',
            fontSize=9,
            leading=11,
            alignment=TA_CENTER,
            spaceBefore=6,
            spaceAfter=6,
            textColor=colors.HexColor("#555555")
        )
        
        style_table_body = ParagraphStyle(
            name='AcademicTableBody',
            parent=styles['Normal'],
            fontName='Times-Roman',
            fontSize=8,
            leading=10,
            alignment=TA_LEFT
        )

        style_table_header = ParagraphStyle(
            name='AcademicTableHeader',
            parent=styles['Normal'],
            fontName='Times-Bold',
            fontSize=8,
            leading=10,
            alignment=TA_LEFT,
            textColor=colors.white
        )

        story = []

        # ----------------- PAGE 1: TITLE PAGE (Single Column) -----------------
        story.append(NextPageTemplate('single_column'))
        story.append(Spacer(1, 100))
        title_text = report_sections.get("title", "A Multi-Agent Research Framework").strip().replace("#", "")
        story.append(Paragraph(title_text, style_title))
        story.append(Spacer(1, 20))
        
        # Author details
        author_style = ParagraphStyle(
            name='AcademicAuthor',
            parent=styles['Normal'],
            fontName='Times-Roman',
            fontSize=11,
            leading=15,
            alignment=TA_CENTER,
            textColor=colors.HexColor("#444444")
        )
        story.append(Paragraph("<b>Academic AI Research Suite</b>", author_style))
        story.append(Paragraph("Principal Investigator Agent & Fact-Checker Swarm", author_style))
        story.append(Paragraph(f"Orchestration Systems | Date: {datetime.now().strftime('%B %d, %Y')}", author_style))
        story.append(PageBreak())

        # ----------------- PAGE 2: ABSTRACT & TOC (Single Column) -----------------
        abstract_text = report_sections.get("abstract", "")
        if abstract_text:
            story.append(Paragraph("ABSTRACT", style_h1))
            
            # Parse abstract text and keywords
            lines = abstract_text.split("\n")
            for line in lines:
                if not line.strip():
                    continue
                if line.upper().startswith("KEYWORDS") or "KEYWORDS:" in line.upper():
                    # Format keywords differently
                    kw_style = ParagraphStyle(name='AcademicKeywords', parent=style_body, fontName='Times-BoldItalic', firstLineIndent=0, spaceBefore=8)
                    story.append(Paragraph(self._clean_markdown(line), kw_style))
                else:
                    story.append(Paragraph(self._clean_markdown(line), style_body))
                    
        story.append(PageBreak())

        # ----------------- PAGE 3+: MAIN JOURNAL CONTENT (Two Column) -----------------
        story.append(NextPageTemplate('two_column'))
        
        sections_order = [
            "introduction", "literature_review", "research_questions", 
            "methodology", "results", "discussion", "limitations", 
            "future_research", "conclusion", "acknowledgements"
        ]

        table_counter = 1
        figure_counter = 1

        for s_key in sections_order:
            content = report_sections.get(s_key, "")
            if not content:
                continue

            # Section Header
            story.append(Paragraph(s_key.upper().replace("_", " "), style_h1))

            # Segment by Markdown content or Tables
            # We split by Markdown table boundaries (e.g. '|' occurrences)
            paragraphs = content.split("\n\n")
            for p in paragraphs:
                p = p.strip()
                if not p:
                    continue
                
                # Check if paragraph is a table
                if "|" in p and ("---" in p or "-|-" in p):
                    # We have a Markdown table!
                    # Add caption above table
                    story.append(Paragraph(f"Table {table_counter}: Analytical Synthesized Summary of Parameters", style_caption))
                    table_counter += 1
                    
                    table_flowable = self._parse_table(p, style_table_body, style_table_header)
                    if table_flowable:
                        story.append(table_flowable)
                    story.append(Spacer(1, 4))
                
                # Check if paragraph is an ASCII figure description
                elif "+" in p and "-" in p and ("|" in p or "-->" in p or "==>" in p) and len(p.split("\n")) > 3:
                    # ASCII Diagram Flowable!
                    ascii_style = ParagraphStyle(
                        name='AcademicASCII',
                        parent=styles['Normal'],
                        fontName='Courier',
                        fontSize=7,
                        leading=9,
                        spaceBefore=4,
                        spaceAfter=4,
                        textColor=colors.HexColor("#16A085")
                    )
                    story.append(Paragraph("<pre>" + p.replace(" ", "&nbsp;").replace("\n", "<br/>") + "</pre>", ascii_style))
                    # Add caption below figure
                    story.append(Paragraph(f"Figure {figure_counter}: Conceptual Workflow Matrix & Process Flow Diagram", style_caption))
                    figure_counter += 1
                
                # Standard paragraph
                else:
                    # Check for sub-headings
                    if p.startswith("### "):
                        sub_text = p.replace("### ", "").strip()
                        story.append(Paragraph(sub_text, style_h2))
                    elif p.startswith("## "):
                        sub_text = p.replace("## ", "").strip()
                        story.append(Paragraph(sub_text, style_h2))
                    else:
                        story.append(Paragraph(self._clean_markdown(p), style_body))

        # ----------------- BACK MATTER: REFERENCES & APPENDICES (Single Column) -----------------
        story.append(NextPageTemplate('single_column'))
        story.append(PageBreak())

        # References
        ref_content = report_sections.get("references", "")
        if ref_content:
            story.append(Paragraph("REFERENCES", style_h1))
            ref_paragraphs = ref_content.split("\n\n")
            
            # Hanging indent styling for References
            ref_style = ParagraphStyle(
                name='AcademicReferences',
                parent=styles['Normal'],
                fontName='Times-Roman',
                fontSize=9,
                leading=12,
                leftIndent=30,
                firstLineIndent=-30,
                spaceAfter=6
            )
            for rp in ref_paragraphs:
                rp = rp.strip()
                if rp:
                    story.append(Paragraph(self._clean_markdown(rp), ref_style))

        # Appendices
        appendix_content = report_sections.get("appendices", "")
        if appendix_content:
            story.append(PageBreak())
            story.append(Paragraph("APPENDICES", style_h1))
            
            lines = appendix_content.split("\n")
            in_code_block = False
            code_lines = []
            
            for line in lines:
                line_strip = line.strip()
                
                # Code blocks for Agent trace
                if line_strip.startswith("```"):
                    if in_code_block:
                        # End block
                        in_code_block = False
                        code_style = ParagraphStyle(
                            name='AcademicCodeBlock',
                            parent=styles['Normal'],
                            fontName='Courier',
                            fontSize=7,
                            leading=8,
                            leftIndent=15,
                            spaceBefore=4,
                            spaceAfter=4,
                            textColor=colors.HexColor("#2980B9")
                        )
                        code_text = "<pre>" + "\n".join(code_lines).replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>").replace(" ", "&nbsp;") + "</pre>"
                        story.append(Paragraph(code_text, code_style))
                        code_lines = []
                    else:
                        in_code_block = True
                    continue
                
                if in_code_block:
                    code_lines.append(line)
                else:
                    if line_strip.startswith("## "):
                        h_text = line_strip.replace("## ", "").strip()
                        story.append(Paragraph(h_text, style_h1))
                    elif line_strip.startswith("### "):
                        h_text = line_strip.replace("### ", "").strip()
                        story.append(Paragraph(h_text, style_h2))
                    elif line_strip.startswith("- "):
                        list_style = ParagraphStyle(name='AcademicList', parent=style_body, leftIndent=15, firstLineIndent=-10)
                        story.append(Paragraph(self._clean_markdown(line_strip), list_style))
                    elif line_strip:
                        story.append(Paragraph(self._clean_markdown(line_strip), style_body))

        # Word count footer block on the last page
        word_count = sum([len(v.split()) for k, v in report_sections.items() if k not in ["title", "appendices"]])
        story.append(Spacer(1, 20))
        wc_style = ParagraphStyle(
            name='AcademicWCFooter',
            parent=styles['Normal'],
            fontName='Times-Bold',
            fontSize=9,
            leading=11,
            textColor=colors.HexColor("#7F8C8D"),
            spaceBefore=10
        )
        story.append(Paragraph(f"Total Academic Document Body Word Count: {word_count} words", wc_style))

        # Build Document
        doc.build(story, canvasmaker=AcademicNumberedCanvas)
        logger.info("Academic PDF generated successfully!")

pdf_service = AcademicPDFService()
