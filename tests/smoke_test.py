"""End-to-end check: start the server over stdio and call each tool against the live site (needs the network)."""
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    params = StdioServerParameters(command=sys.executable, args=["-m", "ml_maps_mcp.server"])
    async with stdio_client(params) as (r, w), ClientSession(r, w) as s:
        await s.initialize()

        async def call(tool, **kw):
            res = await s.call_tool(tool, kw)
            assert not res.is_error, res
            sc = res.structured_content
            return sc if sc is not None else json.loads(res.content[0].text)

        assert len((await call("list_venues"))["venues"]) == 22
        assert len((await call("list_topics"))["topics"]) > 50
        assert (await call("list_niches", topic=0))["niches"]
        hits = await call("search_papers", query="graph neural networks", venues=["iclr"], year_from=2024)
        assert hits["total"] > 0 and hits["papers"][0]["venue"] == "iclr"
        pid = hits["papers"][0]["id"]
        assert (await call("get_paper", paper_id=pid))["similar"]
        assert "search" in await call("paper_links", paper_id=pid)
        assert (await call("search_papers"))["ranked"] is False
    print("ok")


asyncio.run(main())
