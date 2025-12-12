"""
Pattern matching module for Frogbit

Converts Frogbit patterns with ~(varname) capture syntax to Python regex
and extracts captured variables.
"""

import re
from typing import Dict, Optional, Tuple


class PatternMatcher:
    """Handles Frogbit pattern matching with capture groups"""
    
    @staticmethod
    def frogbit_to_regex(pattern: str) -> Tuple[str, list]:
        """
        Convert a Frogbit pattern to a Python regex pattern
        
        Args:
            pattern: Frogbit pattern with ~(varname) capture syntax
            
        Returns:
            Tuple of (regex_pattern, list_of_capture_names)
            
        Examples:
            "[~(section)]" -> (r"\\[(.*?)\\]", ["section"])
            "~(variable)=~(value)" -> (r"(.*?)=(.*)", ["variable", "value"])
            "Total for ~(town), ~(month) ~(year): ~(total)" ->
                (r"Total for (.*?), (.*?) (.*?): (.*)", ["town", "month", "year", "total"])
        """
        capture_names = []
        regex_pattern = pattern
        
        # Find all ~(varname) patterns
        # Use a regex to find them
        capture_pattern = r'~\(([^)]+)\)'
        
        # Find all captures and their names
        for match in re.finditer(capture_pattern, pattern):
            var_name = match.group(1)
            capture_names.append(var_name)
        
        # Replace ~(varname) with (.*?) for non-greedy matching
        # We use (.*?) instead of (.*) to match the shortest possible string
        regex_pattern = re.sub(capture_pattern, r'(.*?)', regex_pattern)
        
        # Escape special regex characters that aren't part of our captures
        # But we need to do this BEFORE we add the captures
        # Actually, we need to be more careful here...
        
        # Let's rebuild this more carefully:
        # 1. Split the pattern by ~(varname) markers
        # 2. Escape each literal part
        # 3. Join with (.*?) capture groups
        
        parts = re.split(capture_pattern, pattern)
        
        # parts will be: [literal, varname, literal, varname, ..., literal]
        # We need to escape the literals and replace varnames with captures
        
        result = ""
        capture_names = []
        
        for i, part in enumerate(parts):
            if i % 2 == 0:
                # This is a literal part - escape it
                result += re.escape(part)
            else:
                # This is a variable name - add to capture list
                # (the actual capture group was already added by the previous literal)
                capture_names.append(part)
                # Add a non-greedy capture group
                result += r'(.*?)'
        
        return result, capture_names
    
    @staticmethod
    def match(text: str, pattern: str) -> Optional[Dict[str, str]]:
        """
        Match text against a Frogbit pattern
        
        Args:
            text: The text to match
            pattern: Frogbit pattern with ~(varname) capture syntax
            
        Returns:
            Dictionary of captured variables if match succeeds, None otherwise
            
        Examples:
            match("[printers]", "[~(section)]") -> {"section": "printers"}
            match("LPT1=Hewlett Packard", "~(var)=~(val)") -> {"var": "LPT1", "val": "Hewlett Packard"}
        """
        regex_pattern, capture_names = PatternMatcher.frogbit_to_regex(pattern)
        
        # Try to match the entire string
        match_obj = re.fullmatch(regex_pattern, text)
        
        if not match_obj:
            return None
        
        # Extract captured groups
        captures = {}
        for i, name in enumerate(capture_names):
            captures[name] = match_obj.group(i + 1)
        
        return captures

