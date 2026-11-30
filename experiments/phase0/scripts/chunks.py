import pymupdf
from phase0.settings import DATA
from google import genai
from phase0.settings import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL
import psycopg

def read_pdf_to_text()-> list[dict]:
    doc = pymupdf.open(str(DATA / "raw" / "e14_r14_e15_s3gen2_ug_ja.pdf")) # open a document
    text_pages = []
    for i, page in enumerate(doc): # iterate the document pages
        text = page.get_text() # get plain text (is in UTF-8)
        text_len = len(text)
        page_number = i + 1
        if text_len < 500:  # 如果文本长度小于500，就跳过
            text_pages.append({"page_start": page_number, "page_end": page_number, "content": text}) # write text of page
        if text_len > 500:  # 如果文本长度大于500，就切片
            for j in range(0, text_len, 500):
                chunk = text[j:j+500]
                text_pages.append({"page_start": page_number, "page_end": page_number, "content": chunk}) # write text of page
    doc.close()
    return text_pages

# 先五百一切片段，把它存到数据库里，存入page start和page end 和content
# 之后从数据库里取出所有的content呼叫gemini的api，遇到超时就把当前error的id写到一个txt里
# 下次再从txt里读取id继续呼叫，直到所有的content都呼叫完毕

def save_content_to_db(contents: dict):
    conn = psycopg.connect(
        dbname="homekb",
        user="homekb",
        password="homekb",
        host="localhost",
        port="5432"
    )
    cursor = conn.cursor()
    for content in contents:
        cursor.execute(
            "INSERT INTO tmp_chunks (page_start, page_end, content) VALUES (%s, %s, %s)",
            (content["page_start"], content["page_end"], content["content"])
        )
    conn.commit()
    cursor.close()
    conn.close()

def main():
    text_pages = read_pdf_to_text()
    save_content_to_db(text_pages)
    # save_chunks_to_db(chunks)

if __name__ == "__main__":
    main()