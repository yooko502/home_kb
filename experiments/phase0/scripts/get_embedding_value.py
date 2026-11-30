from phase0.settings import DATA
from google import genai
from phase0.settings import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL
import psycopg

def get_text() -> list[dict]:
    cached_doc = []
    cached_line = None
    if (DATA / "raw" / "cache_line.txt").exists():
        with open(str(DATA / "raw" / "cache_line.txt"), "rb") as f:
            cached_line = f.read().split(bytes((12,)))
    conn = connect_to_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tmp_chunks WHERE dense is NULL")
    rows = cursor.fetchall()
    for row in rows:
        cached_doc.append({
            "id": row[0],
            "page_start": row[1],
            "page_end": row[2],
            "content": row[3]
        })
    cursor.close()
    return cached_doc

def call_gemini_embedding_api(text_pages: list[dict]):
    conn = connect_to_db()
    cursor = conn.cursor()
    gemini = genai.Client(api_key=GEMINI_API_KEY)
    gemini_model = GEMINI_EMBEDDING_MODEL

    for page in text_pages:
        content = page["content"]  # Assuming the content is stored as bytes in the database
        try:
            res = gemini.models.embed_content(
                model=gemini_model,
                contents=content,
                config={
                    "task_type": "RETRIEVAL_DOCUMENT",   # 问题那边用 "RETRIEVAL_QUERY"
                    "output_dimensionality": 768,        # ← 加上这一行
                },
            )
        except Exception as e:
            print(f"Error occurred for page ID {page['id']}")
            # 提交当前的事务，关闭游标
            conn.commit()
            cursor.close()
            break
        embedding = res.embeddings[0].values  
        cursor.execute(
            "UPDATE tmp_chunks SET dense = %s WHERE id = %s",
            (embedding, page["id"])
        )
    conn.commit()
    cursor.close()

def connect_to_db():
    conn = psycopg.connect(
        dbname="homekb",
        user="homekb",
        password="homekb",
        host="localhost",
        port="5432"
    )
    return conn

def main():
    text_pages = get_text()
    call_gemini_embedding_api(text_pages)

if __name__ == "__main__":
    main()