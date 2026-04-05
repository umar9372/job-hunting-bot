import asyncio
import json
import os
import time
from playwright.async_api import async_playwright
from jobspy import scrape_jobs
import pandas as pd

# Sites to search using Playwright (Custom Selectors)
PLAYWRIGHT_SITES = [
    {
        "site": "Y-Combinator (Startups)",
        "url": "https://www.workatastartup.com/jobs",
        "selector": "div.flex.w-full.flex-col.rounded-lg.border.border-gray-200.bg-white",
        "title_selector": "a[href^='/jobs/'].font-bold",
        "company_selector": "a[href^='/companies/']"
    }
]

async def scrape_yc_jobs():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent="Mozilla/5.0...")
        page = await context.new_page()
        yc_jobs = []

        for target in PLAYWRIGHT_SITES:
            try:
                print(f"Scraping {target['site']}...")
                await page.goto(target['url'], wait_until="networkidle", timeout=30000)
                await asyncio.sleep(5) 
                
                elements = await page.query_selector_all(target['selector'])
                for el in elements[:10]:
                    try:
                        title_el = await el.query_selector(target['title_selector'])
                        company_el = await el.query_selector(target['company_selector'])
                        
                        if title_el:
                            title = (await title_el.inner_text()).strip()
                            company = (await company_el.inner_text()).strip() if company_el else target['site']
                            href = await title_el.get_attribute("href")
                            job_url = "https://www.workatastartup.com" + href if href.startswith("/") else href

                            if any(kw in title.lower() for kw in ["java", "react", "developer", "software", "fresher", "junior", "intern"]):
                                yc_jobs.append({
                                    "title": title,
                                    "company": company,
                                    "site": target['site'],
                                    "url": job_url
                                })
                    except: pass
            except Exception as e:
                print(f"Error scraping {target['site']}: {e}")
        await browser.close()
        return yc_jobs

# Key Locations for the Search
GULF_LOCATIONS = ["Dubai", "Saudi Arabia", "Qatar", "Kuwait", "Oman", "India"]

async def scrape_jobspy_jobs(search_term="Full Stack Developer"):
    all_spy_jobs = []
    
    for location in GULF_LOCATIONS:
        print(f"Scraping JobSpy for '{search_term}' in {location}...")
        
        # Run synchronous JobSpy in a thread for this specific location
        def sync_scrape_loc(loc):
            try:
                # JobSpy search for the specific location
                jobs = scrape_jobs(
                    site_name=["linkedin", "indeed", "glassdoor","naukri"],
                    search_term=search_term,
                    location=loc,
                    results_wanted=10,
                    hours_old=72, # Last 3 days
                )
                return jobs
            except Exception as e:
                print(f"JobSpy Error in {loc}: {e}")
                return pd.DataFrame()

        df = await asyncio.to_thread(sync_scrape_loc, location)
        
        if df is not None and not df.empty:
            print(f"Found {len(df)} results in {location}.")
            for _, row in df.iterrows():
                all_spy_jobs.append({
                    "title": str(row.get('title', 'N/A')),
                    "company": str(row.get('company', 'N/A')),
                    "site": f"{row.get('site', 'Job Board')} ({location})",
                    "url": str(row.get('job_url', '#'))
                })
        else:
            print(f"No results found for {location}.")
        
        # Tiny sleep between locations to avoid rate limiting
        await asyncio.sleep(2)
        
    return all_spy_jobs

def generate_linkedin_links(company_name):
    import urllib.parse
    # Clean up company names that JobSpy sometimes returns with extra info
    clean_name = company_name.split(" (Dubai)")[0].split(" (Saudi Arabia)")[0].strip()
    keywords_hr = urllib.parse.quote(f"{clean_name} HR Recruiter")
    keywords_dev = urllib.parse.quote(f"{clean_name} Software Engineer Developer")
    return {
        "hr_linkedin": f"https://www.linkedin.com/search/results/people/?keywords={keywords_hr}",
        "dev_linkedin": f"https://www.linkedin.com/search/results/people/?keywords={keywords_dev}"
    }

def save_jobs(jobs):
    os.makedirs('job_results', exist_ok=True)
    with open('job_results/latest_jobs.json', 'w', encoding='utf-8') as f:
        json.dump(jobs, f, indent=4)
    print(f"Saved {len(jobs)} jobs to job_results/latest_jobs.json")

# Key Search Terms (Entry Level Focus)
SEARCH_TERMS = [
    "Java Developer", "React Developer", 
    "Java Associate", "React Associate",
    "Java Fresher", "React Fresher",
    "Junior Java", "Junior React"
]

# High Priority Sites to Sort to Top
PRIORITY_SITES = ["Indeed", "Naukri"]

