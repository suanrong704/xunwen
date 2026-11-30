from __future__ import annotations


def infer_scenario(name: str) -> str:
    scores = {"job": 0, "study": 0, "create": 0}
    lowered = name.casefold()
    for token in ("简历", "jd", "岗位"):
        scores["job"] += token in lowered
    for token in ("论文", "文献", "综述", "参考文献"):
        scores["study"] += token in lowered
    for token in ("文案", "品牌", "脚本", "选题"):
        scores["create"] += token in lowered
    best = max(scores.values())
    if best == 0:
        return "study"
    for scenario in ("job", "study", "create"):
        if scores[scenario] == best:
            return scenario
    raise AssertionError("unreachable")
