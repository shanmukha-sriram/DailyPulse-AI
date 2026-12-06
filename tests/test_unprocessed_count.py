
import sqlite3
from tools.database import DB_PATH

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

cursor.execute("""
    SELECT COUNT(*)
    FROM articles a
    LEFT JOIN article_reports r
        ON a.id = r.article_id
    WHERE a.category IS NOT NULL
      AND a.importance_score IS NOT NULL
      AND r.article_id IS NULL
""")

count = cursor.fetchone()[0]

connection.close()

print("\n========== DATABASE STATUS ==========")
print("Eligible unprocessed articles:", count)
print("Articles available for next batch:", min(count, 6))
