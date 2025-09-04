import schedule
import time
import threading
from datetime import datetime
from crawler import CoventryCrawler
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CrawlerScheduler:
    def __init__(self):
        self.is_running = False
        self.thread = None
        
    def crawl_job(self):
        """Job to run the crawler"""
        try:
            logger.info(f"Starting scheduled crawl at {datetime.now()}")
            
            # Backup existing data
            if os.path.exists('data/publications.json'):
                backup_name = f"data/publications_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                os.rename('data/publications.json', backup_name)
                logger.info(f"Backed up existing data to {backup_name}")
            
            # Run crawler
            crawler = CoventryCrawler(headless=True)
            crawler.crawl()  # No limit for production
            
            logger.info(f"Crawl completed at {datetime.now()}")
            
        except Exception as e:
            logger.error(f"Error during scheduled crawl: {e}")
    
    def run_scheduler(self):
        """Run the scheduler in a loop"""
        while self.is_running:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def start(self, crawl_on_start: bool = False):
        """Start the scheduler"""
        if self.is_running:
            logger.warning("Scheduler is already running")
            return
        
        # Schedule weekly crawl - every Monday at 2 AM
        schedule.every().monday.at("02:00").do(self.crawl_job)
        
        logger.info("Scheduler configured for weekly crawls (Monday 2 AM)")
        
        # Run initial crawl if requested
        if crawl_on_start:
            logger.info("Running initial crawl...")
            self.crawl_job()
        
        # Start scheduler thread
        self.is_running = True
        self.thread = threading.Thread(target=self.run_scheduler, daemon=True)
        self.thread.start()
        logger.info("Scheduler started")
    
    def stop(self):
        """Stop the scheduler"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Scheduler stopped")
    
    def trigger_crawl(self):
        """Manually trigger a crawl"""
        logger.info("Manual crawl triggered")
        threading.Thread(target=self.crawl_job, daemon=True).start()

# For standalone testing
if __name__ == "__main__":
    scheduler = CrawlerScheduler()
    
    # For testing, schedule every minute
    schedule.every(1).minutes.do(scheduler.crawl_job)
    
    try:
        scheduler.start(crawl_on_start=True)
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        scheduler.stop()
        logger.info("Scheduler stopped by user")