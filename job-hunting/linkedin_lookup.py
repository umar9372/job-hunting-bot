import urllib.parse

def get_linkedin_hr_link(company_name):
    """
    Generate a direct LinkedIn search URL for HR/Recruiters at a specific company.
    Enforces 'People' category and uses keywords for company-specific personnel.
    """
    keywords = f"{company_name} HR Recruiter"
    encoded_keywords = urllib.parse.quote(keywords)
    return f"https://www.linkedin.com/search/results/people/?keywords={encoded_keywords}"

def get_linkedin_dev_link(company_name):
    """
    Generate a direct LinkedIn search URL for Developers at a specific company.
    """
    keywords = f"{company_name} Software Engineer Developer"
    encoded_keywords = urllib.parse.quote(keywords)
    return f"https://www.linkedin.com/search/results/people/?keywords={encoded_keywords}"

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        company = " ".join(sys.argv[1:])
        print(f"\nDirect LinkedIn Search Links for: {company}")
        print("-" * 40)
        print(f"HR/Recruiters: {get_linkedin_hr_link(company)}")
        print(f"Developers: {get_linkedin_dev_link(company)}")
        print("-" * 40)
    else:
        print("Usage: python linkedin_lookup.py [Company Name]")
