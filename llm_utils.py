from langchain_ollama import OllamaLLM as Ollama
from langchain.prompts import PromptTemplate
from ollama import AsyncClient

llm = Ollama(model="qwen3:0.6b")
prompt_template = PromptTemplate(
    input_variables=["text"],
    template="Summarize this email:\n\n{text}\n\nSummary: /no_think"
)