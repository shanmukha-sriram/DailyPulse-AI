import sqlite3

from tools.database import DB_PATH


connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

cursor.execute("""
    SELECT
        a.title,
        r.processed_at,
        LENGTH(r.research_report),
        LENGTH(r.analysis_report),
        LENGTH(r.news_summary),
        LENGTH(r.final_news)
    FROM article_reports r
    JOIN articles a
    ON r.article_id = a.id
""")

reports = cursor.fetchall()

print("\n========== SAVED REPORTS ==========")

for report in reports:

    print("\nArticle:", report[0])
    print("Processed at:", report[1])
    print("Research report characters:", report[2])
    print("Analysis report characters:", report[3])
    print("Summary characters:", report[4])
    print("Final news characters:", report[5])

connection.close()