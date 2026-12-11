# Permission-Aware Knowledge Retrieval (RAG retrieval layer)

A small, tested retrieval system for an IT knowledge base. It loads articles, splits them into chunks with metadata, finds the passages that best answer a question, and returns each result with its source. Results are filtered by the user's role **before** ranking, so restricted content can never be returned. A sync step keeps the index aligned with the source articles, so changed content is refreshed and deleted content is removed.

This is the retrieval half of a retrieval-augmented generation (RAG) pipeline. It does not generate answers. I built it to practise the data and search side of knowledge systems: ingestion, chunking, metadata, retrieval quality testing and access control.

## The data

All content is **simulated**. The knowledge base is 14 short IT articles that I wrote (password changes and resets, Wi-Fi, printing, VPN, shared drives, email, Windows updates, server updates, firewall change requests, backups and disaster recovery). Each article is a Markdown file with front matter:

```
---
id: KB-002
title: Resetting a forgotten password
audience: all          # all, staff or it
owner: IT Service Desk
last_updated: 2026-11-02
---
```

Articles were deliberately written to overlap, so retrieval is not trivial: changing and resetting a password, staff and public Wi-Fi, Windows and server updates, backups and disaster recovery.

## How it works

1. **Load and check the articles** (`loader.py`). Reads each article and checks its header: all required fields are there, the id looks right, the audience is one of the allowed values, and no two articles share an id. If anything is wrong, it lists every problem and stops. This caught a capitalised `Staff` audience and a mistyped id while I was building it.
2. **Split articles into chunks** (`chunker.py`). Searching a whole article is too blunt, so each article is cut into smaller pieces called chunks. Each `##` heading starts a new chunk, and very long sections are cut into overlapping pieces. Every chunk remembers where it came from: the article id, title, heading, audience, date and file. The title and heading are added to the front of the text that gets searched, so a short chunk still makes sense on its own.
3. **Search the chunks** (`search.py`, `embed_search.py`). There are two ways to search, so I could compare them:
   - **Keyword search (TF-IDF)** finds chunks that share words with the question, and gives more weight to rarer words.
   - **Embedding search** turns the question and each chunk into a list of numbers that captures their meaning (using the `all-MiniLM-L6-v2` model), then returns the chunks whose numbers are closest to the question's. This can match a question and an article that use different words for the same idea.
4. **Check permissions before ranking.** Each user has a role. Students see `all` articles, staff see `all` and `staff`, and IT sees everything. Chunks the user isn't allowed to see are removed *before* the search ranks anything, so they can never appear in the results, however well they match. An unknown role causes an error and gets no access.
5. **Ignore weak matches.** Embedding search drops any result below a similarity of 0.25, so a question with no good answer returns nothing instead of a confident wrong one. This number was my first guess and I haven't tuned it.
6. **Keep the index up to date** (`sync_index.py`). Each article gets a fingerprint (a hash) of its content, including its audience. When the sync runs, new and changed articles are re-chunked and re-embedded, unchanged articles are skipped, and deleted articles are removed from the index. Changing an article's audience counts as a change, so permissions stay correct.

## Evaluation

I measured retrieval quality with fixed question sets, in the same way I measured forecast error in an earlier project. Each question has an expected article, and some questions have an article that must **not** be returned for that role.

- **Development set:** 18 questions with an expected article, plus 3 permission checks. I used this while building.
- **Held-out set:** 6 questions with an expected article, plus 2 permission checks. I wrote these before seeing any embedding results and ran them once, after the method was fixed.

Metrics: **hit@1** (the expected article is the top result), **hit@3** (it is in the top three) and **MRR** (mean reciprocal rank, higher is better).

| Method | Set | hit@1 | hit@3 | MRR |
|---|---|---|---|---|
| Keyword (TF-IDF) | Development | 15/18 (0.833) | 17/18 (0.944) | 0.880 |
| Embeddings (MiniLM) | Development | 17/18 (0.944) | 18/18 (1.000) | 0.963 |
| Keyword (TF-IDF) | Held-out | 2/6 (0.333) | 4/6 (0.667) | 0.444 |
| Embeddings (MiniLM) | Held-out | 4/6 (0.667) | 6/6 (1.000) | 0.833 |

**Restricted content:** across both sets and both methods, 0 restricted chunks were returned, and every permission check passed (3 of 3 and 2 of 2).

### What the results show

- **Embeddings handled differently-worded questions that keyword search could not.** On the development set, "How do I get online on campus with my phone?" returned nothing from keyword search (no shared words with the Public Wi-Fi article) but found it with embeddings.
- **Keyword search failed on word forms and abbreviations.** On the held-out set it missed "How do I make photocopies?" (the article says "Photocopying") and "How long is backup data kept for the development server?" (the article says "Dev Server").
- **Embeddings are not better everywhere.** "How do I connect to the network from home?" found the VPN article first with keyword search, but embeddings ranked it third, behind the two Wi-Fi articles.
- **Near-duplicate articles are hard for both methods.** For "How can I connect my personal tablet to the internet at work?", both methods ranked Staff Wi-Fi above Public Wi-Fi. The staff article does mention personal devices, so the question is arguably ambiguous. I kept it as written and did not change it after seeing the result.
- **Both methods scored lower on the held-out set,** which is expected because I did not use those questions while building.

## Tests

Automated tests (pytest) cover the loader's validation, chunking (headings, metadata, unique ids, overlap), the permission filter for both search methods (a student never receives restricted chunks, an unknown role fails safely), the score cutoff, and the sync step (new articles added, unchanged articles not re-embedded, changed articles refreshed, deleted articles removed from results, audience changes applied). Embedding tests use a small fake embedder, so they run in seconds without downloading a model. GitHub Actions runs the tests on every push.

## Limitations

- **The data is simulated and small:** 14 articles. The scores are not evidence of how this would perform on a real knowledge base.
- **The held-out set has only 6 scored questions,** so one question moves the result by about 17 percentage points. The comparison supports "embeddings appear better on this data", not a firm conclusion.
- **The score cutoff of 0.25 was not tuned.** I have not tested how the system handles questions with no answer in the knowledge base.
- **The TF-IDF vocabulary is fitted on all chunks, including restricted ones.** No restricted text can be returned, but word statistics from restricted articles slightly influence scores for visible ones. A production system would use a separate index per audience.
- **Chunking is simple.** Heading-based splitting leaves some very short chunks, and long sections are split by word count, which can cut through a table.
- **The index is held in memory,** so the hash state is lost when the program ends. A real system would store it.
- **No answer generation.** The system returns passages and their sources, not a written answer.
- **Environment:** developed on Python 3.15; continuous integration runs on Python 3.13.

## Next steps

- Combine keyword and embedding scores (a hybrid) to fix cases like the VPN question.
- Rebuild the index on Azure AI Search, with the audience as a filterable field and a scheduled sync.
- Tune the score cutoff, and add questions that have no answer.
- Add a generation step that answers only from the retrieved passages and cites them.

## How to run

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt               # keyword search and tests
python -m pip install -r requirements-embeddings.txt    # adds sentence-transformers
python -m pytest
python src\evaluate.py --embeddings                     # development set
python src\evaluate.py --embeddings --heldout           # held-out set
```

## Project structure

```
kb/              the simulated knowledge base articles
eval/            question sets and saved results
src/             loader, chunker, search, embed_search, sync_index, evaluate
tests/           pytest tests
.github/workflows/tests.yml   continuous integration
```
