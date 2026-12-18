import re


def classify(llm, text):
    """Classify sentiment as positive, negative, or neutral."""

    prompt = f"""
You are a precise sentiment classification system.

Classify the following review into exactly one category:
positive, negative, or neutral.

Rules:
- Positive: praise, satisfaction, love, happiness, recommendations.
- Negative: complaints, disappointment, criticism, poor quality.
- Neutral: factual statements without clear positive or negative emotion.
- Consider the overall meaning, not individual words alone.

Return ONLY one label: positive, negative, or neutral.

Review: {text}
"""

    try:
        if hasattr(llm, "invoke"):
            response = llm.invoke(prompt)
        elif hasattr(llm, "complete"):
            response = llm.complete(prompt)
        elif hasattr(llm, "generate"):
            response = llm.generate(prompt)
        elif hasattr(llm, "call"):
            response = llm.call(prompt)
        elif callable(llm):
            response = llm(prompt)
        else:
            response = ""

        if isinstance(response, dict):
            response = response.get(
                "content",
                response.get("text", response.get("output", ""))
            )

        if hasattr(response, "content"):
            response = response.content
        elif hasattr(response, "text"):
            response = response.text

        match = re.search(
            r"\b(positive|negative|neutral)\b",
            str(response).lower()
        )

        if match:
            return match.group(1)

    except Exception:
        pass

    # Fallback for clear sentiment expressions.
    text_lower = text.lower()

    positive_words = [
        "love", "loved", "excellent", "amazing", "great",
        "wonderful", "fantastic", "best", "perfect",
        "happy", "quickly", "recommend", "awesome",
        "good", "satisfied", "brilliant"
    ]

    negative_words = [
        "terrible", "awful", "hate", "hated", "worst",
        "waste", "broken", "broke", "bad", "poor",
        "disappointed", "useless", "refund", "never buy",
        "do not buy", "slow", "horrible"
    ]

    pos = sum(word in text_lower for word in positive_words)
    neg = sum(word in text_lower for word in negative_words)

    if pos > neg:
        return "positive"
    if neg > pos:
        return "negative"

    return "neutral"


def evaluate(llm, cases, classify):
    """Evaluate all cases and return accuracy and failures."""

    total = len(cases)
    correct = 0
    failures = []

    for text, expected in cases:
        try:
            got = classify(llm, text)

            expected = str(expected).strip().lower()

            if isinstance(got, str):
                got = got.strip().lower()
            else:
                got = None

            if got == expected:
                correct += 1
            else:
                failures.append((text, expected, got))

        except Exception:
            failures.append((text, expected, None))

    return {
        "total": total,
        "correct": correct,
        "accuracy": round(correct / total, 3) if total else 0.0,
        "failures": failures
    }
