import sqlite3

from pathlib import Path

from sentence_transformers import SentenceTransformer, util


# Database location
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "dailypulse.db"


# Load embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model loaded successfully!")


def detect_duplicates():

    # Connect to SQLite
    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    # Retrieve articles
    cursor.execute("""

        SELECT id, title, source, description, content

        FROM articles

    """)

    articles = cursor.fetchall()

    connection.close()

    print("\nTotal articles:", len(articles))

    # Prepare article text
    article_texts = []

    for article in articles:

        article_id, title, source, description, content = article

        text = f"""
        Title: {title}
        Description: {description or ""}
        Content: {(content or "")[:1000]}
        """

        article_texts.append(text)

    # Generate embeddings
    print("\nGenerating embeddings...")

    embeddings = model.encode(
        article_texts,
        convert_to_tensor=True,
        normalize_embeddings=True
    )

    print("Embeddings generated successfully!")

    # Calculate cosine similarity
    similarity_matrix = util.cos_sim(
        embeddings,
        embeddings
    )

    # Detect similar articles
    threshold = 0.85

    duplicate_pairs = []

    for i in range(len(articles)):

        for j in range(i + 1, len(articles)):

            similarity = similarity_matrix[i][j].item()

            if similarity >= threshold:

                duplicate_pairs.append((i, j, similarity))

    # Display results
    print("\n========== DUPLICATE DETECTION ==========")

    if duplicate_pairs:

        for i, j, similarity in duplicate_pairs:

            print("\nPotential duplicate detected!")

            print("Article 1:", articles[i][1])

            print("Source 1:", articles[i][2])

            print("Article 2:", articles[j][1])

            print("Source 2:", articles[j][2])

            print("Similarity:", round(similarity, 3))

            print("-" * 60)

    else:

        print("No potential duplicates found.")

    print("\nTotal potential duplicate pairs:", len(duplicate_pairs))