async def scrape_naukri_jobs(search_term="Java React"):
    """Custom Playwright scraper for Naukri Gulf with HTTP2 Fix"""
    async with async_playwright() as p:
        # Disable HTTP2 to avoid the PROTOCOL_ERROR detected in logs
        browser = await p.chromium.launch(headless=True, args=["--disable-http2"])
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        naukri_jobs = []
        
        # ?freshness=7 limits results to the last week
        url = f"https://www.naukrigulf.com/{search_term.replace(' ', '-')}-jobs-in-dubai-uae?freshness=7"
        try:
            print(f"Scraping Naukri Gulf (7d) for '{search_term}'...")
            # Use 'domcontentloaded' instead of 'networkidle' to avoid tracker blocks
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(5)
            
            cards = await page.query_selector_all(".ng-job-card")
            for card in cards[:10]:
                try:
                    title_el = await card.query_selector(".info-position")
                    company_el = await card.query_selector(".info-org")
                    
                    if title_el:
                        title = (await title_el.inner_text()).strip()
                        company = (await company_el.inner_text()).strip() if company_el else "Naukri Employer"
                        url_attr = await title_el.get_attribute("href")
                        
                        naukri_jobs.append({
                            "title": title,
                            "company": company,
                            "site": "Naukri Gulf",
                            "url": url_attr if url_attr.startswith("http") else f"https://www.naukrigulf.com{url_attr}"
                        })
                except: pass
        except Exception as e:
            print(f"Naukri Error: {e}")
            
        await browser.close()
        return naukri_jobs

async def scrape_indeed_jobs(search_term="Java React"):
    """Dedicated Playwright scraper for Indeed UAE to bypass JobSpy blocks"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            viewport={'width': 1920, 'height': 1080}
        )
        page = await context.new_page()
        indeed_jobs = []
        
        # &fromage=7 limits results to the last week
        url = f"https://ae.indeed.com/jobs?q={search_term.replace(' ', '+')}&l=Dubai&fromage=7"
        try:
            print(f"Scraping Indeed UAE (7d) for '{search_term}'...")
            await page.goto(url, wait_until="domcontentloaded", timeout=40000)
            await asyncio.sleep(7) # Extended wait for dynamic content
            
            # Check for Cloudflare/Just a moment block
            if "Just a moment" in await page.title():
                print("Indeed blocked with 'Just a moment' screen.")
                return []

            cards = await page.query_selector_all(".job_seen_beacon")
            print(f"Indeed found {len(cards)} card elements.")
            
            for card in cards[:10]:
                try:
                    title_el = await card.query_selector("a.jcs-JobTitle")
                    company_el = await card.query_selector("span[data-testid='company-name']")
                    
                    if title_el:
                        title = (await title_el.inner_text()).strip()
                        company = (await company_el.inner_text()).strip() if company_el else "Indeed Employer"
                        href = await title_el.get_attribute("href")
                        
                        indeed_jobs.append({
                            "title": title,
                            "company": company,
                            "site": "Indeed UAE",
                            "url": f"https://ae.indeed.com{href}" if href.startswith("/") else href
                        })
                except: pass
        except Exception as e:
            print(f"Indeed Error: {e}")
            
        await browser.close()
        return indeed_jobs

async def scrape_live_jobs():
    """Wrapper function for multiple entry-level searches (Indeed + Naukri + YC)"""
    print(f"🚀 Starting High-Priority Multi-Term Search (Fresher, Associate, Junior)...")
    
    unique_jobs = {} 
    
    # 1. Y-Combinator (Startups) - Usually broad enough
    yc_results = await scrape_yc_jobs()
    for job in yc_results:
        unique_jobs[job['url']] = job
    
    # 2. Sequential Deep Pass through SEARCH_TERMS for Indeed and Naukri
    for term in SEARCH_TERMS:
        print(f"🔍 Pass: '{term}'...")
        # Concurrent Naukri and Indeed for the SAME term is fine
        tasks = [
            scrape_naukri_jobs(term),
            scrape_indeed_jobs(term)
        ]
        results = await asyncio.gather(*tasks)
        
        for sublist in results:
            for job in sublist:
                if job['url'] not in unique_jobs:
                    unique_jobs[job['url']] = job
        
        # Short sleep between term passes to avoid detection
        await asyncio.sleep(3)
                
    # Prioritize Indeed and Naukri in the final list
    all_jobs = list(unique_jobs.values())
    
    def priority_sort(job):
        site = job['site'].lower()
        if any(p.lower() in site for p in PRIORITY_SITES):
            return 0 
        return 1 

    sorted_jobs = sorted(all_jobs, key=priority_sort)
    print(f"Total Unique High-Priority Jobs Found: {len(sorted_jobs)}")
    return sorted_jobs

async def main():
    print("🚀 Starting Unified Job Search (JobSpy + Playwright)...")
    
    all_jobs = await scrape_live_jobs()
    
    # Enrich with LinkedIn search links
    for job in all_jobs:
        links = generate_linkedin_links(job['company'])
        job.update(links)
        
    save_jobs(all_jobs)

if __name__ == "__main__":
    asyncio.run(main())
