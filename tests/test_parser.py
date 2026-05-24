from src.parser import VacancyParser

def test_extract_requirements_valid_html():
    """Проверяет извлечение текстовых строк из HTML."""
    html = "<div><ul><li>Знание SQL и Python</li><li>Опыт работы от 3 лет</li></ul></div>"
    result = VacancyParser.extract_requirements(html)
    assert len(result) == 2
    assert "Знание SQL и Python" in result

def test_extract_requirements_empty_input():
    """Проверяет обработку пустых данных."""
    assert VacancyParser.extract_requirements("") == []

def test_generalize_requirements_deduplication():
    """Проверяет корректность удаления дубликатов."""
    dirty_data = [" SQL ", "SQL", "Python", " SQL "]
    res = VacancyParser.generalize_requirements(dirty_data)
    assert "SQL" in res
    assert len(res) == 2
