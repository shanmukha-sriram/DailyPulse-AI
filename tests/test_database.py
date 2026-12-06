from tools.database import (
    init_db,
    insert_articles,
    get_all_articles
)

init_db()

insert_articles()

articles = get_all_articles()

print("\nTotal articles stored:", len(articles))

for article in articles[:3]:

    print("\nTitle:", article[1])

    print("Source:", article[2])

    print("URL:", article[3])