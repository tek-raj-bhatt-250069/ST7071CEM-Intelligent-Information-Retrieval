import React, { useState, useEffect } from 'react';
import { Search, BookOpen, Users, Calendar, Loader2, AlertCircle, ExternalLink, GraduationCap } from 'lucide-react';
import softwaricaLogo from './assets/images/softwarica-logo-blue.svg';

const API_URL = 'http://localhost:8000';

const App = () => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [stats, setStats] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [totalResults, setTotalResults] = useState(0);
  const [searchPerformed, setSearchPerformed] = useState(false);
  const [hasSearched, setHasSearched] = useState(false);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await fetch(`${API_URL}/stats`);
      const data = await response.json();
      setStats(data);
    } catch (err) {
      console.error('Failed to fetch stats:', err);
    }
  };

  const highlightSearchTerms = (text, searchQuery) => {
    if (!searchQuery || !text) return text;
    
    // Decode any HTML entities first
    const decodedText = text
      .replace(/&lt;/g, '<')
      .replace(/&gt;/g, '>')
      .replace(/&amp;/g, '&')
      .replace(/&quot;/g, '"');
    
    const terms = searchQuery.toLowerCase().split(' ').filter(term => term.length > 2);
    let highlightedText = decodedText;
    
    terms.forEach(term => {
      const regex = new RegExp(`\\b(${term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})\\b`, 'gi');
      highlightedText = highlightedText.replace(regex, '<mark class="bg-yellow-200 px-1 rounded">$1</mark>');
    });
    
    return highlightedText;
  };

  const searchPublications = async (searchQuery = query, page = 1) => {
    setLoading(true);
    setError(null);
    setSearchPerformed(true);
    setHasSearched(true);
    
    try {
      const endpoint = searchQuery.trim() 
        ? `${API_URL}/search?q=${encodeURIComponent(searchQuery)}&page=${page}&per_page=20`
        : `${API_URL}/publications?page=${page}&per_page=20`;
      
      const response = await fetch(endpoint);
      
      if (!response.ok) {
        throw new Error('Search failed');
      }
      
      const data = await response.json();
      
      if (searchQuery.trim()) {
        setResults(data.results);
        setTotalResults(data.total_results);
      } else {
        setResults(data.publications.map(pub => ({ publication: pub, score: 1.0 })));
        setTotalResults(data.total);
      }
      
      setCurrentPage(page);
    } catch (err) {
      setError('Failed to search publications. Please try again.');
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e) => {
    e.preventDefault();
    setCurrentPage(1);
    searchPublications(query, 1);
  };

  const handlePageChange = (newPage) => {
    searchPublications(query, newPage);
    window.scrollTo(0, 0);
  };

  const highlightQuery = (text) => {
    if (!query.trim()) return text;
    
    const terms = query.trim().split(/\s+/);
    let highlighted = text;
    
    terms.forEach(term => {
      const regex = new RegExp(`(${term})`, 'gi');
      highlighted = highlighted.replace(regex, '<mark class="bg-yellow-200 px-1 rounded">$1</mark>');
    });
    
    return <span dangerouslySetInnerHTML={{ __html: highlighted }} />;
  };

  const totalPages = Math.ceil(totalResults / 20);

  // Centered search view (initial state)
  if (!searchPerformed) {
    return (
      <div 
        className="min-h-screen"
        style={{ 
          background: 'linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)'
        }}
      >
        <div className="flex flex-col items-center justify-start min-h-screen px-4 pt-32">
          {/* Logo and Title */}
          <div className="text-center mb-12">
            <div className="flex items-center justify-center mb-4">
              <img src={softwaricaLogo} alt="Softwarica Logo" className="w-250 h-auto" />
            </div>
            <div className="flex items-center justify-center mb-2">
              {/* Softwarica Logo */}
              <div className="w-16 h-16 bg-white rounded-2xl shadow-lg flex items-center justify-center mr-4 border border-gray-100">
                <img 
                  src="/src/assets/images/softwarica-logo-blue.svg" 
                  alt="Softwarica Logo" 
                  className="w-10 h-10"
                  onError={(e) => {
                    // Fallback if logo doesn't load
                    e.target.style.display = 'none';
                    e.target.nextElementSibling.style.display = 'block';
                  }}
                />
                <GraduationCap className="w-10 h-10 hidden" style={{ color: '#0066CC' }} />
              </div>
              <div>
                <h1 
                  className="text-4xl lg:text-5xl font-bold bg-clip-text text-transparent"
                  style={{
                    background: 'linear-gradient(135deg, #0066CC 0%, #0097A9 100%)',
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent'
                  }}
                >
                  CU Publications Search Engine
                </h1>
              </div>
            </div>
            <div className="flex items-center justify-center mb-6">
              <p className="text-lg text-gray-600">School of Economics, Finance and Accounting</p>
            </div>
            
            {stats && (
              <div className="flex items-center justify-center space-x-8 text-sm text-gray-500 mb-8">
                <div className="flex items-center space-x-2">
                  <BookOpen className="h-4 w-4" style={{ color: '#0066CC' }} />
                  <span>{stats.total_publications} Publications</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Users className="h-4 w-4" style={{ color: '#0097A9' }} />
                  <span>{stats.cu_authors} CU Authors with Publications</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Users className="h-4 w-4" style={{ color: '#6B7280' }} />
                  <span>{stats.total_authors} Total Authors</span>
                </div>
              </div>
            )}
          </div>

          {/* Search Form */}
          <div className="w-full max-w-2xl">
            <div className="relative group">
              <div 
                className="absolute inset-0 rounded-2xl blur-xl group-hover:blur-lg transition-all duration-300 opacity-20"
                style={{
                  background: 'linear-gradient(135deg, #0066CC 0%, #0097A9 100%)'
                }}
              ></div>
              <div className="relative bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden">
                <div className="flex items-center">
                  <Search className="h-6 w-6 text-gray-400 ml-6" />
                  <input
                    type="text"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    onKeyPress={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault();
                        handleSearch(e);
                      }
                    }}
                    placeholder="Search publications, authors, keywords..."
                    className="flex-1 px-4 py-5 text-lg text-gray-900 placeholder-gray-400 bg-transparent border-none outline-none"
                  />
                  <button
                    onClick={handleSearch}
                    disabled={loading}
                    className="mr-2 px-8 py-3 text-white rounded-xl font-medium transition-all duration-200 transform hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none shadow-lg"
                    style={{
                      background: loading ? '#94a3b8' : 'linear-gradient(135deg, #0066CC 0%, #0097A9 100%)'
                    }}
                    onMouseEnter={(e) => {
                      if (!loading) {
                        e.target.style.background = 'linear-gradient(135deg, #4A90E2 0%, #33B5C5 100%)';
                      }
                    }}
                    onMouseLeave={(e) => {
                      if (!loading) {
                        e.target.style.background = 'linear-gradient(135deg, #0066CC 0%, #0097A9 100%)';
                      }
                    }}
                  >
                    {loading ? (
                      <Loader2 className="h-5 w-5 animate-spin" />
                    ) : (
                      'Search'
                    )}
                  </button>
                </div>
              </div>
            </div>
          </div>

          <p className="mt-8 text-gray-500 text-center max-w-md">
            Discover academic publications from our faculty and researchers
          </p>
        </div>
      </div>
    );
  }

  // Search results view
  return (
    <div 
      className="min-h-screen"
      style={{ 
        background: 'linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)'
      }}
    >
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-gray-100 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              {/* Logo */}
              <div className="w-12 h-12 bg-white rounded-xl shadow-sm flex items-center justify-center border border-gray-100">
                <img 
                  src="/src/assets/images/softwarica-logo-blue.svg" 
                  alt="Softwarica Logo" 
                  className="w-8 h-8"
                  onError={(e) => {
                    e.target.style.display = 'none';
                    e.target.nextElementSibling.style.display = 'block';
                  }}
                />
                <GraduationCap className="w-8 h-8 hidden" style={{ color: '#0066CC' }} />
              </div>
              <div>
                <h1 
                  className="text-2xl font-bold bg-clip-text text-transparent"
                  style={{
                    background: 'linear-gradient(135deg, #0066CC 0%, #0097A9 100%)',
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent'
                  }}
                >
                  CU Publications Search
                </h1>
                <p className="text-sm text-gray-600">School of Economics, Finance and Accounting</p>
              </div>
            </div>
            
            {stats && (
              <div className="hidden md:flex items-center space-x-6 text-sm text-gray-600">
                <div className="flex items-center space-x-2">
                  <BookOpen className="h-4 w-4" style={{ color: '#0066CC' }} />
                  <span>{stats.total_publications} Publications</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Users className="h-4 w-4" style={{ color: '#0097A9' }} />
                  <span>{stats.cu_authors} CU Authors with Publications</span>
                </div>
                <div className="flex items-center space-x-2">
                  <Users className="h-4 w-4" style={{ color: '#6B7280' }} />
                  <span>{stats.total_authors} Total Authors</span>
                </div>
              </div>
            )}
          </div>
        </div>
      </header>

      {/* Search Bar */}
      <div className="bg-white/50 backdrop-blur-sm border-b border-gray-100">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="relative">
            <div className="relative bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden hover:shadow-md transition-shadow">
              <div className="flex items-center">
                <Search className="h-5 w-5 text-gray-400 ml-4" />
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      handleSearch(e);
                    }
                  }}
                  placeholder="Search publications, authors, keywords..."
                  className="flex-1 px-4 py-3 text-gray-900 placeholder-gray-400 bg-transparent border-none outline-none"
                />
                <button
                  onClick={handleSearch}
                  disabled={loading}
                  className="mr-2 px-6 py-2 text-white rounded-lg font-medium transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed shadow-sm"
                  style={{
                    background: loading ? '#94a3b8' : 'linear-gradient(135deg, #0066CC 0%, #0097A9 100%)'
                  }}
                  onMouseEnter={(e) => {
                    if (!loading) {
                      e.target.style.background = 'linear-gradient(135deg, #4A90E2 0%, #33B5C5 100%)';
                    }
                  }}
                  onMouseLeave={(e) => {
                    if (!loading) {
                      e.target.style.background = 'linear-gradient(135deg, #0066CC 0%, #0097A9 100%)';
                    }
                  }}
                >
                  {loading ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    'Search'
                  )}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Results Section */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-xl flex items-center space-x-2">
            <AlertCircle className="h-5 w-5 text-red-500 flex-shrink-0" />
            <p className="text-red-700">{error}</p>
          </div>
        )}

        {!loading && (
          <>
            {/* Results Header */}
            <div className="mb-8 flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-lg">
                  {query.trim() 
                    ? `Found ${totalResults} results for "${query}"`
                    : `Showing ${totalResults} publications`}
                </p>
                {totalResults > 0 && (
                  <p className="text-gray-400 text-sm mt-1">
                    Page {currentPage} of {totalPages}
                  </p>
                )}
              </div>
              
              {totalPages > 1 && (
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => handlePageChange(currentPage - 1)}
                    disabled={currentPage === 1}
                    className="px-4 py-2 text-sm bg-white border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    Previous
                  </button>
                  <button
                    onClick={() => handlePageChange(currentPage + 1)}
                    disabled={currentPage === totalPages}
                    className="px-4 py-2 text-sm bg-white border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    Next
                  </button>
                </div>
              )}
            </div>

            {/* Results List */}
            {results.length > 0 ? (
              <div className="space-y-6">
                {results.map((result, index) => {
                  const pub = result.publication || result;
                  const score = result.score || 1.0;
                  
                  return (
                    <div
                      key={pub.id || index}
                      className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 transition-all duration-200"
                      onMouseEnter={(e) => {
                        e.target.style.borderColor = '#0066CC';
                      }}
                      onMouseLeave={(e) => {
                        e.target.style.borderColor = '#e5e7eb';
                      }}
                    >
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <h3 className="text-xl font-semibold text-gray-900 mb-3 leading-relaxed">
                            <a
                              href={pub.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="transition-colors flex items-start group"
                              style={{ color: '#1f2937' }}
                              onMouseEnter={(e) => {
                                e.target.style.color = '#0066CC';
                              }}
                              onMouseLeave={(e) => {
                                e.target.style.color = '#1f2937';
                              }}
                            >
                              <span 
                                className="flex-1"
                                dangerouslySetInnerHTML={{
                                  __html: highlightSearchTerms(result.publication.title, query)
                                }}
                              />
                              <ExternalLink 
                                className="ml-3 h-4 w-4 text-gray-400 group-hover:text-blue-500 flex-shrink-0 mt-1"
                                style={{
                                  transition: 'color 0.2s ease'
                                }}
                              />
                            </a>
                          </h3>
                          
                          <div className="flex flex-wrap items-center gap-4 text-sm text-gray-600 mb-4">
                            {pub.year && (
                              <div className="flex items-center space-x-2 bg-gray-50 px-3 py-1 rounded-full">
                                <Calendar className="h-4 w-4 text-gray-400" />
                                <span>{pub.year}</span>
                              </div>
                            )}
                            {pub.publication_type && (
                              <span 
                                className="px-3 py-1 text-white rounded-full text-xs font-medium"
                                style={{
                                  background: 'linear-gradient(135deg, #0066CC 0%, #0097A9 100%)'
                                }}
                              >
                                {pub.publication_type}
                              </span>
                            )}
                            {query.trim() && score < 1 && (
                              <span 
                                className="px-3 py-1 text-white rounded-full text-xs font-medium"
                                style={{
                                  background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)'
                                }}
                              >
                                {Math.round(score * 100)}% match
                              </span>
                            )}
                          </div>
                          
                          <div className="text-gray-700">
                            <span className="font-medium text-gray-800">Authors: </span>
                            {pub.authors?.map((author, idx) => (
                              <span key={idx}>
                                {idx > 0 && ', '}
                                <a
                                  href={author.profile_url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  className="transition-colors"
                                  style={{ color: '#0066CC' }}
                                  onMouseEnter={(e) => {
                                    e.target.style.color = '#4A90E2';
                                    e.target.style.textDecoration = 'underline';
                                  }}
                                  onMouseLeave={(e) => {
                                    e.target.style.color = '#0066CC';
                                    e.target.style.textDecoration = 'none';
                                  }}
                                >
                                  {highlightQuery(author.name)}
                                </a>
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="text-center py-16">
                <div 
                  className="w-16 h-16 rounded-2xl flex items-center justify-center mx-auto mb-4"
                  style={{
                    background: 'linear-gradient(135deg, #4A90E2 0%, #33B5C5 100%)'
                  }}
                >
                  <BookOpen className="h-8 w-8 text-white" />
                </div>
                <h3 className="text-lg font-medium text-gray-900 mb-2">No publications found</h3>
                <p className="text-gray-500 max-w-md mx-auto">
                  Try adjusting your search terms or browse all publications
                </p>
              </div>
            )}

            {/* Enhanced Pagination */}
            {totalPages > 1 && results.length > 0 && (
              <div className="mt-12 flex justify-center">
                <div className="flex items-center space-x-2 bg-white rounded-2xl shadow-sm border border-gray-200 p-2">
                  <button
                    onClick={() => handlePageChange(currentPage - 1)}
                    disabled={currentPage === 1}
                    className="px-4 py-2 rounded-xl hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    Previous
                  </button>
                  
                  {[...Array(Math.min(5, totalPages))].map((_, i) => {
                    let pageNum;
                    if (totalPages <= 5) {
                      pageNum = i + 1;
                    } else if (currentPage <= 3) {
                      pageNum = i + 1;
                    } else if (currentPage >= totalPages - 2) {
                      pageNum = totalPages - 4 + i;
                    } else {
                      pageNum = currentPage - 2 + i;
                    }
                    
                    return (
                      <button
                        key={pageNum}
                        onClick={() => handlePageChange(pageNum)}
                        className={`px-4 py-2 rounded-xl transition-all ${
                          currentPage === pageNum
                            ? 'text-white shadow-md'
                            : 'hover:bg-gray-50 text-gray-700'
                        }`}
                        style={currentPage === pageNum ? {
                          background: 'linear-gradient(135deg, #0066CC 0%, #0097A9 100%)'
                        } : {}}
                      >
                        {pageNum}
                      </button>
                    );
                  })}
                  
                  <button
                    onClick={() => handlePageChange(currentPage + 1)}
                    disabled={currentPage === totalPages}
                    className="px-4 py-2 rounded-xl hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    Next
                  </button>
                </div>
              </div>
            )}
          </>
        )}

        {loading && (
          <div className="flex items-center justify-center py-16">
            <div className="text-center">
              <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" style={{ color: '#0066CC' }} />
              <p className="text-gray-600">Searching publications...</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default App;