import sqlite3
from tools.database import DB_PATH

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

cursor.execute("""
    SELECT title, category, importance_score, importance_reason
    FROM articles
    WHERE importance_score IS NOT NULL
    ORDER BY importance_score DESC
""")

articles = cursor.fetchall()

print("\n========== NEWS IMPORTANCE RANKING ==========")

for article in articles:

    print("\nTitle:", article[0])
    print("Category:", article[1])
    print("Score:", article[2])
    print("Reason:", article[3])

print("\nTotal scored articles:", len(articles))

connection.close()