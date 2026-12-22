import re


def answer_with_context(llm, question, docs):
    stopwords = {
        "the", "is", "are", "a", "an", "and", "or", "of",
        "to", "in", "on", "for", "with", "what", "when",
        "where", "how", "who", "does", "do", "can", "i",
        "me", "my", "it", "be", "by", "from", "about"
    }

    def tokenize(text):
        words = re.findall(r"[a-z0-9]+", text.lower())
        result = set()

        for word in words:
            if word in stopwords:
                continue
            result.add(word)

            if word.endswith("ies") and len(word) > 4:
                result.add(word[:-3] + "y")
            elif word.endswith("s") and len(word) > 3:
                result.add(word[:-1])

        return result

    query_words = tokenize(question)

    if not docs:
        return llm.ask(question)

    scored = []

    for i, doc in enumerate(docs):
        overlap = query_words & tokenize(doc)
        score = len(overlap) / max(len(query_words), 1)
        scored.append((score, i, doc))

    scored.sort(key=lambda x: (-x[0], x[1]))

    selected = [
        doc for score, _, doc in scored if score > 0
    ]

    if not selected:
        selected = [scored[0][2]]

    prompt = (
        "Use this context to answer:\n"
        + "\n".join(selected)
        + "\n" + question
    )

    return llm.ask(prompt)
