import streamlit as st
import pandas as pd
from src.db_manager import DBManager
from src.parser import VacancyParser
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="Анализ вакансий", layout="wide")
st.title("Практическая часть: Анализ вакансий (Категория 7)")

@st.cache_resource
def init_db():
    db = DBManager()
    db.load_from_jsonl("data/hh_raw_vacancies.json")
    return db

db = init_db()

KEYWORDS = [
    'System Analyst', 'Системный аналитик', 'Project Manager', 
    'Product Manager', 'Technical Writer', 'Технический писатель', 'Аналитик'
]
raw_vacancies = db.get_vacancies_by_keywords(KEYWORDS)
df = pd.DataFrame(raw_vacancies)

if df.empty:
    st.write("В базе не найдены вакансии целевой категории. Проверьте файл данных.")
else:
    tab1, tab2, tab3, tab4 = st.tabs([
        "Общие сведения", 
        "Типовая вакансия", 
        "Обобщенные требования", 
        "Поиск по навыкам"
    ])
    
    with tab1:
        st.header("Общие сведения о выборке")
        st.write(f"Количество найденных вакансий: {len(df)}")
        st.dataframe(df[['name', 'employer', 'url']], use_container_width=True)
        
    with tab2:
        st.header("Типовая вакансия")
        professions = sorted(df['name'].unique())
        selected = st.selectbox("Выберите профессию из списка:", professions)
        sample = df[df['name'] == selected].iloc[0]
        
        st.subheader(sample['name'])
        st.write(f"Работодатель: {sample['employer']}")
        st.write(f"Ссылка: {sample['url']}")
        st.write("Требования и условия:")
        for req in VacancyParser.extract_requirements(sample['description']):
            st.write(f"- {req}")
            
    with tab3:
        st.header("Обобщенные требования")
        all_lines = []
        for desc in df['description']:
            all_lines.extend(VacancyParser.extract_requirements(desc))
            
        generalized = VacancyParser.generalize_requirements(all_lines, limit=20)
        st.table(pd.DataFrame(generalized, columns=["Требование"]))
        
    with tab4:
        st.header("Поиск вакансий по навыкам")
        user_input = st.text_input("Введите навыки (например: SQL, BPMN, UML, Jira):")
        
        if user_input:
            clean_desc = df['description'].apply(lambda x: " ".join(VacancyParser.extract_requirements(x))).tolist()
            corpus = clean_desc + [user_input]
            
            tfidf_matrix = TfidfVectorizer().fit_transform(corpus)
            scores = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1]).flatten()
            
            df['score'] = scores
            top = df.sort_values(by='score', ascending=False).head(5)
            
            st.write("Наиболее подходящие вакансии:")
            for _, row in top.iterrows():
                if row['score'] > 0:
                    st.write(f"**{row['name']}** ({row['employer']}) — Совпадение: {row['score']*100:.1f}%")
