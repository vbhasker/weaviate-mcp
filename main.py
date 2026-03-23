"""
Unified entry point for weaviate-mcp.

Usage:
    uv run python main.py mcp   # Start MCP stdio server (used by agent frameworks)
    uv run python main.py api   # Start FastAPI HTTP server on :8001 (document upload/management)
"""
import sys
import dotenv

dotenv.load_dotenv()


def run_mcp():
    from weaviate_mcp.schema import ensure_all_schemas
    from mcp.server.fastmcp import FastMCP
    from weaviate_mcp.tools.search import search
    from weaviate_mcp.tools.list_docs import list_documents
    from weaviate_mcp.tools.stats import get_stats

    ensure_all_schemas()
    mcp = FastMCP("weaviate-mcp")
    mcp.tool()(search)
    mcp.tool()(list_documents)
    mcp.tool()(get_stats)
    mcp.run(transport="stdio")


def run_api():
    from weaviate_mcp.schema import ensure_all_schemas
    ensure_all_schemas()

    import uvicorn
    from fastapi import FastAPI, UploadFile, Form, HTTPException, Query
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi.responses import JSONResponse

    from weaviate_mcp.schema import COLLECTIONS
    from weaviate_mcp.client import get_client
    from weaviate_mcp.parsers import parse
    from weaviate_mcp.chunker import chunk
    from weaviate_mcp.tools.list_docs import list_documents
    from weaviate_mcp.tools.stats import get_stats

    app = FastAPI(title="Weaviate Upload API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:3000"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.post("/upload")
    async def upload(
        file: UploadFile,
        collection: str = Form(...),
        account_id: str | None = Form(default=None),
        salesforce_account_id: str | None = Form(default=None),
    ) -> JSONResponse:
        if collection not in COLLECTIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid collection '{collection}'. Choose from {COLLECTIONS}",
            )

        content = await file.read()
        filename = file.filename or "unknown"

        text = parse(content, filename)
        if not text.strip():
            raise HTTPException(status_code=422, detail="Could not extract text from file.")

        chunks = chunk(text)
        total = len(chunks)

        client = get_client()
        col = client.collections.get(collection)

        objects = [
            {
                "title": filename,
                "content": chunk_text,
                "source": filename,
                "chunk_index": i,
                "total_chunks": total,
                "account_id": account_id or "",
                "salesforce_account_id": salesforce_account_id or "",
            }
            for i, chunk_text in enumerate(chunks)
        ]

        result = col.data.insert_many(objects)
        failed = len(result.errors) if result.errors else 0

        return JSONResponse({
            "filename": filename,
            "collection": collection,
            "chunks": total,
            "inserted": total - failed,
            "failed": failed,
            "account_id": account_id,
            "salesforce_account_id": salesforce_account_id,
        })

    @app.get("/documents")
    async def documents(
        collection: str = Query(...),
        limit: int = Query(50, ge=1, le=100),
        offset: int = Query(0, ge=0),
        account_id: str | None = Query(default=None),
        salesforce_account_id: str | None = Query(default=None),
    ) -> JSONResponse:
        result = list_documents(
            collection=collection,
            limit=limit,
            offset=offset,
            account_id=account_id,
            salesforce_account_id=salesforce_account_id,
        )
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return JSONResponse(result)

    @app.delete("/documents/{doc_id}")
    async def delete_document(
        doc_id: str,
        collection: str = Query(...),
    ) -> JSONResponse:
        if collection not in COLLECTIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid collection '{collection}'. Choose from {COLLECTIONS}",
            )

        import uuid as uuid_lib
        try:
            uid = uuid_lib.UUID(doc_id)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid UUID: '{doc_id}'")

        client = get_client()
        col = client.collections.get(collection)
        col.data.delete_by_id(uid)
        return JSONResponse({"deleted": doc_id, "collection": collection})

    @app.get("/stats")
    async def stats() -> JSONResponse:
        return JSONResponse(get_stats("all"))

    uvicorn.run(app, host="0.0.0.0", port=8001, reload=False)


if __name__ == "__main__":
    commands = {"mcp": run_mcp, "api": run_api}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        print(f"Usage: python main.py [{' | '.join(commands)}]", file=sys.stderr)
        sys.exit(1)
    commands[sys.argv[1]]()
