import trafilatura


def extract_article_content(url: str):

    try:

        # Download the webpage
        downloaded = trafilatura.fetch_url(url)

        if downloaded is None:

            print(f"Could not download article: {url}")

            return None

        # Extract the main article content
        content = trafilatura.extract(
            downloaded,
            include_comments=False,
            include_tables=False,
            favor_precision=True
        )

        if not content:

            print(f"Could not extract content: {url}")

            return None

        return content.strip()

    except Exception as e:

        print(f"Extraction error: {e}")

        return None