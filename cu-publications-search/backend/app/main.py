from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional
import os
import json
from pathlib import Path

from models import SearchQuery, SearchResponse, SearchResult, Publication
from search_engine import SearchEngine
from scheduler import CrawlerScheduler
from crawler import CoventryCrawler
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create data directory if it doesn't exist
Path("data").mkdir(exist_ok=True)

# Initialize FastAPI app
app = FastAPI(
    title="Coventry University Publications Search",
    description="Search engine for academic publications from CU School of Economics, Finance and Accounting",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
search_engine = None
scheduler = CrawlerScheduler()

@app.on_event("startup")
async def startup_event():
    """Initialize search engine and scheduler on startup"""
    global search_engine
    
    # Check if publications data exists
    if not os.path.exists('data/publications.json'):
        logger.info("No publications data found. Running initial crawl...")
        # Run a limited crawl for initial setup
        crawler = CoventryCrawler(headless=True)
        crawler.crawl(limit=10)  # Crawl first 10 people for quick setup
    
    # Initialize search engine
    search_engine = SearchEngine()
    
    # Start scheduler (without initial crawl since we just checked)
    scheduler.start(crawl_on_start=False)
    logger.info("Application started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Stop scheduler on shutdown"""
    scheduler.stop()
    logger.info("Application shutdown")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Coventry University Publications Search API",
        "endpoints": {
            "/search": "Search publications",
            "/stats": "Get statistics",
            "/publications": "List all publications",
            "/crawl": "Trigger manual crawl",
            "/health": "Health check"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "search_engine": search_engine is not None,
        "scheduler_running": scheduler.is_running
    }

@app.get("/search", response_model=SearchResponse)
async def search_publications(
    q: str = Query(..., description="Search query"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Results per page")
):
    """
    Search for publications
    
    - **q**: Search query (searches in titles, authors, years)
    - **page**: Page number for pagination
    - **per_page**: Number of results per page
    """
    if not search_engine:
        raise HTTPException(status_code=503, detail="Search engine not initialized")
    
    # Perform search
    all_results = search_engine.search(q, top_k=100)
    
    # Paginate results
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    paginated_results = all_results[start_idx:end_idx]
    
    # Format results
    search_results = []
    for pub_dict, score in paginated_results:
        # Convert dict to Publication model
        pub = Publication(
            id=pub_dict['id'],
            title=pub_dict['title'],
            authors=pub_dict['authors'],
            year=pub_dict.get('year'),
            url=pub_dict['url'],
            abstract=pub_dict.get('abstract'),
            publication_type=pub_dict.get('publication_type'),
            crawled_at=pub_dict['crawled_at']
        )
        search_results.append(SearchResult(publication=pub, score=score))
    
    return SearchResponse(
        query=q,
        total_results=len(all_results),
        page=page,
        per_page=per_page,
        results=search_results
    )

@app.get("/publications")
async def get_all_publications(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    year: Optional[int] = Query(None, description="Filter by year"),
    author: Optional[str] = Query(None, description="Filter by author name")
):
    """Get all publications with optional filters"""
    if not search_engine:
        raise HTTPException(status_code=503, detail="Search engine not initialized")
    
    # Get filtered publications
    if author:
        publications = search_engine.search_by_author(author)
    elif year:
        publications = search_engine.search_by_year(year)
    else:
        publications = search_engine.publications
    
    # Sort by year (newest first)
    def safe_year(pub):
        year = pub.get('year')
        if year is None:
            return 0
        return year

    publications = sorted(publications, key=safe_year, reverse=True)
    
    # Paginate
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    paginated = publications[start_idx:end_idx]
    
    return {
        "total": len(publications),
        "page": page,
        "per_page": per_page,
        "publications": paginated
    }

@app.get("/stats")
async def get_statistics():
    """Get statistics about the publication database"""
    if not search_engine:
        raise HTTPException(status_code=503, detail="Search engine not initialized")
    
    return search_engine.get_statistics()

@app.post("/crawl")
async def trigger_crawl(limit: Optional[int] = Query(None, description="Limit number of people to crawl")):
    """
    Manually trigger a crawl
    
    - **limit**: Optional limit on number of people to crawl (for testing)
    """
    try:
        # Run crawl in background
        if limit:
            logger.info(f"Manual crawl triggered with limit={limit}")
            # For limited crawl, run directly
            crawler = CoventryCrawler(headless=True)
            crawler.crawl(limit=limit)
            
            # Rebuild search index
            global search_engine
            search_engine = SearchEngine()
            
            return {"message": f"Crawl completed for {limit} people", "status": "success"}
        else:
            # For full crawl, use scheduler
            scheduler.trigger_crawl()
            return {"message": "Full crawl started in background", "status": "running"}
            
    except Exception as e:
        logger.error(f"Crawl error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/rebuild-index")
async def rebuild_index():
    """Rebuild the search index from current data"""
    try:
        global search_engine
        search_engine = SearchEngine()
        return {"message": "Search index rebuilt successfully", "status": "success"}
    except Exception as e:
        logger.error(f"Index rebuild error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)