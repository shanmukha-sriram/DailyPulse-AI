import feedparser

from datetime import datetime, timedelta, timezone

from config.news_sources import NEWS_SOURCES


def fetch_news():

    all_articles = []

    # Calculate the last 24 hours
    current_time = datetime.now(timezone.utc)

    last_24_hours = current_time - timedelta(hours=24)

    # Iterate through all news sources
    for source_name, feed_url in NEWS_SOURCES.items():

        source_article_count = 0

        print(f"\nFetching news from: {source_name}")

        try:

            feed = feedparser.parse(feed_url)

            if feed.bozo and not feed.entries:
                print(f"Failed to read feed: {source_name}")
                continue

            for entry in feed.entries:

                published_struct = entry.get(
                    "published_parsed"
                )

                # Skip articles without publication dates
                if published_struct is None:
                    continue

                # Convert publication date into datetime
                published_date = datetime(
                    *published_struct[:6],
                    tzinfo=timezone.utc
                )

                # Filter articles published within 24 hours
                if published_date < last_24_hours:
                    continue

                article = {

                    "title": entry.get("title", "No title"),

                    "source": source_name,

                    "url": entry.get("link", ""),

                    "published_date": published_date.isoformat(),

                    "author": entry.get("author", "Unknown"),

                    "description": entry.get(
                        "summary", ""
                    )

                }

                all_articles.append(article)
                source_article_count += 1

            print(f"Articles collected in last 24 hours: {source_article_count}")

        except Exception as e:

            print(f"Error fetching {source_name}: {e}")

    print("\n================================")

    print(
        f"Total articles collected in last 24 hours: "
        f"{len(all_articles)}"
    )

    return all_articles