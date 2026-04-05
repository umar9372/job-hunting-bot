import sys
import urllib.parse

def get_linkedin_targets(company_name):
    """
    Get direct LinkedIn search links for HR and Developers for a company.
    No Google search involved. Uses direct LinkedIn search queries.
    """
    encoded_name = urllib.parse.quote(company_name)
    
    # Direct People search for HR/Recruiters at the company
    hr_search = f"https://www.linkedin.com/search/results/people/?keywords={encoded_name}%20HR%20Recruiter"
    
    # Direct People search for Software Engineers/Developers at the company
    dev_search = f"https://www.linkedin.com/search/results/people/?keywords={encoded_name}%20Software%20Engineer%20Developer"
    
    # Direct Company Page search (if needed)
    company_page = f"https://www.linkedin.com/search/results/companies/?keywords={encoded_name}"
    
    return {
        "HR/Recruiters": hr_search,
        "Developers/Engineers": dev_search,
        "Company Profile": company_page
    }

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python hr_finder.py \"Company Name\"")
    else:
        company = sys.argv[1]
        results = get_linkedin_targets(company)
        print(f"\n🚀 Direct LinkedIn Search Links for: {company}")
        print("-" * 50)
        for role, link in results.items():
            print(f"{role:25}: {link}")
        print("-" * 50)
        print("\n💡 Tip: Open these links directly in your browser to find key decision makers.")
