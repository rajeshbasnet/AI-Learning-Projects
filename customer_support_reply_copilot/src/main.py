from langchain_ollama import ChatOllama

model = ChatOllama(model="qwen3.5:9b", temperature=0, reasoning=False)
result = model.invoke("Classify this request: Please cancel my order.")
print(result.content)