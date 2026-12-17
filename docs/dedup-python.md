# Signal Brief Dedup

Group English and Chinese headlines into news events on your own machine. The Python package uses [Signal Brief’s daily clustering engine](https://github.com/ChengTang1205/signal-brief/blob/dedup-v0.1.0/brief_runner/news_dedup_engine.py). It runs offline with the Python standard library. No API key, model download or account is needed.

## Install

Use Python 3.10 or newer. Install the prebuilt wheel from [GitHub Releases](https://github.com/ChengTang1205/signal-brief/releases/tag/dedup-v0.1.0).

```sh
python -m pip install https://github.com/ChengTang1205/signal-brief/releases/download/dedup-v0.1.0/signal_brief_dedup-0.1.0-py3-none-any.whl
```

For an offline install, copy the wheel to the target machine and run `python -m pip install --no-index ./signal_brief_dedup-0.1.0-py3-none-any.whl`. From a source checkout, use `python -m pip install .` in the repository root. Building from source needs Hatchling.

## Check the command line

The first two headlines describe the same phone launch. The third names another model.

```sh
printf '%s\n' 'Google launches Pixel 10' 'Google unveils Pixel 10' 'Google unveils Pixel 11' | signal-brief-dedup
```

The command writes one JSON array to standard output.

```json
[["Google launches Pixel 10", "Google unveils Pixel 10"], ["Google unveils Pixel 11"]]
```

For files, use UTF-8 text with one headline per line. Both commands below read the same file.

```sh
signal-brief-dedup headlines.txt > groups.json
python -m signal_brief_dedup - < headlines.txt
```

Omit the filename or use `-` to read standard input. The CLI accepts a UTF-8 byte order mark. It reports unreadable files, invalid UTF-8 and blank input on standard error and exits with status 2.

## Use in Python

```python
from signal_brief_dedup import group_headlines

titles = [
    "Google launches Nano Banana 3 image generator",
    "谷歌推出 Nano Banana 3 图像生成模型",
    "Google launches Nano Banana 2 image generator",
]
assert group_headlines(titles) == [titles[:2], titles[2:]]
```

`group_headlines` takes an iterable of strings. For a multiline string, pass `text.splitlines()`. It trims surrounding whitespace and skips blank lines. An empty batch returns `[]`. Each group keeps its input order, including repeated headlines. Groups appear in order of first occurrence, just as in the CLI.

### Match using translations you already have

If a feed supplies translated headlines, pass them in the same order as the originals. Here the two port headlines share no words. The engine compares the English versions and returns the original Chinese and English text together.

```python
from signal_brief_dedup import group_headlines

originals = [
    "港口因暴风雨暂停运营",
    "Orion opens its Paris office",
    "Storm closes the port",
]
translations = ["Port closed by storm", originals[1], originals[2]]
groups = group_headlines(originals, match_titles=translations)
assert groups == [[originals[0], originals[2]], [originals[1]]]
```

Only `match_titles` are used for clustering in this mode. Originals retain their whitespace. Both iterables must have the same length and contain nonblank strings. A length mismatch or a blank raises `ValueError`. A non-string item raises `TypeError`.

### Keep article IDs and get a representative

Pass a unique string ID per article to match the results to your records. Supply an article lead in `text`, or repeat the title to reproduce headline-only grouping.

```python
from signal_brief_dedup import NewsDeduplicator, NewsItem

items = [
    NewsItem("a", "Google launches Pixel 10", text="", source="Wire A"),
    NewsItem("b", "Google unveils Pixel 10", text="", source="Wire B"),
    NewsItem("c", "Google unveils Pixel 11", text="", source="Wire A"),
]
for event in NewsDeduplicator().cluster(items):
    print(event.representative_id, event.member_ids)
# a ('a', 'b')
# c ('c',)
```

This lower-level API returns `EventCluster` objects ranked by `signal_score`. Group size, similarity and the number of distinct sources affect the score. Treat it as a ranking heuristic. The representative ID identifies an input article and can change across batches.

## When to review the groups

- The engine compares words, character sequences, names and numbers. It does **no translation**. Cross-language matches depend on shared anchors such as “Nano Banana 3”. Translations with no overlap can land in separate groups.
- Similar wording can merge different events. Rules cover selected product versions, issuers and assets. Check the results against your own headlines before discarding any articles.
- Group a bounded time window at a time. The engine compares items within a batch, holds the batch in memory and does not filter by publication time. Adding more stories can change the groups.

See the [archived examples and audit](https://github.com/ChengTang1205/signal-brief/blob/dedup-v0.1.0/docs/audits/2026-12-dedup.md) for cases involving revenue reports, market alerts and product announcements.

## Reproduce the four cases and investigate a miss

From a checkout of [dedup-v0.1.0](https://github.com/ChengTang1205/signal-brief/tree/dedup-v0.1.0) with the wheel installed, run `python examples/verify_groups.py`. From a fresh checkout without installing anything, run `python -m examples.verify_groups` in the repository root. Both read the same [archived titles](https://github.com/ChengTang1205/signal-brief/blob/dedup-v0.1.0/tests/fixtures/dedup_top10_2026_12.json).

| Batch | Headlines | Expected group sizes | What could go wrong? |
| --- | ---: | --- | --- |
| Revenue | 14 | 14 singletons | A shared month hides distinct issuers. |
| Merger | 7 | 7 | The same talks get split by reporting angle. |
| Markets | 9 | 2 pairs and 5 singletons | Number formatting obscures a repeated price crossing. |
| Products | 11 | 5, 5, 1 | A hands-on review gets pulled into the announcement. |

The [script](https://github.com/ChengTang1205/signal-brief/blob/dedup-v0.1.0/examples/verify_groups.py) checks the membership of each pair within its batch. A pair assigned together against the expected labels counts as a false merge. A pair expected together but split counts as a miss. The cases were chosen to test specific rules. No general accuracy estimate follows from passing them.

A fifth batch illustrates a limitation. In the December 10 sample, rows 1, 2 and 4 mention Minis. Row 3 describes a Gemini work agent and omits the name. It stands alone in this replay. Look up the original story before deciding if the match was missed. A different batch can change the outcome because the engine weights terms by how often they occur across the batch.

[Try the browser playground](https://signal-brief-e8i.pages.dev/en/lab/play/?utm_source=github_package) for a lightweight approximation or [report a grouping error](https://github.com/ChengTang1205/signal-brief/issues/new?template=dedup.yml) using a minimal, redacted example.
