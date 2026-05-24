from bs4 import BeautifulSoup
import re

class VacancyParser:
    @staticmethod
    def extract_requirements(html_content):
        if not html_content:
            return []
            
        soup = BeautifulSoup(html_content, 'html.parser')
        reqs = []
        
        for ul in soup.find_all('ul'):
            for li in ul.find_all('li'):
                text = li.get_text(strip=True)
                text = re.sub(r'[•○\-]', '', text).strip()
                if len(text) > 4:
                    reqs.append(text)
                    
        return reqs

    @staticmethod
    def generalize_requirements(all_reqs, limit=15):
        unique = list(set([req.strip() for req in all_reqs if req]))
        return sorted(unique, key=len, reverse=True)[:limit]
