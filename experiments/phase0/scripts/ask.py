from openai import OpenAI
from phase0.settings import DEEPSEEK_API_KEY, DEEPSEEK_MODEL
from phase0.settings import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL
from google import genai
import sys
import json
import numpy as np
from phase0.connect_db import connect_to_db

def search_manuals(query: str) -> list[dict]:
    gemini = genai.Client(api_key=GEMINI_API_KEY)
    gemini_model = GEMINI_EMBEDDING_MODEL
    res = gemini.models.embed_content(
        model=gemini_model,
        contents=query,
        config={
            "task_type": "RETRIEVAL_QUERY",
            "output_dimensionality": 768,
        },
    )
    query_embedding = res.embeddings[0].values
    embedding_values = np.array(query_embedding, dtype=np.float32)
    conn = connect_to_db()
    rows = []
    results = []
    with conn.cursor() as cur:
        cur.execute(
            "SELECT page_start, page_end, content, 1-(dense <=> %s ) as score FROM tmp_chunks  ORDER BY dense <=> %s LIMIT 5",
            (embedding_values, embedding_values)
        )
        rows = cur.fetchall()
    for row in rows:
        results.append({
            "page_start": row[0],
            "page_end": row[1],
            "content": row[2],
            "score": row[3]
        })

    return results

def ask_deepseek(question: str) -> str:
    ds = OpenAI(api_key=DEEPSEEK_API_KEY, base_url="https://api.deepseek.com")
    ds_model = DEEPSEEK_MODEL
    TOOLS = [
        {
            "type": "function",
            "function": {
                "name": "search_manuals",
                "description": "Search for manuals based on a query.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query for manuals.",
                        },
                    },
                    "required": ["query"],
                },
            },
        },
    ]

    response = ds.chat.completions.create(
        model=ds_model,
        messages=[
            {"role": "system", "content": "你是用户家里的物品说明书助手。检索数据库中的说明书（日语），返回最相关的内容。"},
            {"role": "user", "content": question},
        ],
        reasoning_effort="none",
        tools=TOOLS,
    )
    if not response.choices[0].message.tool_calls:
        return response.choices[0].message.content
    tool_call = response.choices[0].message.tool_calls[0]
    function_name = tool_call.function.name
    arguments = json.loads(tool_call.function.arguments)
    # print(f"Function call: {function_name} with arguments: {arguments}, response: {response.choices[0].message.content}")
    if function_name == "search_manuals":
        query = arguments.get("query")
        search_results = search_manuals(query)
        # Add the search results to the conversation
        response = ds.chat.completions.create(
            model=ds_model,
            messages=[
                {"role": "system", 
                "content": 
                    """你是用户家里的物品说明书助手。
                    需要说明书内容时调用 search_manuals。只根据检索到的内容回答,找不到就直说。
                    另有以下要求：
                    1. 回答时请使用中文。
                    2. 机器上的按键、菜单要写出日文原文，用「」括起来，再用括号附上中文意思。
                    3. 资料里找不到答案时，直接说「说明书里没有找到相关内容」。
                    """
                },
                {"role": "user", "content": question},
                {"role": "assistant", "content": f"Search results for '{query}': {search_results}"},
            ],
            reasoning_effort="none",
            tools=TOOLS,
        )

    return response.choices[0].message.content

def main():
    question = sys.argv[1]
    answer = ask_deepseek(question)
    print(answer)

if __name__ == "__main__":
    main()