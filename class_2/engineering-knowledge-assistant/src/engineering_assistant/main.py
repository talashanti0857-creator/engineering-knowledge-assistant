"""FastAPI application factory and Uvicorn entry point."""

from fastapi import FastAPI
from pathlib import Path
from engineering_assistant.api.routes import create_router
from engineering_assistant.repositories.documents import initialize_database, DB_PATH

def create_app(
    database_path: Path = DB_PATH, 
    documents_root: Path = Path("data/documents")
) -> FastAPI:
    # Create the tables before we start the app!
    initialize_database(database_path)
    
    app = FastAPI(title="Engineering Knowledge Assistant")
    router = create_router(database_path, documents_root)
    app.include_router(router)
    return app

app = create_app()