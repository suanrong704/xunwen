from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache

import jieba

from backend.config import STOPWORDS_FILE, TOKEN_RULES_FILE

_WHITESPACE_RE = re.compile(r"\s+")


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
    normalized = re.sub(rules["remove_hyphen_pattern"], "", normalized)
    return _WHITESPACE_RE.sub(" ", normalized).strip()


def normalize_tokens(text: str) -> list[str]:
    normalized = normalize_lookup_text(text)
    if not normalized:
        return []
    stopwords = _load_stopwords()
    tokens: list[str] = []
    for raw_token in jieba.lcut_for_search(normalized):
        token = raw_token.strip()
        if not token or not any(char.isalnum() for char in token):
            continue
        if token in stopwords:
            continue
        tokens.append(token)
    return tokens
