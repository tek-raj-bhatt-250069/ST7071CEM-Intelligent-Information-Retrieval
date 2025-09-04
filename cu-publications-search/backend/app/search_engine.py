import json
import math
from typing import List, Dict, Tuple
from collections import defaultdict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from preprocessor import TextPreprocessor
import logging

logger = logging.getLogger(__name__)

class SearchEngine:
    def __init__(self, publications_file: str = 'data/publications.json'):
        self.preprocessor = TextPreprocessor()
        self.publications = self._load_publications(publications_file)
        self.index = {}
        self.vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
        self.document_vectors = None
        self._build_index()
    
    def _load_publications(self, file_path: str) -> List[Dict]:
        """Load publications from JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"Publications file not found: {file_path}")
            return []
    
    def _build_index(self):
        """Build inverted index and TF-IDF vectors"""
        logger.info("Building search index...")
        
        # Create document strings for vectorization
        documents = []
        for pub in self.publications:
            # Combine title, authors, year, and keywords for indexing
            doc_text = pub.get('title', '')
            
            # Add author names
            for author in pub.get('authors', []):
                doc_text += ' ' + author.get('name', '')
            
            # Add year if available
            if pub.get('year'):
                doc_text += ' ' + str(pub['year'])
            
            # Add publication type if available
            if pub.get('publication_type'):
                doc_text += ' ' + pub['publication_type']
            
            # Add keywords/concept tags - give them extra weight by repeating
            keywords = pub.get('keywords', [])
            if keywords:
                keyword_text = ' '.join(keywords)
                doc_text += ' ' + keyword_text + ' ' + keyword_text  # Repeat for emphasis
            
            # Preprocess the document
            processed_doc = self.preprocessor.preprocess(doc_text)
            documents.append(processed_doc)
        
        # Build TF-IDF vectors
        if documents:
            self.document_vectors = self.vectorizer.fit_transform(documents)
            logger.info(f"Built index for {len(documents)} documents")
        else:
            logger.warning("No documents to index")
    
    def search(self, query: str, top_k: int = 20) -> List[Tuple[Dict, float]]:
        """
        Search for publications matching the query
        
        Args:
            query: Search query string
            top_k: Number of top results to return
        
        Returns:
            List of (publication, score) tuples
        """
        if not self.publications or self.document_vectors is None:
            return []
        
        # Preprocess query
        processed_query = self.preprocessor.preprocess(query)
        
        # Handle empty query - return recent publications
        if not processed_query:
            sorted_pubs = sorted(
                self.publications,
                key=lambda x: x.get('year', 0),
                reverse=True
            )
            return [(pub, 1.0) for pub in sorted_pubs[:top_k]]
        
        # Vectorize query
        query_vector = self.vectorizer.transform([processed_query])
        
        # Calculate cosine similarity
        similarities = cosine_similarity(query_vector, self.document_vectors).flatten()
        
        # Get top K results
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0:  # Only include results with positive similarity
                results.append((self.publications[idx], float(similarities[idx])))
        
        # Boost results based on additional factors
        results = self._boost_results(results, query)
        
        return results
    
    def _boost_results(self, results: List[Tuple[Dict, float]], query: str) -> List[Tuple[Dict, float]]:
        """Apply boosting factors to search results with keyword matching"""
        query_tokens = set(self.preprocessor.tokenize(query.lower()))
        boosted_results = []
        
        for pub, score in results:
            boost = 1.0
            
            # Boost if query terms appear in title
            title_tokens = set(self.preprocessor.tokenize(pub.get('title', '').lower()))
            title_overlap = len(query_tokens & title_tokens) / max(len(query_tokens), 1)
            boost += title_overlap * 0.5
            
            # Strong boost for keyword matches
            keywords = [kw.lower() for kw in pub.get('keywords', [])]
            keyword_matches = sum(1 for token in query_tokens if any(token in kw for kw in keywords))
            if keyword_matches > 0:
                boost += keyword_matches * 0.4
            
            # Boost recent publications slightly
            year = pub.get('year')
            if year and year >= 2020:
                boost += 0.1
            
            # Boost if exact author name match
            for author in pub.get('authors', []):
                if query.lower() in author.get('name', '').lower():
                    boost += 0.3
                    break
            
            boosted_results.append((pub, min(score * boost, 1.0)))
        
        # Re-sort by boosted scores
        boosted_results.sort(key=lambda x: x[1], reverse=True)
        
        return boosted_results
    
    def search_by_author(self, author_name: str) -> List[Dict]:
        """Search publications by author name"""
        results = []
        author_lower = author_name.lower()
        
        for pub in self.publications:
            for author in pub.get('authors', []):
                if author_lower in author.get('name', '').lower():
                    results.append(pub)
                    break
        
        return results
    
    def search_by_year(self, year: int) -> List[Dict]:
        """Search publications by year"""
        return [pub for pub in self.publications if pub.get('year') == year]
    
    def search_by_keyword(self, keyword: str) -> List[Dict]:
        """Search publications by keyword/concept tag"""
        results = []
        keyword_lower = keyword.lower()
        
        for pub in self.publications:
            keywords = pub.get('keywords', [])
            if any(keyword_lower in kw.lower() for kw in keywords):
                results.append(pub)
        
        return results
    
    def _normalize_cu_author_name(self, name: str) -> str:
        """Simple normalization for known CU faculty name variations"""
        name = name.strip()
        
        # Handle specific known variations
        if 'Graham' in name and 'Sadler' in name:
            return 'Graham Sadler'
        elif 'Uchenna' in name and 'Tony-Okeke' in name:
            return 'Uchenna Tony-Okeke'
        elif ('Yu' in name and 'Wang' in name) or ('Torri' in name and 'Wang' in name):
            return 'Yu (Torri) Wang'
        else:
            return name
    
    def get_statistics(self) -> Dict:
        """Get statistics about the indexed publications"""
        total = len(self.publications)
        
        # Year distribution
        years = {}
        for pub in self.publications:
            year = pub.get('year')
            if year:
                years[year] = years.get(year, 0) + 1
        
        # Author statistics with normalization
        all_authors = set()
        cu_authors = set()
        external_authors = set()
        
        # Known CU faculty from School of Economics, Finance and Accounting
        known_faculty = {
            'Piotr Lis', 'Lien Luu', 'Philip McCosker', 'Richard Pennington',
            'Graham Sadler', 'Uchenna Tony-Okeke', 'Yu (Torri) Wang'
        }
        
        for pub in self.publications:
            for author in pub.get('authors', []):
                author_name = author.get('name', '').strip()
                department = author.get('department', '')
                
                if author_name:
                    all_authors.add(author_name)
                    
                    if department == 'School of Economics, Finance and Accounting':
                        # Normalize the name to handle variations
                        normalized_name = self._normalize_cu_author_name(author_name)
                        
                        # Only count if they're actually from our known faculty list
                        if normalized_name in known_faculty:
                            cu_authors.add(normalized_name)
                        else:
                            # This is likely a co-author from another CU department
                            external_authors.add(author_name)
                    else:
                        external_authors.add(author_name)
        
        # Keyword statistics
        all_keywords = []
        for pub in self.publications:
            all_keywords.extend(pub.get('keywords', []))
        
        keyword_counts = {}
        for keyword in all_keywords:
            keyword_counts[keyword] = keyword_counts.get(keyword, 0) + 1
        
        # Top 10 most common keywords
        top_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            'total_publications': total,
            'total_authors': len(all_authors),
            'cu_authors': len(cu_authors),
            'external_authors': len(external_authors),
            'total_keywords': len(set(all_keywords)),
            'year_distribution': years,
            'top_keywords': dict(top_keywords),
            'latest_year': max(years.keys()) if years else None,
            'oldest_year': min(years.keys()) if years else None
        }
    
    def rebuild_index(self):
        """Rebuild the search index"""
        self._build_index()