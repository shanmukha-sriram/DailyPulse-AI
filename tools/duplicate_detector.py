import sqlite3
from pathlib import Path

from sentence_transformers import SentenceTransformer, util


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "dailypulse.db"


print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded successfully!")


def detect_duplicates(threshold=0.85):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            title,
            source,
            description,
            content,
            importance_score
        FROM articles
        ORDER BY
            COALESCE(importance_score, 0) DESC,
            published_date DESC
    """)

    articles = cursor.fetchall()

    # Clear previous duplicate relationships before recalculating.
    cursor.execute("UPDATE articles SET duplicate_of = NULL")

    if len(articles) < 2:

        connection.commit()
        connection.close()

        print("Not enough articles for duplicate detection.")

        return

    # Prepare article text for embeddings.
    article_texts = []

    for article in articles:

        _, title, source, description, content, _ = article

        text = f"""
        Title: {title}
        Description: {description or ""}
        Content: {(content or "")[:1000]}
        """

        article_texts.append(text)

    # Generate embeddings.
    print("\nGenerating article embeddings...")

    embeddings = model.encode(
        article_texts,
        convert_to_tensor=True,
        normalize_embeddings=True
    )

    # Calculate cosine similarity.
    similarity_matrix = util.cos_sim(
        embeddings,
        embeddings
    )

    # Detect duplicates.
    retained_indices = []
    duplicate_count = 0

    for current_index in range(len(articles)):

        duplicate_parent = None

        for retained_index in retained_indices:

            similarity = similarity_matrix[
                current_index
            ][retained_index].item()

            if similarity >= threshold:

                duplicate_parent = articles[retained_index][0]

                print("\nDuplicate detected!")
                print("Duplicate:", articles[current_index][1])
                print("Original:", articles[retained_index][1])
                print("Similarity:", round(similarity, 3))

                break

        if duplicate_parent is None:

            retained_indices.append(current_index)

        else:

            cursor.execute("""
                UPDATE articles
                SET duplicate_of = ?
                WHERE id = ?
            """, (
                duplicate_parent,
                articles[current_index][0]
            ))

            duplicate_count += 1

    connection.commit()
    connection.close()

    print("\n========== DUPLICATE DETECTION ==========")

    print("Articles examined:", len(articles))
    print("Duplicate articles marked:", duplicate_count)
    print("Unique articles retained:", len(articles) - duplicate_count)