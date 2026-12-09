from langchain.agents import create_agent
from langchain.agents.middleware import InputAgentState
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, ToolMessage

from customer_support_reply_copilot.src.langchain_tools import SUPPORT_TOOLS
from customer_support_reply_copilot.src.system_prompt import SYSTEM_PROMPT

model = ChatOllama(model="qwen3.5:9b", temperature=0, base_url="http://localhost:11434")

agent = create_agent(model=model, tools=SUPPORT_TOOLS, system_prompt=SYSTEM_PROMPT, debug=True)
agent_state = InputAgentState(messages=[HumanMessage(content="I need to cancel my order")])
results = agent.invoke(agent_state)
model_response = results["messages"][-1]
print(model_response)
