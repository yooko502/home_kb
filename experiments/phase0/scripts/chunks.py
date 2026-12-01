import pymupdf
from phase0.settings import DATA
from google import genai
from phase0.settings import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL
from phase0.connect_db import connect_to_db
import sys

def read_pdf_to_text(manual)-> list[dict]:
    doc = pymupdf.open(str(DATA / "raw" / manual)) # open a document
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

def save_content_to_db(contents: dict):
    conn = connect_to_db()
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
    text_pages = read_pdf_to_text(sys.argv[1])
    save_content_to_db(text_pages)

if __name__ == "__main__":
    main()