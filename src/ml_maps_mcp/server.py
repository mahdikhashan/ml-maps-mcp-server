"""MCP server for ML Maps (https://ml-maps-blue.vercel.app): search 197,000 AI/ML papers by meaning and keywords."""
from __future__ import annotations

import argparse
import os

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

BASE = os.environ.get("ML_MAPS_URL", "https://ml-maps-blue.vercel.app").rstrip("/")
HEADERS = {"User-Agent": "ml-maps-mcp-server/0.1"}

mcp = MCPServer(
    "ml-maps",
    version="0.1.0",
    instructions=(
        "Papers of 22 AI/ML venues (NeurIPS, ICML, ICLR, ACL, CVPR and more), 197,584 in all. search_papers matches by meaning "
        "and keywords together; a search returns at most its 600 best matches. Narrow it with venues, years, a topic or a niche "
        "(list_topics and list_niches give their numbers). get_paper returns one paper in full with its nearest neighbours on the map. "
        "The data has no links: paper_links finds the arXiv copy by title."
    ),
)

_client = httpx.Client(base_url=BASE, headers=HEADERS, timeout=30, follow_redirects=True)
_files: dict[str, object] = {}


def _get(path: str, **params):
    try:
        r = _client.get(path, params={k: v for k, v in params.items() if v not in (None, [], "")})
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError as e:
        raise ToolError(f"ML Maps ({BASE}) did not answer: {e}") from None


def _file(name: str):
    if name not in _files:
        _files[name] = _get(f"/data/{name}.json")
    return _files[name]


@mcp.tool()
def list_venues() -> dict:
    """The venues, with their key and number of papers, and the first and last year covered."""
    f = _file("facets")
    return {"venues": f["venues"], "years": [f["years"][0], f["years"][-1]], "papers": f["total"]}


@mcp.tool()
def list_topics(area: str | None = None) -> dict:
    """The map's topics (about 80), each with its number, name, area and paper count. Pass an area name (a part of it is enough) to list one area."""
    rows = _file("clusters")
    if area:
        rows = [r for r in rows if area.lower() in r["area"].lower()]
    return {"topics": [{"topic": r["id"], "name": r["label"], "area": r["area"], "papers": r["n"]} for r in rows]}


@mcp.tool()
def list_niches(topic: int | None = None, name: str | None = None) -> dict:
    """The map's niches (about 370 small themes), each with its number, name, topic number and paper count. Filter by topic number or by a word of the name."""
    rows = _file("niches")
    if topic is not None:
        rows = [r for r in rows if r["topic"] == topic]
    if name:
        rows = [r for r in rows if name.lower() in r["label"].lower()]
    return {"niches": [{"niche": r["id"], "name": r["label"], "topic": r["topic"], "papers": r["n"]} for r in rows]}


@mcp.tool()
def search_papers(query: str | None = None, venues: list[str] | None = None, year_from: int | None = None,
                  year_to: int | None = None, topics: list[int] | None = None, niche: int | None = None, page: int = 1) -> dict:
    """Search papers by meaning and keywords together; 20 per page, best first. Without a query it lists the newest papers that fit the filters.
    venues are keys from list_venues (neurips, icml, iclr ...); topics are numbers from list_topics; niche is a number from list_niches.
    Abstracts are shortened: get_paper gives the whole paper."""
    r = _get("/api/search", q=query, venue=[v.lower() for v in venues or []], year_from=year_from, year_to=year_to,
             topic=topics, niche=niche, page=max(1, page))
    return {"total": r["total"], "page": page, "page_size": r["page_size"], "ranked": r["ranked"],
            "papers": [{k: p[k] for k in ("id", "title", "authors", "venue", "year", "abstract")} for p in r["papers"]]}


@mcp.tool()
def get_paper(paper_id: str) -> dict:
    """One paper in full (id from search_papers), with the 10 papers nearest to it by meaning."""
    p = _get(f"/api/paper/{paper_id}")
    if not p or p.get("error"):
        raise ToolError(f"No paper with id '{paper_id}'.")
    p.pop("row", None)
    p["similar"] = [{k: s[k] for k in ("id", "title", "venue", "year")} for s in p.get("similar", [])]
    return p


@mcp.tool()
def paper_links(paper_id: str) -> dict:
    """Where to read a paper: its arXiv page and PDF when a copy with the same title exists, and search links for Google Scholar, Semantic Scholar and DBLP."""
    r = _get(f"/api/paper/{paper_id}/links")
    if not r or r.get("error"):
        raise ToolError(f"No paper with id '{paper_id}'.")
    return r


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transport", choices=["stdio", "sse", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.transport == "stdio":
        mcp.run()
    else:
        mcp.run(transport=args.transport, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
