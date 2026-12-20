import json, os

p = os.path.join(os.environ["APPDATA"], "AI4SResearchAgent", "storage", "library.json")
data = json.load(open(p, encoding="utf-8"))
papers = data["papers"]
print("papers type:", type(papers).__name__, "n:", len(papers))

items = papers.items() if isinstance(papers, dict) else [(pa.get("filename"), pa) for pa in papers]
for key, pa in items:
    if "img" in str(key):
        print("\n=== PAPER key:", key, "===")
        if isinstance(pa, dict):
            for k, v in pa.items():
                if isinstance(v, (str, int, float, bool)) or v is None:
                    print(f"  {k}: {str(v)[:400]}")
                else:
                    print(f"  {k}: <{type(v).__name__} len={len(v) if hasattr(v,'__len__') else '?'}>")
        else:
            print("  ", str(pa)[:400])

chunks = data["chunks"]
print("\nchunks type:", type(chunks).__name__, "n:", len(chunks))
clist = list(chunks.values()) if isinstance(chunks, dict) else chunks
mine = [c for c in clist if "img" in str(c.get("source") or c.get("filename") or "")]
print("chunks for scanned pdf:", len(mine))
for i, c in enumerate(mine):
    t = c.get("text") or c.get("content") or ""
    print(f"\n--- chunk {i} page={c.get('page')} page_end={c.get('page_end')} len={len(t)} ---")
    print(t[:2000])
