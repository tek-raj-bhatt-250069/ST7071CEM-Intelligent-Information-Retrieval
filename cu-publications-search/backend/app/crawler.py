from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import json
import hashlib
from datetime import datetime
from typing import List, Dict
from urllib.parse import urljoin
import logging
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CoventryCrawler:
    def __init__(self, headless=True):
        self.base_url = "https://pureportal.coventry.ac.uk"
        self.dept_url = "/en/organisations/fbl-school-of-economics-finance-and-accounting"
        self.driver = self._setup_driver(headless)
        self.publications = []
        
    def _setup_driver(self, headless):
        """Setup Chrome driver with anti-bot detection settings"""
        chrome_options = Options()
        
        if headless:
            chrome_options.add_argument("--headless")
        
        # Anti-bot detection settings
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        
        return webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )
    
    def _handle_cookie_consent(self):
        """Accept cookie consent if present"""
        try:
            cookie_button = WebDriverWait(self.driver, 3).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Accept')]"))
            )
            cookie_button.click()
            time.sleep(1)
        except:
            pass
    
    def _get_all_person_urls(self) -> List[Dict]:
        """Get all person profile URLs by navigating through the Profiles tab"""
        logger.info("Fetching all person URLs...")
        person_urls = []
        
        # Navigate to the main department page first
        self.driver.get(self.base_url + self.dept_url)
        time.sleep(3)
        self._handle_cookie_consent()
        
        # Click on the Profiles tab
        try:
            profiles_tab = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//a[@href='/en/organisations/fbl-school-of-economics-finance-and-accounting/persons/']"))
            )
            profiles_tab.click()
            time.sleep(3)
            logger.info("✓ Navigated to Profiles page")
        except Exception as e:
            logger.warning(f"Could not click Profiles tab, navigating directly: {e}")
            self.driver.get(self.base_url + self.dept_url + "/persons/")
            time.sleep(3)
        
        # Scrape all person URLs from the profiles page
        page_num = 1
        while True:
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Find all person links
            person_containers = soup.select('li.grid-result-item')
            for container in person_containers:
                title_elem = container.select_one('h3.title a.link.person')
                if title_elem:
                    person_urls.append({
                        'name': title_elem.text.strip(),
                        'url': urljoin(self.base_url, title_elem.get('href', ''))
                    })
            
            # Check for next page
            try:
                next_button = self.driver.find_element(By.CSS_SELECTOR, 'a.nextLink')
                if 'disabled' in next_button.get_attribute('class'):
                    break
                self.driver.execute_script("arguments[0].click();", next_button)
                time.sleep(2)
                page_num += 1
            except:
                break
        
        logger.info(f"Found {len(person_urls)} people")
        return person_urls
    
    def _get_full_author_names_from_detail_page(self, pub_url: str) -> List[Dict]:
        """Extract full author names from publication detail page"""
        if not pub_url:
            return []
        
        try:
            self.driver.get(pub_url)
            time.sleep(2)
            
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            authors = []
            
            # Look for the authors section with full names
            persons_section = soup.find('p', class_='relations persons')
            if persons_section:
                # Get all text and links
                author_links = persons_section.find_all('a', class_='person')
                full_text = persons_section.get_text()
                
                # Clean up the text and split by commas
                # "Jonquil Lowe, Jason Butler, Lien Luu" -> ["Jonquil Lowe", "Jason Butler", "Lien Luu"]
                author_names = [name.strip() for name in full_text.split(',')]
                
                for author_name in author_names:
                    if author_name:
                        # Check if this author has a CU profile link
                        profile_url = ''
                        department = 'External'
                        
                        for link in author_links:
                            if author_name in link.get_text() or link.get_text() in author_name:
                                href = link.get('href', '')
                                if 'pureportal.coventry.ac.uk/en/persons/' in href:
                                    profile_url = urljoin(self.base_url, href)
                                    department = 'School of Economics, Finance and Accounting'
                                break
                        
                        authors.append({
                            'name': author_name,
                            'profile_url': profile_url,
                            'department': department
                        })
            
            return authors
            
        except Exception as e:
            logger.error(f"Error extracting authors from detail page {pub_url}: {e}")
            return []
    
    def _scrape_person_publications(self, person_url: str, person_name: str) -> List[Dict]:
        """Scrape research outputs for a specific person"""
        publications = []
        
        # Go to the person's profile page
        self.driver.get(person_url)
        time.sleep(3)
        
        # Extract person identifier for building the publications URL
        person_id = person_url.split('/')[-1]
        
        # Try to find and click "View all X research outputs" button
        view_all_clicked = False
        try:
            view_all_selectors = [
                f"//a[contains(@href, '/persons/{person_id}/publications/') and contains(text(), 'View all')]",
                f"//a[contains(@href, '/persons/{person_id}/publications/')]",
                "//a[contains(text(), 'View all') and contains(text(), 'research output')]",
                "//div[@class='view-all']//a"
            ]
            
            for selector in view_all_selectors:
                try:
                    view_all = WebDriverWait(self.driver, 3).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                    self.driver.execute_script("arguments[0].click();", view_all)
                    time.sleep(3)
                    logger.info(f"  ↳ Found publications page for {person_name}")
                    view_all_clicked = True
                    break
                except:
                    continue
                    
            if not view_all_clicked:
                # Navigate directly to publications page
                publications_url = f"{person_url}/publications/"
                self.driver.get(publications_url)
                time.sleep(3)
        except:
            # Fallback: navigate directly
            publications_url = f"{person_url}/publications/"
            self.driver.get(publications_url)
            time.sleep(3)
        
        # Extract publications with pagination
        page_num = 1
        while True:
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Look for publications in different container types
            pub_containers = []
            container_selectors = [
                'li.list-result-item',  # List view
                'div.result-container', # Grid view
                'li[class*="result"]'   # Any li with result in class
            ]
            
            for selector in container_selectors:
                containers = soup.select(selector)
                if containers:
                    pub_containers.extend(containers)
                    break
            
            if not pub_containers:
                break
            
            # Process each container
            publications_on_page = 0
            for container in pub_containers:
                try:
                    # Check if it's a research output
                    type_elem = container.find('p', class_='type')
                    if type_elem and 'Research output' in type_elem.text:
                        pub_data = self._extract_publication_data(container, person_name, person_url)
                        if pub_data:
                            publications.append(pub_data)
                            publications_on_page += 1
                except Exception as e:
                    logger.error(f"Error processing publication for {person_name}: {e}")
                    continue
            
            if publications_on_page > 0:
                logger.info(f"  ↳ Extracted {publications_on_page} publications from page {page_num}")
            
            # Check for next page
            try:
                next_button = self.driver.find_element(By.CSS_SELECTOR, 'a.nextLink:not(.disabled)')
                self.driver.execute_script("arguments[0].click();", next_button)
                time.sleep(2)
                page_num += 1
            except:
                break
        
        logger.info(f"  Total publications found for {person_name}: {len(publications)}")
        return publications
    
    def _extract_publication_data(self, container, person_name: str, person_url: str) -> Dict:
        """Extract publication data from container and get full author names from detail page"""
        try:
            pub_data = {}
            
            # Extract title and URL
            title_elem = container.find('h3', class_='title')
            if not title_elem:
                return None
                
            title_link = title_elem.find('a')
            if title_link:
                pub_data['title'] = title_link.text.strip()
                pub_data['url'] = urljoin(self.base_url, title_link.get('href', ''))
            else:
                pub_data['title'] = title_elem.text.strip()
                pub_data['url'] = ''
            
            if not pub_data['title']:
                return None
            
            # Generate unique ID
            pub_data['id'] = hashlib.md5(pub_data['title'].encode()).hexdigest()
            
            # Extract year
            date_elem = container.find('span', class_='date')
            if date_elem:
                try:
                    date_text = date_elem.text.strip()
                    year_match = re.search(r'\b(19|20)\d{2}\b', date_text)
                    pub_data['year'] = int(year_match.group()) if year_match else None
                except:
                    pub_data['year'] = None
            else:
                pub_data['year'] = None
            
            # Get full author names from the publication detail page
            authors = self._get_full_author_names_from_detail_page(pub_data['url'])
            
            # If no authors found from detail page, fallback to current person
            if not authors:
                authors = [{
                    'name': person_name,
                    'profile_url': person_url,
                    'department': 'School of Economics, Finance and Accounting'
                }]
            
            pub_data['authors'] = authors
            
            # Extract publication type
            type_elem = container.find('p', class_='type')
            if type_elem:
                classification = type_elem.find('span', class_='type_classification')
                if classification:
                    pub_data['publication_type'] = classification.text.strip()
                else:
                    # Extract last part after final ›
                    type_text = type_elem.text.strip()
                    parts = type_text.split('›')
                    pub_data['publication_type'] = parts[-1].strip() if parts else type_text
            else:
                pub_data['publication_type'] = 'Unknown'
            
            # Extract keywords/concept tags
            concept_tags = []
            concept_list = container.find('ul', class_='content-concept-list')
            if concept_list:
                concept_buttons = concept_list.find_all('button', class_='concept-badge-small')
                for button in concept_buttons:
                    concept_span = button.find('span', class_='concept')
                    if concept_span:
                        concept_tags.append(concept_span.text.strip())
            
            pub_data['keywords'] = concept_tags
            pub_data['crawled_at'] = datetime.now().isoformat()
            
            return pub_data
            
        except Exception as e:
            logger.error(f"Error extracting publication data: {e}")
            return None
    
    def crawl(self, limit=None):
        """Main crawling function"""
        try:
            persons = self._get_all_person_urls()
            
            if limit:
                persons = persons[:limit]
            
            logger.info(f"\nScraping publications for {len(persons)} people...")
            
            for i, person in enumerate(persons, 1):
                logger.info(f"[{i}/{len(persons)}] Scraping: {person['name']}")
                
                pubs = self._scrape_person_publications(person['url'], person['name'])
                
                # Deduplicate publications based on ID
                for pub in pubs:
                    if not any(p['id'] == pub['id'] for p in self.publications):
                        self.publications.append(pub)
                
                # Be polite - wait between requests (longer now due to detail page visits)
                time.sleep(3)
                
                # Save progress periodically
                if i % 3 == 0:
                    self.save_publications()
                    logger.info(f"  ✓ Progress saved: {len(self.publications)} unique publications so far")
            
            # Final save
            self.save_publications()
            logger.info(f"\n✓ Crawling complete! Found {len(self.publications)} unique publications")
            
        except Exception as e:
            logger.error(f"Crawling error: {e}")
            self.save_publications()  # Save what we have
        finally:
            self.driver.quit()
    
    def save_publications(self):
        """Save publications to JSON file"""
        with open('data/publications.json', 'w', encoding='utf-8') as f:
            json.dump(self.publications, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved {len(self.publications)} publications to data/publications.json")

if __name__ == "__main__":
    crawler = CoventryCrawler(headless=True)
    crawler.crawl()  # Run full crawl