import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer, WordNetLemmatizer
from typing import List
import string

# Download required NLTK data
try:
    nltk.data.find('stopwords')
except LookupError:
    nltk.download('stopwords')
    
try:
    nltk.data.find('wordnet')
except LookupError:
    nltk.download('wordnet')
    
try:
    nltk.data.find('omw-1.4')
except LookupError:
    nltk.download('omw-1.4')

class TextPreprocessor:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.stemmer = PorterStemmer()
        self.lemmatizer = WordNetLemmatizer()
        
        # Add custom stop words for academic context
        custom_stops = {'paper', 'study', 'research', 'article', 'journal'}
        self.stop_words.update(custom_stops)
    
    def preprocess(self, text: str, use_stemming: bool = False) -> str:
        """
        Preprocess text for search indexing or querying
        
        Args:
            text: Input text to preprocess
            use_stemming: Use stemming instead of lemmatization
        
        Returns:
            Preprocessed text
        """
        if not text:
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www.\S+', '', text)
        
        # Remove HTML tags
        text = re.sub(r'<.*?>', '', text)
        
        # Remove special characters but keep spaces
        text = re.sub(f'[{re.escape(string.punctuation)}]', ' ', text)
        
        # Remove numbers (optional - might want to keep years)
        # text = re.sub(r'\d+', '', text)
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Tokenize
        tokens = text.split()
        
        # Remove stop words and apply stemming/lemmatization
        processed_tokens = []
        for token in tokens:
            if token not in self.stop_words and len(token) > 2:
                if use_stemming:
                    processed_tokens.append(self.stemmer.stem(token))
                else:
                    processed_tokens.append(self.lemmatizer.lemmatize(token))
        
        return ' '.join(processed_tokens)
    
    def tokenize(self, text: str) -> List[str]:
        """Simple tokenization without stop word removal"""
        text = text.lower()
        text = re.sub(f'[{re.escape(string.punctuation)}]', ' ', text)
        return text.split()
    
    def extract_keywords(self, text: str, top_n: int = 10) -> List[str]:
        """Extract top keywords from text"""
        processed = self.preprocess(text)
        tokens = processed.split()
        
        # Count word frequencies
        word_freq = {}
        for token in tokens:
            word_freq[token] = word_freq.get(token, 0) + 1
        
        # Sort by frequency and return top N
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:top_n]]