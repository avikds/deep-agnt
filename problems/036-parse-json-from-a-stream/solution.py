import json

def parse_stream(chunks):
    """Return (parsed_json, chunks_consumed), or (None, len(chunks)) if incomplete."""

    decoder = json.JSONDecoder()
    text = ""

    for i, chunk in enumerate(chunks):
        text += chunk

        # Remove optional Markdown JSON fences.
        cleaned = text.strip()

        if cleaned.startswith("```"):
            lines = cleaned.split("\n", 1)
            if len(lines) > 1:
                cleaned = lines[1]

            if cleaned.startswith("json"):
                cleaned = cleaned[4:].lstrip()

        # Find the beginning of the JSON object.
        start = cleaned.find("{")

        if start == -1:
            continue

        try:
            result, end = decoder.raw_decode(cleaned[start:])

            return result, i + 1

        except json.JSONDecodeError:
            continue

    return None, len(chunks)
