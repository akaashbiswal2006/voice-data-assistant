"""Natural Language Processing for data queries"""
import re
import pandas as pd
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class Intent(Enum):
    LOAD = "load"
    SHOW = "show"
    COUNT = "count"
    AVERAGE = "average"
    SUM = "sum"
    MIN = "min"
    MAX = "max"
    FILTER = "filter"
    GROUP = "group"
    SORT = "sort"
    CHART = "chart"
    HELP = "help"
    CLEAR = "clear"
    EXPORT = "export"
    UNKNOWN = "unknown"


@dataclass
class ParsedCommand:
    intent: Intent
    parameters: Dict[str, Any]
    confidence: float
    original_text: str


class NLPEngine:
    """Convert natural language to data operations"""

    def __init__(self):
        self.column_aliases = {}
        self.current_columns = []

    def update_columns(self, columns: List[str]):
        """Update known columns for better matching"""
        self.current_columns = [c.lower() for c in columns]
        for col in columns:
            self.column_aliases[col.lower()] = col
            col_lower = col.lower()
            # Add synonyms for common columns
            if col_lower == 'sales':
                self.column_aliases.update({
                    'revenue': col, 'income': col, 'total': col, 'sales_data': col
                })
            elif col_lower == 'price':
                self.column_aliases.update({'cost': col, 'rate': col})
            elif col_lower == 'quantity':
                self.column_aliases.update({'qty': col, 'amount': col})
            words = col_lower.replace('_', ' ').split()
            for word in words:
                if len(word) > 2:
                    self.column_aliases[word] = col

    def parse(self, text: str) -> ParsedCommand:
        """Parse natural language command"""
        text = text.lower().strip()

        # Remove filler words
        fillers = [
            "please", "can you", "could you", "would you", "kindly",
            "what is", "what are", "tell me", "give me",
            "the", "a", "an", "of", "for", "in", "on", "at"
        ]
        for filler in fillers:
            text = re.sub(r'\b' + re.escape(filler) + r'\b', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()

        # Try each intent
        for intent in Intent:
            if intent == Intent.UNKNOWN:
                continue
            match = self._match_intent(intent, text)
            if match:
                return ParsedCommand(
                    intent=intent,
                    parameters=match,
                    confidence=0.8,
                    original_text=text
                )

        return ParsedCommand(
            intent=Intent.UNKNOWN,
            parameters={},
            confidence=0.0,
            original_text=text
        )

    def _match_intent(self, intent: Intent, text: str) -> Optional[Dict]:
        """Match text against intent patterns"""

        patterns = {
            Intent.LOAD: [
                r'load\s+(\w+)', r'open\s+(\w+)', r'read\s+(\w+)',
            ],
            Intent.SHOW: [
                r'show\s+(?:me\s+)?(?:the\s+)?(?:first\s+)?(\d+)?\s*(?:rows?|data|records?)',
                r'display\s+(?:first\s+)?(\d+)?', r'view\s+(?:first\s+)?(\d+)?',
            ],
            Intent.COUNT: [
                r'how many\s+rows?', r'how many\s+records?',
                r'count\s+rows?', r'count\s+records?',
                r'number\s+of\s+rows?', r'total\s+rows?',
            ],
            Intent.AVERAGE: [
                r'(?:average|mean|avg)\s+(?:of\s+)?(\w+)',
                r'what.*average.*(\w+)',
            ],
            Intent.SUM: [
                r'(?:sum|total)\s+(?:of\s+)?(\w+)',
                r'what.*total.*(\w+)',
            ],
            Intent.MIN: [
                r'(?:minimum|min|lowest)\s+(?:of\s+)?(\w+)',
            ],
            Intent.MAX: [
                r'(?:maximum|max|highest)\s+(?:of\s+)?(\w+)',
            ],
            Intent.FILTER: [
                # Symbol operators
                r'filter\s+(?:where\s+)?(\w+)\s*(>|<|>=|<=|==|=)\s*([\d.]+)',
                r'where\s+(\w+)\s*(>|<|>=|<=|==|=)\s*([\d.]+)',
                r'find\s+(\w+)\s*(>|<|>=|<=|==|=)\s*([\d.]+)',
                # Natural language operators
                r'filter\s+(?:where\s+)?(\w+)\s+greater\s+than\s+([\d.]+)',
                r'filter\s+(?:where\s+)?(\w+)\s+less\s+than\s+([\d.]+)',
                r'where\s+(\w+)\s+greater\s+than\s+([\d.]+)',
                r'find\s+(\w+)\s+greater\s+than\s+([\d.]+)',
                r'find\s+(\w+)\s+less\s+than\s+([\d.]+)',
            ],
            Intent.GROUP: [
                r'group\s+by\s+(\w+)', r'breakdown\s+by\s+(\w+)',
            ],
            Intent.SORT: [
                r'sort\s+(?:by\s+)?(\w+)\s*(asc|desc|ascending|descending)?',
                r'order\s+(?:by\s+)?(\w+)\s*(asc|desc|ascending|descending)?',
            ],
            Intent.CHART: [
                r'(?:make|create|show|plot|draw)\s+(?:a\s+)?(bar|line|pie|scatter|histogram|box)\s+chart',
                r'(?:chart|graph|plot|visualize)\s+(\w+)',
                r'(bar|line|pie|scatter|histogram|box)\s+chart',
                r'chart\s+(bar|line|pie|scatter|histogram|box)',
            ],
            Intent.HELP: [
                r'help|what can you do|commands|options',
            ],
            Intent.CLEAR: [
                r'clear|reset|start over',
            ],
            Intent.EXPORT: [
                r'(?:save|export|download)\s+(?:as\s+)?(\w+)?',
            ],
        }

        for pattern in patterns.get(intent, []):
            match = re.search(pattern, text)
            if match:
                return self._extract_params(intent, match)

        return None

    def _extract_params(self, intent: Intent, match) -> Dict:
        """Extract parameters from regex match"""
        params = {}
        groups = match.groups()

        if intent == Intent.LOAD and groups:
            params['filename'] = groups[0]
        elif intent == Intent.SHOW and groups and groups[0]:
            params['rows'] = int(groups[0])
        elif intent in [Intent.AVERAGE, Intent.SUM, Intent.MIN, Intent.MAX] and groups:
            params['column'] = self._find_column(groups[0])
        elif intent == Intent.FILTER and len(groups) >= 3:
            params['column'] = self._find_column(groups[0])
            op_raw = groups[1].lower()
            op_map = {
                '>': '>', 'gt': '>', 'greater than': '>', 'more than': '>',
                '<': '<', 'lt': '<', 'less than': '<',
                '==': '=', '=': '=', 'equal to': '=', 'equals': '=',
                '>=': '>=', '<=': '<=',
            }
            params['operator'] = op_map.get(op_raw, op_raw)
            params['value'] = float(groups[2])
        elif intent == Intent.GROUP and groups:
            params['column'] = self._find_column(groups[0])
        elif intent == Intent.SORT and groups:
            params['column'] = self._find_column(groups[0])
            params['ascending'] = groups[1] not in ['desc', 'descending'] if groups[1] else True
        elif intent == Intent.CHART:
            if groups:
                chart_word = groups[0]
                if chart_word in ['bar', 'line', 'pie', 'scatter', 'histogram', 'box']:
                    params['chart_type'] = chart_word
                else:
                    params['column'] = self._find_column(chart_word)
                    params['chart_type'] = 'bar'
        elif intent == Intent.EXPORT and groups and groups[0]:
            params['format'] = groups[0]

        return params

    def _find_column(self, name: str) -> Optional[str]:
        """Find actual column name from alias"""
        name_lower = name.lower()
        if name_lower in self.column_aliases:
            return self.column_aliases[name_lower]
        for alias, actual in self.column_aliases.items():
            if name_lower in alias or alias in name_lower:
                return actual
        return None


_nlp_engine = None


def get_nlp_engine() -> NLPEngine:
    global _nlp_engine
    if _nlp_engine is None:
        _nlp_engine = NLPEngine()
    return _nlp_engine