import re

def rerank(llm, question, chunks, k=3):
    """Return the k most relevant chunks, best first."""

    if not chunks or k <= 0:
        return []

    if len(chunks) == 1:
        return chunks[:k]

    numbered = "\n".join(
        f"{i + 1}. {chunk}"
        for i, chunk in enumerate(chunks)
    )

    prompt = (
        "You are a precise document relevance ranker.\n"
        "Rank the following passages by relevance to the question.\n"
        "Return ONLY the passage numbers, from most relevant "
        "to least relevant, separated by commas.\n"
        "Do not invent numbers.\n\n"
        f"Question: {question}\n\n"
        f"Passages:\n{numbered}\n\n"
        "Ranking:"
    )

    try:
        response = llm.ask(prompt)

        if not isinstance(response, str):
            response = str(response)

        # Extract all numbers in the order they appear.
        numbers = re.findall(r'\d+', response)

        ranked = []
        seen = set()

        for number in numbers:
            idx = int(number) - 1

            if 0 <= idx < len(chunks) and idx not in seen:
                ranked.append(idx)
                seen.add(idx)

        # Preserve original relative order for omitted chunks.
        for idx in range(len(chunks)):
            if idx not in seen:
                ranked.append(idx)

        return [chunks[i] for i in ranked[:k]]

    except Exception:
        return chunks[:k]
