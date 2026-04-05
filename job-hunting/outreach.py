def generate_cold_message(job_title, company_name):
    return (
        f"Subject: Application for {job_title}\n\n"
        f"Hi [HR Name],\n\n"
        f"I'm Shaikh Umar, a Full Stack Developer with 1 year of experience specializing in Java (Spring Boot) and React. "
        f"I've been following {company_name}'s work and I'm particularly impressed by your focus on [Specific Tech/Product].\n\n"
        f"I've built several full-stack platforms including a Server-Driven UI system and a comprehensive School Management System. "
        f"I'm confident my skills in RESTful APIs and modern frontend state management would bring value to your engineering team.\n\n"
        f"I've attached my tailored CV below. Would love to discuss how I can contribute to {company_name}.\n\n"
        f"Best regards,\nShaikh Umar\n+91 9372796050"
    )

def generate_referral_request(job_title, company_name):
    return (
        f"Hi [Senior Name],\n\n"
        f"I'm a Full Stack Dev currently at Cloudsmaya Service. I saw your role as a Senior Engineer at {company_name} and wanted to reach out. "
        f"I'm applying for the {job_title} position and I'm a huge fan of the tech {company_name} is building.\n\n"
        f"Would you be open to a quick 2-minute chat or providing a referral if you think my profile fits? "
        f"I've built high-performance backends in Spring Boot and fluid UIs in React, similar to your stack.\n\n"
        f"Much appreciated!\nShaikh Umar"
    )

# Direct LinkedIn search for HR/Recruiters - No Google Search!
def get_hr_search_link(company_name):
    # Using quotes for company name helps LinkedIn find the exact firm
    return f'https://www.linkedin.com/search/results/people/?keywords=%22{company_name.replace(" ", "%20")}%22%20HR%20Recruiter&origin=GLOBAL_SEARCH_CARD'

# Direct LinkedIn search for Senior Developers - No Google Search!
def get_senior_search_link(company_name):
    return f'https://www.linkedin.com/search/results/people/?keywords=%22{company_name.replace(" ", "%20")}%22%20Senior%20Software%20Engineer&origin=GLOBAL_SEARCH_CARD'
