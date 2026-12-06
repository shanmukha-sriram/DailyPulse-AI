import sqlite3
from tools.database import DB_PATH

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

cursor.execute("""
    SELECT id, title, category
    FROM articles
    WHERE category IS NOT NULL
""")

articles = cursor.fetchall()

print("\n========== CLASSIFIED ARTICLES ==========")

for article in articles:
    print("\nID:", article[0])
    print("Title:", article[1])
    print("Category:", article[2])

print("\nTotal classified articles:", len(articles))

connection.close()