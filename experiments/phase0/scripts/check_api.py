from openai import OpenAI
from phase0.cost import log_call
from phase0.settings import DEEPSEEK_API_KEY, DEEPSEEK_MODEL
from openai import OpenAI
from phase0.settings import GEMINI_API_KEY, GEMINI_EMBEDDING_MODEL
from google import genai
import sys

def check_deepseek_api():
    ds = OpenAI(api_key=DEEPSEEK_API_KEY,base_url="https://api.deepseek.com")
    ds_model = DEEPSEEK_MODEL

    response = ds.chat.completions.create(
        model=ds_model,
        messages=[
            {"role": "user", "content": "用中文解释[アニメ]是什么意思。"},
        ],
        reasoning_effort="none"
    )
    print(response.choices[0].message.content)
    log_call(
        provider="deepseek",
        model=ds_model,
        purpose="check_api",
        input_tokens=response.usage.prompt_tokens,
        output_tokens=response.usage.completion_tokens
    )

def check_gemini_api():
    gemini = genai.Client(api_key=GEMINI_API_KEY)
    gemini_model = GEMINI_EMBEDDING_MODEL
    response = gemini.models.embed_content(
        model=gemini_model,
        contents="用中文解释[アニメ]是什么意思。"
    )
    print(response.embeddings)

def execute_method(method_name):
    if method_name == "check_deepseek_api":
        check_deepseek_api()
    elif method_name == "check_gemini_api":
        check_gemini_api()
    else:
        print(f"Method '{method_name}' not found.")

def main():
    execute_method(sys.argv[1])

if __name__ == "__main__":
    main()