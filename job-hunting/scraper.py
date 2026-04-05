import requests
from bs4 import BeautifulSoup
import json
import os
import time

# List of URLs to scrape for Java/React Fresher roles in the Gulf
SEARCH_URLS = [
    "https://www.gulftalent.com/jobs/search?pos_ref=java+react&job_type=fresher&country=United+Arab+Emirates",
    "https://www.gulftalent.com/jobs/search?pos_ref=software+developer&job_type=fresher&country=Saudi+Arabia",
    "https://ae.indeed.com/jobs?q=junior+java+react&l=Dubai&from=searchOnHP",
    "https://www.bayt.com/en/uae/jobs/java-react-jobs/?filters%5Bjb_fresher_jobs%5D%5B%5D=1"
]

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def extract_jd(url):
    print(f"Extracting JD from: {url}")
    try:
        response = requests.get(url, headers=HEADERS)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for description sections (may vary, but searching for common ones)
        # GulfTalent specific description container
        # description_div = soup.select_one('.job-description, .description-block, #jobDescriptionText')
        description_div = soup.find('div', class_='description') or soup.find('div', id='job-description')
        
        if description_div:
            return description_div.get_text(separator='\n', strip=True)
        else:
            return soup.get_text(separator='\n', strip=True)[:2000] # Fallback to first 2000 chars of page
    except Exception as e:
        print(f"Error extracting JD: {e}")
        return ""

def scrape_jobs():
    jobs = []
    
    for url in SEARCH_URLS:
        print(f"Scraping results from: {url}")
        try:
            response = requests.get(url, headers=HEADERS)
            if response.status_code != 200: continue
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Refined GulfTalent job result extraction
            # Job results on GulfTalent are usually structured as list items with specific classes
            # Examples: class="job-result-link", data-job-id tags
            for link in soup.find_all('a', href=True):
                href = link['href']
                if '/jobs/' in href and not href.endswith('/jobs'):
                    job_title = link.get_text(strip=True)
                    if any(kw in job_title.lower() for kw in ['java', 'react', 'full stack', 'developer']):
                        full_url = f"https://www.gulftalent.com{href}" if href.startswith('/') else href
                        jobs.append({
                            'title': job_title,
                            'url': full_url,
                            'site': 'GulfTalent'
                        })
            
        except Exception as e: print(f"Error: {e}")
        time.sleep(1)

    # deduplicate
    unique_jobs = {job['url']: job for job in jobs}.values()
    
    # Actually fetch JDs for top 5 jobs for demo
    final_jobs = []
    for job in list(unique_jobs)[:5]: # Limit to 5 for now to avoid overloading
        job['description'] = extract_jd(job['url'])
        final_jobs.append(job)
        time.sleep(2)
        
    return final_jobs

def save_jobs(jobs):
    os.makedirs('job_results', exist_ok=True)
    with open('job_results/latest_jobs.json', 'w') as f:
        json.dump(jobs, f, indent=4)
    print(f"Saved {len(jobs)} jobs to job_results/latest_jobs.json")

if __name__ == "__main__":
    found_jobs = scrape_jobs()
    save_jobs(found_jobs)
