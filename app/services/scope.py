from app.models.schemas import Category, ScopeResult


CATEGORY_KEYWORDS: dict[Category, tuple[str, ...]] = {
    "deposit": ("押金", "保證金", "擔保金", "不退錢", "扣款"),
    "termination": (
        "提前退租",
        "退租",
        "解約",
        "終止租約",
        "終止租賃",
        "違約金",
        "租期未滿",
    ),
    "repair": (
        "修繕",
        "修理",
        "維修",
        "漏水",
        "壁癌",
        "損壞",
        "壞掉",
        "設備故障",
        "房東不修",
        "修繕費",
    ),
}


def classify_scope(question: str) -> ScopeResult:
    normalized_question = "".join(question.lower().split())
    scores = {
        category: sum(
            normalized_question.count("".join(keyword.lower().split()))
            for keyword in keywords
        )
        for category, keywords in CATEGORY_KEYWORDS.items()
    }
    category = max(scores, key=scores.get)
    if scores[category] == 0:
        return ScopeResult(in_scope=False, category=None)
    return ScopeResult(in_scope=True, category=category)
