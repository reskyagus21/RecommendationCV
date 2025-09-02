import json
import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"

def llm_response(prompt:str,model:str="llama3.2:3b"):
    payload={"model":model,"prompt":prompt}
    result=""

    with requests.post(OLLAMA_URL,json=payload,stream=True) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if line:
                decode = line.decode("utf-8")
                try:
                    data = json.loads(decode)
                    if "response" in data:
                        result +=  data["response"]
                except json.JSONDecodeError:
                    result += decode
    return result



