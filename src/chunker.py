import re

def split_sections(body):
    """Split an article body into (heading, text) pairs on '## ' headings."""
    sections, heading, lines = [], None, []
    for line in body.splitlines():
        m = re.match(r"^##\s+(.*?)\s*#*\s*$", line)
        if m:
            sections.append((heading, "\n".join(lines).strip()))
            heading, lines = m.group(1).strip(), []
        else:
            lines.append(line)
    sections.append((heading, "\n".join(lines).strip()))
    return [(h, t) for h, t in sections if t]


def split_long(text, max_words=200, overlap=40):
    """Split very long text into overlapping word windows."""
    words = text.split()
    if len(words) <= max_words:
        return [text]
    step = max_words - overlap
    chunks, i = [], 0
    while True:
        chunks.append(" ".join(words[i:i + max_words]))
        if i + max_words >= len(words):
            break
        i += step
    return chunks


def chunk_article(article, max_words=200, overlap=40):
    chunks, n = [], 0
    for heading, text in split_sections(article["body"]):
        for piece in split_long(text, max_words, overlap):
            n += 1
            label = f'{article["title"]} - {heading}' if heading else article["title"]
            chunks.append({
                "chunk_id": f'{article["id"]}-{n:02d}',
                "doc_id": article["id"],
                "title": article["title"],
                "heading": heading,
                "audience": article["audience"],
                "last_updated": article["last_updated"],
                "source": article["source"],
                "text": piece,
                "embed_text": f"{label}\n{piece}",
            })
    return chunks


def chunk_all(articles, **kwargs):
    return [c for a in articles for c in chunk_article(a, **kwargs)]


if __name__ == "__main__":
    from loader import load_articles

    for c in chunk_all(load_articles()):
        print(c["chunk_id"], c["audience"], len(c["text"].split()), "words |", c["heading"])