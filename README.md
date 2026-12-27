# ml-maps-mcp-server

An [MCP](https://modelcontextprotocol.io) server that lets any LLM agent search the papers of
[ML Maps](https://ml-maps-blue.vercel.app): **197,584 papers from 22 AI/ML venues**, searched by meaning and keywords together,
and sorted into areas, topics and niches.

## Features

- **Hybrid search.** Meaning (embeddings) and keywords (BM25) are merged; a search returns its 600 best matches.
- **Filters.** Venue, year range, topic and niche.
- **The map's structure.** About 14 areas, 80 topics and 370 niches, each with a name and a paper count.
- **Nearest papers.** Every paper comes with its 10 neighbours by meaning.
- **No key needed.** It reads the public ML Maps site. Set `ML_MAPS_URL` to use your own deployment.

## Tools

| Tool | What it does |
| --- | --- |
| `search_papers` | Search by meaning and keywords; filter by venues, years, topics, niche; 20 per page |
| `get_paper` | One paper in full, with the 10 nearest papers |
| `paper_links` | The arXiv page and PDF (found by title) and Scholar, Semantic Scholar and DBLP searches |
| `list_venues` | The 22 venues, with paper counts |
| `list_topics` | The topics, with their area, optionally for one area |
| `list_niches` | The niches, by topic or a word of the name |

## Install

Requires [uv](https://docs.astral.sh/uv/).

### Claude Code

```bash
claude mcp add --scope user ml-maps -- uvx --from git+https://github.com/mahdikhashan/ml-maps-mcp-server ml-maps-mcp
```

### Claude Desktop, Cursor and other clients

```json
{
  "mcpServers": {
    "ml-maps": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/mahdikhashan/ml-maps-mcp-server", "ml-maps-mcp"]
    }
  }
}
```

### As an HTTP server

```bash
uvx --from git+https://github.com/mahdikhashan/ml-maps-mcp-server ml-maps-mcp --transport streamable-http --host 127.0.0.1 --port 8000
```

Clients then connect to `http://127.0.0.1:8000/mcp`. The server has no authentication: put it behind one before exposing it.

## Examples

- "Find ICLR 2024 and 2025 papers on graph neural networks and summarise the three newest."
- "Which niches are in the Large Language Models area? Search the biggest one for papers on evaluation."
- "Show papers close to this one and where I can read them."

## Development

```bash
uv venv && uv pip install -e . && .venv/bin/python tests/smoke_test.py
```

The test calls the live site, so it needs the network.

## Licence

Apache-2.0. The papers' titles, authors and abstracts belong to their authors and venues.
