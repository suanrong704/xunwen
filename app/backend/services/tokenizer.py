from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache

import jieba

from backend.config import STOPWORDS_FILE, TOKEN_RULES_FILE

_WHITESPACE_RE = re.compile(r"\s+")
_ISO_DATE_RE = re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)")


@lru_cache(maxsize=1)
def _load_rules() -> dict:
    return json.loads(TOKEN_RULES_FILE.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _load_stopwords() -> frozenset[str]:
    multi_char = {
        line.strip().casefold()
        for line in STOPWORDS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    }
    single_char = {
        str(word).casefold()
        for word in _load_rules().get("single_char_stopwords", [])
        if str(word)
    }
    return frozenset(multi_char | single_char)


def normalize_lookup_text(text: str) -> str:
    rules = _load_rules()
    normalized = unicodedata.normalize(rules["unicode_form"], text)
    if rules.get("casefold", True):
        normalized = normalized.casefold()
    normalized = normalized.replace("\u3000", " ")
    date_pattern = rules.get("chinese_date_pattern")
    if date_pattern:
        normalized = re.sub(
            date_pattern,
            lambda match: (
                f"{int(match.group(1)):04d}-"
                f"{int(match.group(2)):02d}-"
                f"{int(match.group(3)):02d}"
            ),
            normalized,
        )
    normalized = re.sub(rules["remove_hyphen_pattern"], "", normalized)
    return _WHITESPACE_RE.sub(" ", normalized).strip()


def _tokenize_segment(text: str, stopwords: frozenset[str]) -> list[str]:
    if not text:
        return []
    tokens: list[str] = []
    for raw_token in jieba.lcut_for_search(text):
        token = raw_token.strip()
        if not token or not any(char.isalnum() for char in token):
            continue
        if token in stopwords:
            continue
        tokens.append(token)
    return tokens


def normalize_tokens(text: str) -> list[str]:
    normalized = normalize_lookup_text(text)
    if not normalized:
        return []
    stopwords = _load_stopwords()
    tokens: list[str] = []
    cursor = 0
    for match in _ISO_DATE_RE.finditer(normalized):
        tokens.extend(_tokenize_segment(normalized[cursor : match.start()], stopwords))
        tokens.append(match.group(0))
        cursor = match.end()
    tokens.extend(_tokenize_segment(normalized[cursor:], stopwords))
    return tokens
