import sqlite3
import json
import os

class DBManager:
    """Управление локальной БД SQLite."""
    
    def __init__(self, db_path="vacancies.db"):
        self.db_path = db_path
        self._init_db()
        
    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS vacancies (
                    id TEXT PRIMARY KEY,
                    name TEXT,
                    employer TEXT,
                    description TEXT,
                    url TEXT
                )
            ''')
            conn.commit()

    def load_from_jsonl(self, filepath):
        if not os.path.exists(filepath):
            return False
            
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM vacancies")
            if cursor.fetchone()[0] > 0:
                return True 
                
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        if data.get('download_status') == 'ok':
                            cursor.execute('''
                                INSERT OR IGNORE INTO vacancies 
                                (id, name, employer, description, url)
                                VALUES (?, ?, ?, ?, ?)
                            ''', (
                                str(data.get('id')), data.get('name'), 
                                data.get('employer'), data.get('description'), 
                                data.get('url')
                            ))
                    except json.JSONDecodeError:
                        continue
            conn.commit()
        return True
            
    def get_vacancies_by_keywords(self, keywords):
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            conditions = [f"name LIKE ?" for _ in keywords]
            query = f"SELECT * FROM vacancies WHERE " + " OR ".join(conditions)
            params = [f"%{kw}%" for kw in keywords]
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
