def recall_at_k(retrieved, relevant, k):
    """Fraction of relevant documents appearing in the top k."""
    if not relevant:
        return 0.0

    top_k = retrieved[:max(0, k)]
    found = len(set(top_k) & set(relevant))

    return found / len(set(relevant))


def mrr(runs):
    """Mean reciprocal rank over (retrieved, relevant) pairs."""
    if not runs:
        return 0.0

    total = 0.0

    for retrieved, relevant in runs:
        relevant = set(relevant)

        for rank, doc in enumerate(retrieved, start=1):
            if doc in relevant:
                total += 1.0 / rank
                break

    return total / len(runs)
