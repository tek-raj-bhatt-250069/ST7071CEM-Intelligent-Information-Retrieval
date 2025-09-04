from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Author(BaseModel):
    name: str
    profile_url: str
    department: str = "School of Economics, Finance and Accounting"

class Publication(BaseModel):
    id: str
    title: str
    authors: List[Author]
    year: Optional[int]
    url: str
    abstract: Optional[str] = None
    publication_type: Optional[str] = None
    keywords: List[str] = []  # New field for concept tags
    crawled_at: datetime
    
class SearchQuery(BaseModel):
    query: str
    page: int = 1
    per_page: int = 20
    
class SearchResult(BaseModel):
    publication: Publication
    score: float
    
class SearchResponse(BaseModel):
    query: str
    total_results: int
    page: int
    per_page: int
    results: List[SearchResult]