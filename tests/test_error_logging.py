import sqlite3

from tools.database import DB_PATH, log_api_error


# ==========================================
# TEST VARIABLES
# ==========================================

test_article_id = 1


# ==========================================
# TEST 1: INSERT ERROR
# ==========================================

print("\n========== TEST 1: INSERT API ERROR ==========")

log_api_error(
    article_id=test_article_id,
    agent_name="Analyst",
    provider="OpenRouter",
    error_type="RateLimitError",
    error_message="429 Too Many Requests"
)

print("Error insertion test completed!")


# ==========================================
# TEST 2: RETRIEVE ERROR
# ==========================================

print("\n========== TEST 2: RETRIEVE API ERROR ==========")

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

cursor.execute("""
    SELECT
        article_id,
        agent_name,
        provider,
        error_type,
        error_message,
        timestamp

    FROM api_errors

    ORDER BY id DESC

    LIMIT 1
""")

error_record = cursor.fetchone()

connection.close()

print("\nStored error record:")
print(error_record)


# ==========================================
# TEST 3: VERIFY STORED DATA
# ==========================================

print("\n========== TEST 3: VERIFY DATA ==========")

assert error_record is not None
assert error_record[0] == test_article_id
assert error_record[1] == "Analyst"
assert error_record[2] == "OpenRouter"
assert error_record[3] == "RateLimitError"
assert error_record[4] == "429 Too Many Requests"

print("All error details verified successfully!")


# ==========================================
# FINAL RESULT
# ==========================================

print("\n================================")
print("ALL ERROR LOGGING TESTS PASSED!")
print("================================")