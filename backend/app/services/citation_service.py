import re
from typing import Dict, List, Any

class CitationService:
    """
    CitationService formats gathered web sources into formal academic referencing formats
    (APA 7th Edition, IEEE, MLA) and injects inline citations into Markdown text.
    """
    def format_apa7(self, source: dict) -> str:
        """
        Formats a source dictionary into APA 7th Edition string.
        
        Args:
            source (dict): Source dictionary containing title, url, author, published_date, etc.
            
        Returns:
            str: APA 7th Edition citation string.
        """
        author = source.get("author") or source.get("site_name") or "Anonymous"
        
        # Format year safely
        year = "n.d."
        pub_date = source.get("published_date") or ""
        year_match = re.search(r'\d{4}', pub_date)
        if year_match:
            year = year_match.group()
            
        title = source.get("title") or "Untitled Source"
        site_name = source.get("site_name") or source.get("journal") or ""
        url = source.get("url") or ""
        doi = source.get("doi") or ""
        
        # Build APA string
        ref = f"{author}. ({year}). *{title}*."
        if site_name:
            ref += f" {site_name}."
        if doi:
            ref += f" https://doi.org/{doi}"
        elif url:
            ref += f" Retrieved from {url}"
        return ref

    def format_ieee(self, source: dict, index: int) -> str:
        """Formats a source dictionary into IEEE style."""
        author = source.get("author") or source.get("site_name") or "Anonymous"
        title = source.get("title") or "Untitled Source"
        site_name = source.get("site_name") or source.get("journal") or ""
        url = source.get("url") or ""
        
        pub_date = source.get("published_date") or ""
        year = "n.d."
        year_match = re.search(r'\d{4}', pub_date)
        if year_match:
            year = year_match.group()

        ref = f"[{index}] {author}, \"{title},\""
        if site_name:
            ref += f" *{site_name}*,"
        ref += f" {year}."
        if url:
            ref += f" [Online]. Available: {url}"
        return ref

    def format_mla(self, source: dict) -> str:
        """Formats a source dictionary into MLA 9th style."""
        author = source.get("author") or source.get("site_name") or "Anonymous"
        title = source.get("title") or "Untitled Source"
        site_name = source.get("site_name") or source.get("journal") or ""
        url = source.get("url") or ""
        
        pub_date = source.get("published_date") or ""
        year = "n.d."
        year_match = re.search(r'\d{4}', pub_date)
        if year_match:
            year = year_match.group()

        ref = f"{author}. \"{title}.\""
        if site_name:
            ref += f" *{site_name}*,"
        ref += f" {year},"
        if url:
            ref += f" {url}."
        return ref

    def generate_citation_key(self, source: dict) -> str:
        """
        Generates a standard AuthorYear key (e.g. Smith2023).
        
        Args:
            source (dict): Source dictionary.
            
        Returns:
            str: Alphanumeric citation key.
        """
        author = source.get("author") or "Unknown"
        if author == "Unknown":
            author_last = "Anon"
        else:
            author_last = re.sub(r'[^a-zA-Z]', '', author.split()[-1]) or "Anon"
            
        year = "n.d."
        pub_date = source.get("published_date") or ""
        year_match = re.search(r'\d{4}', pub_date)
        if year_match:
            year = year_match.group()
            
        return f"{author_last}{year}"

    def build_reference_list(self, inline_citation_index: List[dict], style: str = "apa7") -> str:
        """
        Builds the complete hanging-indented bibliography list in Markdown.
        
        Args:
            inline_citation_index (List[dict]): List of source dictionaries that were cited in the paper.
            style (str): Referencing style ("apa7", "ieee", "mla").
            
        Returns:
            str: Reference list in Markdown.
        """
        if not inline_citation_index:
            return "*No cited references recorded.*"
            
        style = style.lower()
        
        if style == "ieee":
            # IEEE is ordered numerically based on index
            refs = []
            for idx, s in enumerate(inline_citation_index):
                refs.append(self.format_ieee(s, idx + 1))
            return "\n\n".join(refs)
            
        elif style == "mla":
            # MLA is sorted alphabetically
            sorted_index = sorted(inline_citation_index, key=lambda x: x.get("author", "").lower())
            refs = []
            for s in sorted_index:
                refs.append(self.format_mla(s))
            return "\n\n".join([f"{r}" for r in refs])
            
        else: # Default: APA 7th Edition
            # APA is sorted alphabetically and usually has a hanging indent in CSS/PDF
            sorted_index = sorted(inline_citation_index, key=lambda x: x.get("author", "").lower())
            refs = []
            for s in sorted_index:
                refs.append(self.format_apa7(s))
            return "\n\n".join([f"{r}" for r in refs])

    def inject_inline_citations(self, text: str, inline_citation_index: List[dict], style: str = "apa7") -> str:
        """
        Scans draft text for [CITATION:key] markers and replaces them with standard inline styles.
        
        Args:
            text (str): Raw Markdown draft text.
            inline_citation_index (List[dict]): Citation metadata lookup containing keys.
            style (str): Target citation format ("apa7", "ieee", "mla").
            
        Returns:
            str: Text with fully formatted inline citations.
        """
        style = style.lower()
        key_lookup = {item["key"]: item for item in inline_citation_index}
        
        # Track order of appearance for IEEE style
        ieee_key_mapping = {}
        ieee_counter = 1
        
        def replace_match(match):
            nonlocal ieee_counter
            key = match.group(1)
            if key not in key_lookup:
                # Return placeholder if citation key is missing from sources
                return "(Unknown Citation)"
                
            item = key_lookup[key]
            author = item["author"] or "Unknown"
            
            # Safely format last name
            if author == "Unknown":
                author_last = "Anon"
            else:
                author_last = author.split()[-1] if len(author.split()) > 0 else "Anon"
                
            year = "n.d."
            year_match = re.search(r'\d{4}', str(item.get("year", "")))
            if year_match:
                year = year_match.group()

            if style == "ieee":
                if key not in ieee_key_mapping:
                    ieee_key_mapping[key] = ieee_counter
                    ieee_counter += 1
                return f"[{ieee_key_mapping[key]}]"
                
            elif style == "mla":
                return f"({author_last})"
                
            else: # Default: apa7
                return f"({author_last}, {year})"

        # Find and replace all matches of pattern [CITATION:key]
        pattern = r'\[CITATION:([a-zA-Z0-9_\-\.]+)\]'
        updated_text = re.sub(pattern, replace_match, text)
        return updated_text

citation_service = CitationService()
