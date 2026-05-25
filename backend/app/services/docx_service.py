from docx import Document as DocxDocument
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import re
from typing import Dict, List

class DocxService:
    """
    DocxService compiles academic section Markdown data into a publication-grade,
    APA/IEEE/MLA formatted MS Word (.docx) document with custom margins, justified alignments,
    Times New Roman fonts, and alternating shaded row tables.
    """
    def _set_cell_shading(self, cell, color_hex: str):
        """Helper to shade table cells."""
        shd_xml = f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'
        cell._tc.get_or_add_tcPr().append(parse_xml(shd_xml))

    def _set_cell_margins(self, cell, top=100, bottom=100, left=150, right=150):
        """Helper to set padding inside cells (in twentieths of a point, dxas)."""
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
        tcPr.append(tcMar)

    def _clean_markdown_inline(self, text: str) -> List[tuple]:
        """Parses inline Markdown (bold, italic, courier) into tuple runs (text, is_bold, is_italic, is_code)."""
        pattern = r'(\*\*.*?\*\*|\*.*?\*|`.*?`)'
        parts = re.split(pattern, text)
        runs = []
        for part in parts:
            if not part:
                continue
            if part.startswith("**") and part.endswith("**"):
                runs.append((part[2:-2], True, False, False))
            elif part.startswith("*") and part.endswith("*"):
                runs.append((part[1:-1], False, True, False))
            elif part.startswith("`") and part.endswith("`"):
                runs.append((part[1:-1], False, False, True))
            else:
                runs.append((part, False, False, False))
        return runs

    def compile_docx(self, report_sections: Dict[str, str], filepath: str):
        """
        Compiles academic section dictionary into print-ready DOCX.

        Args:
            report_sections (Dict[str, str]): Markdown section chunks.
            filepath (str): Target output file path.
        """
        doc = DocxDocument()
        
        # 1. Page Margins (3.0cm left, 2.5cm others)
        section = doc.sections[0]
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(3.0)
        section.right_margin = Cm(2.5)
        
        # 2. Typography Styles
        # Normal Body Text
        style_normal = doc.styles['Normal']
        style_normal.font.name = 'Times New Roman'
        style_normal.font.size = Pt(11)
        style_normal.font.color.rgb = RGBColor(51, 51, 51) # Hex #333333

        # Add custom headings
        title_text = report_sections.get("title", "A Multi-Agent Research Framework").strip().replace("#", "")
        
        # --- TITLE PAGE ---
        p_title = doc.add_paragraph()
        p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_title.paragraph_format.space_before = Pt(120)
        p_title.paragraph_format.space_after = Pt(18)
        run_title = p_title.add_run(title_text)
        run_title.font.name = 'Times New Roman'
        run_title.font.size = Pt(22)
        run_title.bold = True
        run_title.font.color.rgb = RGBColor(26, 37, 44)

        p_author = doc.add_paragraph()
        p_author.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run_author = p_author.add_run("Academic AI Research Suite\nPrincipal Investigator Agent & Fact-Checker Swarm\nOrchestration Systems")
        run_author.font.name = 'Times New Roman'
        run_author.font.size = Pt(11)
        run_author.italic = True
        run_author.font.color.rgb = RGBColor(100, 100, 100)
        
        doc.add_page_break()

        # --- ABSTRACT PAGE ---
        abstract_text = report_sections.get("abstract", "")
        if abstract_text:
            p_head = doc.add_paragraph()
            run_head = p_head.add_run("ABSTRACT")
            run_head.font.name = 'Times New Roman'
            run_head.font.size = Pt(14)
            run_head.bold = True
            run_head.font.color.rgb = RGBColor(44, 62, 80)
            
            lines = abstract_text.split("\n")
            for line in lines:
                if not line.strip():
                    continue
                p_ab = doc.add_paragraph()
                p_ab.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p_ab.paragraph_format.line_spacing = 1.15
                
                if line.upper().startswith("KEYWORDS") or "KEYWORDS:" in line.upper():
                    run_ab = p_ab.add_run(line)
                    run_ab.italic = True
                    run_ab.bold = True
                else:
                    runs = self._clean_markdown_inline(line)
                    for text_run, is_bold, is_italic, is_code in runs:
                        r = p_ab.add_run(text_run)
                        r.bold = is_bold
                        r.italic = is_italic
                        if is_code:
                            r.font.name = 'Courier New'
                            r.font.size = Pt(10)
                            
        doc.add_page_break()

        # --- MAIN BODY SECTIONS ---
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

            # Heading 1
            p_head = doc.add_paragraph()
            p_head.paragraph_format.space_before = Pt(18)
            p_head.paragraph_format.space_after = Pt(6)
            run_head = p_head.add_run(s_key.upper().replace("_", " "))
            run_head.font.name = 'Times New Roman'
            run_head.font.size = Pt(13)
            run_head.bold = True
            run_head.font.color.rgb = RGBColor(44, 62, 80)

            paragraphs = content.split("\n\n")
            for p in paragraphs:
                p = p.strip()
                if not p:
                    continue

                # Check if paragraph is a table
                if "|" in p and ("---" in p or "-|-" in p):
                    # Compile Table
                    # Add caption above table
                    p_cap = doc.add_paragraph()
                    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    r_cap = p_cap.add_run(f"Table {table_counter}: Analytical Synthesized Summary of Parameters")
                    r_cap.font.name = 'Times New Roman'
                    r_cap.font.size = Pt(10)
                    r_cap.bold = True
                    r_cap.italic = True
                    table_counter += 1
                    
                    lines = [l.strip() for l in p.split("\n") if l.strip()]
                    if len(lines) >= 3:
                        raw_headers = [col.strip() for col in lines[0].split("|")[1:-1]]
                        table = doc.add_table(rows=1, cols=len(raw_headers))
                        table.alignment = WD_TABLE_ALIGNMENT.CENTER
                        
                        # Style headers
                        hdr_cells = table.rows[0].cells
                        for c_idx, h_text in enumerate(raw_headers):
                            hdr_cells[c_idx].text = h_text
                            self._set_cell_shading(hdr_cells[c_idx], "2C3E50")
                            self._set_cell_margins(hdr_cells[c_idx], top=120, bottom=120)
                            p_cell = hdr_cells[c_idx].paragraphs[0]
                            p_cell.alignment = WD_ALIGN_PARAGRAPH.LEFT
                            p_cell.runs[0].font.name = 'Times New Roman'
                            p_cell.runs[0].font.size = Pt(9)
                            p_cell.runs[0].bold = True
                            p_cell.runs[0].font.color.rgb = RGBColor(255, 255, 255)

                        # Style body cells
                        row_idx = 1
                        for line in lines[2:]:
                            if line.startswith("|-") or line.startswith("| -"):
                                continue
                            cols = [col.strip() for col in line.split("|")[1:-1]]
                            if not cols:
                                continue
                            row_cells = table.add_row().cells
                            bg_color = "F8F9FA" if row_idx % 2 == 1 else "FFFFFF"
                            
                            for c_idx, cell_text in enumerate(cols):
                                if c_idx < len(row_cells):
                                    row_cells[c_idx].text = ""
                                    self._set_cell_shading(row_cells[c_idx], bg_color)
                                    self._set_cell_margins(row_cells[c_idx], top=100, bottom=100)
                                    p_cell = row_cells[c_idx].paragraphs[0]
                                    p_cell.alignment = WD_ALIGN_PARAGRAPH.LEFT
                                    p_cell.paragraph_format.line_spacing = 1.0
                                    
                                    runs = self._clean_markdown_inline(cell_text)
                                    for text_run, is_bold, is_italic, is_code in runs:
                                        r = p_cell.add_run(text_run)
                                        r.font.name = 'Times New Roman'
                                        r.font.size = Pt(9)
                                        r.bold = is_bold
                                        r.italic = is_italic
                                        if is_code:
                                            r.font.name = 'Courier New'
                                            r.font.size = Pt(8.5)
                            row_idx += 1
                    
                    doc.add_paragraph() # Spacer after table
                
                # Check if ASCII figure
                elif "+" in p and "-" in p and ("|" in p or "-->" in p or "==>" in p) and len(p.split("\n")) > 3:
                    p_fig = doc.add_paragraph()
                    p_fig.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p_fig.paragraph_format.left_indent = Cm(1.0)
                    r_fig = p_fig.add_run(p)
                    r_fig.font.name = 'Courier New'
                    r_fig.font.size = Pt(7.5)
                    r_fig.font.color.rgb = RGBColor(22, 160, 133)
                    
                    # Caption below
                    p_cap = doc.add_paragraph()
                    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    r_cap = p_cap.add_run(f"Figure {figure_counter}: Conceptual Workflow Matrix & Process Flow Diagram")
                    r_cap.font.name = 'Times New Roman'
                    r_cap.font.size = Pt(10)
                    r_cap.bold = True
                    r_cap.italic = True
                    figure_counter += 1
                
                # Normal paragraph text
                else:
                    if p.startswith("### ") or p.startswith("## "):
                        sub_text = p.replace("### ", "").replace("## ", "").strip()
                        p_sub = doc.add_paragraph()
                        p_sub.paragraph_format.space_before = Pt(10)
                        p_sub.paragraph_format.space_after = Pt(4)
                        r_sub = p_sub.add_run(sub_text)
                        r_sub.font.name = 'Times New Roman'
                        r_sub.font.size = Pt(11.5)
                        r_sub.bold = True
                        r_sub.font.color.rgb = RGBColor(52, 73, 94)
                    else:
                        p_body = doc.add_paragraph()
                        p_body.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                        p_body.paragraph_format.line_spacing = 1.15
                        p_body.paragraph_format.first_line_indent = Cm(0.7) # Indent first line
                        
                        runs = self._clean_markdown_inline(p)
                        for text_run, is_bold, is_italic, is_code in runs:
                            r = p_body.add_run(text_run)
                            r.bold = is_bold
                            r.italic = is_italic
                            if is_code:
                                r.font.name = 'Courier New'
                                r.font.size = Pt(10)

        # --- REFERENCES ---
        ref_content = report_sections.get("references", "")
        if ref_content:
            doc.add_page_break()
            p_head = doc.add_paragraph()
            run_head = p_head.add_run("REFERENCES")
            run_head.font.name = 'Times New Roman'
            run_head.font.size = Pt(13)
            run_head.bold = True
            run_head.font.color.rgb = RGBColor(44, 62, 80)
            
            ref_paragraphs = ref_content.split("\n\n")
            for rp in ref_paragraphs:
                rp = rp.strip()
                if rp:
                    p_ref = doc.add_paragraph()
                    p_ref.paragraph_format.line_spacing = 1.15
                    p_ref.paragraph_format.left_indent = Cm(1.0)
                    p_ref.paragraph_format.first_line_indent = Cm(-1.0) # Hanging indent!
                    
                    runs = self._clean_markdown_inline(rp)
                    for text_run, is_bold, is_italic, is_code in runs:
                        r = p_ref.add_run(text_run)
                        r.font.name = 'Times New Roman'
                        r.font.size = Pt(10)
                        r.bold = is_bold
                        r.italic = is_italic
                        if is_code:
                            r.font.name = 'Courier New'
                            r.font.size = Pt(9.5)

        # --- APPENDICES ---
        appendix_content = report_sections.get("appendices", "")
        if appendix_content:
            doc.add_page_break()
            p_head = doc.add_paragraph()
            run_head = p_head.add_run("APPENDICES")
            run_head.font.name = 'Times New Roman'
            run_head.font.size = Pt(13)
            run_head.bold = True
            run_head.font.color.rgb = RGBColor(44, 62, 80)
            
            lines = appendix_content.split("\n")
            in_code_block = False
            code_lines = []
            
            for line in lines:
                line_strip = line.strip()
                if line_strip.startswith("```"):
                    if in_code_block:
                        in_code_block = False
                        p_code = doc.add_paragraph()
                        p_code.paragraph_format.left_indent = Cm(0.5)
                        r_code = p_code.add_run("\n".join(code_lines))
                        r_code.font.name = 'Courier New'
                        r_code.font.size = Pt(8.5)
                        r_code.font.color.rgb = RGBColor(41, 128, 185)
                        code_lines = []
                    else:
                        in_code_block = True
                    continue
                
                if in_code_block:
                    code_lines.append(line)
                else:
                    if line_strip.startswith("## "):
                        h_text = line_strip.replace("## ", "").strip()
                        p_h = doc.add_paragraph()
                        p_h.paragraph_format.space_before = Pt(14)
                        r_h = p_h.add_run(h_text)
                        r_h.font.name = 'Times New Roman'
                        r_h.font.size = Pt(12)
                        r_h.bold = True
                    elif line_strip.startswith("### "):
                        h_text = line_strip.replace("### ", "").strip()
                        p_h = doc.add_paragraph()
                        p_h.paragraph_format.space_before = Pt(10)
                        r_h = p_h.add_run(h_text)
                        r_h.font.name = 'Times New Roman'
                        r_h.font.size = Pt(11)
                        r_h.bold = True
                    elif line_strip.startswith("- "):
                        p_list = doc.add_paragraph()
                        p_list.paragraph_format.left_indent = Cm(0.5)
                        runs = self._clean_markdown_inline(line_strip)
                        for text_run, is_bold, is_italic, is_code in runs:
                            r = p_list.add_run(text_run)
                            r.bold = is_bold
                            r.italic = is_italic
                    elif line_strip:
                        p_text = doc.add_paragraph()
                        runs = self._clean_markdown_inline(line_strip)
                        for text_run, is_bold, is_italic, is_code in runs:
                            r = p_text.add_run(text_run)
                            r.bold = is_bold
                            r.italic = is_italic

        # Save document
        doc.save(filepath)

docx_service = DocxService()
