#------------------------------------
import os
from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.yfinance import YFinanceTools
os.environ["GROQ_API_KEY"] = " "
agent = Agent(
    model=Groq(id="openai/gpt-oss-120b"),
    tools=[
        YFinanceTools(
            enable_stock_price=True,
            enable_company_info=True
        )
    ],
    instructions=[
        "Use tables whenever possible.",
        "Generate a professional financial report.",
        "Include current stock price.",
         "Include company information.",
        "Give a concise summary."
    ],
    markdown=True
)

agent.print_response(
    "Generate a report on NVIDIA (NVDA)",
    stream=True
)
#------------------------------------

from groq import Groq
client=Groq(
    api_key=""
)
response=client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
        "role":"user",
        "content":"""
        goal:
        oraganize a college annual sports event.
        generate step-by-step plan.
        """
        }
    ]
)
print(response.choices[0].message.content)

#------------------------------------

from groq import Groq
client=Groq(
    api_key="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"
)
reponse=client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role":"user",
            "content":"""
            question:
            what is 25 * 10?
            show:
            thought
            action
            observation
            final response
            """
        }
    ]
)
print(reponse.choices[0].message.content)

#------------------------------------
#------------------------------------

#3.How to convert the chain to web API using LANGSERVE framework

import os
import threading
import uvicorn
import nest_asyncio

from fastapi import FastAPI
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langserve import add_routes

os.environ["GROQ_API_KEY"] = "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"

app = FastAPI()

llm = ChatGroq(model="openai/gpt-oss-20b")

prompt = ChatPromptTemplate.from_template(
    "You are an expert teacher. Explain {question} clearly."
)

chain = prompt | llm | StrOutputParser()

add_routes(app, chain, path="/chat")

nest_asyncio.apply()

threading.Thread(
    target=lambda: uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    ),
    daemon=True
).start()

print("Server: http://127.0.0.1:8000")


import requests

response = requests.post(
    "http://127.0.0.1:8000/chat/invoke",
    json={"input": {"question": "What is LangServe?"}}
)

print(response.json())
#------------------------------------

#4.Build a Self-correcting Coding Assistant with LangChain

!pip install -q langchain langchain-core langchain-groq

import os
import subprocess
import tempfile
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

os.environ["GROQ_API_KEY"] = "your key"

llm = ChatGroq(model="llama-3.1-8b-instant")

code_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are an expert Python coding assistant. "
     "Generate only executable Python code. "
     "Do not use markdown. Do not explain."),
    ("user", "{task}")
])

fix_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are a self-correcting Python coding assistant. "
     "Fix the given code using the error message. "
     "Return only corrected executable Python code. "
     "Do not use markdown. Do not explain."),
    ("user",
     "Task:\n{task}\n\nCode:\n{code}\n\nError:\n{error}")
])

code_chain = code_prompt | llm | StrOutputParser()
fix_chain = fix_prompt | llm | StrOutputParser()


def clean_code(code):
    code = code.replace("```python", "").replace("```", "")
    return code.strip()


def run_python_code(code):
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code)
        file_path = f.name

    result = subprocess.run(
        ["python", file_path],
        capture_output=True,
        text=True,
        timeout=10
    )

    if result.returncode == 0:
        return True, result.stdout
    else:
        return False, result.stderr


def self_correcting_coding_assistant(task, max_attempts=3):
    print("USER TASK:")
    print(task)
    print("\nGenerating code...\n")

    code = clean_code(code_chain.invoke({"task": task}))


    if "factorial" in task.lower():
      code = code.replace("factorial(5)", "fact(5)")
    for attempt in range(1, max_attempts + 1):
        print(f"\nAttempt {attempt}")
        print("-" * 40)
        print(code)

        success, output = run_python_code(code)

        if success:
            print("\nCode executed successfully!")
            print("\nOUTPUT:")
            print(output)
            return code

        print("\nError found:")
        print(output)

        print("\nCorrecting code...\n")
        code = clean_code(
            fix_chain.invoke({
                "task": task,
                "code": code,
                "error": output
            })
        )

    print("\nCould not fix the code within max attempts.")
    return code
final_code = self_correcting_coding_assistant(
    "Write Python code to calculate factorial of 5 using recursion."
)
#------------------------------------

#5. Building a Finance Bot with LangGraph.
!pip install -q langgraph langchain langchain-core langchain-groq
import os
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
from IPython.display import Image, display
os.environ["GROQ_API_KEY"] = "YOUR KEY"
llm = ChatGroq(model="llama-3.1-8b-instant")

class FinanceState(TypedDict):
    question: str
    stock: str
    price: float
    answer: str

def extract_stock(state: FinanceState):
    question = state["question"].upper()
    if "APPLE" in question or "AAPL" in question:
        stock = "AAPL"
    elif "TESLA" in question or "TSLA" in question:
        stock = "TSLA"
    elif "MICROSOFT" in question or "MSFT" in question:
        stock = "MSFT"
    else:
        stock = "UNKNOWN"
    return {"stock": stock}

def get_stock_price(state: FinanceState):
    fake_prices = {
        "AAPL": 195.50,
        "TSLA": 180.25,
        "MSFT": 420.10,
        "UNKNOWN": 0.0
    }
    price = fake_prices[state["stock"]]
    return {"price": price}

def generate_answer(state: FinanceState):
    prompt = f"""
    You are a finance assistant.
    User question: {state['question']}
    Stock symbol: {state['stock']}
    Stock price: {state['price']}
    Give a simple financial response.
    Do not give investment advice.
    """
    response = llm.invoke(prompt)
    return {"answer": response.content}

graph = StateGraph(FinanceState)
graph.add_node("extract_stock", extract_stock)
graph.add_node("get_stock_price", get_stock_price)
graph.add_node("generate_answer", generate_answer)
graph.add_edge(START, "extract_stock")
graph.add_edge("extract_stock", "get_stock_price")
graph.add_edge("get_stock_price", "generate_answer")
graph.add_edge("generate_answer", END)
finance_bot = graph.compile()
display(
    Image(finance_bot.get_graph().draw_mermaid_png())
)

result = finance_bot.invoke({
    "question": "What is the current price of MICROSOFT stock?"
})
print(result["answer"])

#------------------------------------
#6. Create an AI-Powered Sales Report Analyzer with LlamaIndex

import os
import pandas as pd
from llama_index.core import Document, VectorStoreIndex, Settings
from llama_index.core.embeddings import MockEmbedding
from llama_index.llms.openai_like import OpenAILike

os.environ["GROQ_API_KEY"] = ""

Settings.llm = OpenAILike(
    model="openai/gpt-oss-120b",
    api_base="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
    is_chat_model=True,
    is_function_calling_model=False
)

Settings.embed_model = MockEmbedding(embed_dim=384)

sales_df = pd.DataFrame({
    "Month": ["Jan", "Feb", "Mar", "Apr", "May"],
    "Product": ["Laptop", "Mobile", "Tablet", "Laptop", "Mobile"],
    "Region": ["South", "North", "East", "West", "South"],
    "Revenue": [50000, 40000, 25000, 60000, 55000],
    "Profit": [10000, 8000, 4000, 12000, 11000]
})
display(sales_df)

sales_text = sales_df.to_string(index=False)
document = Document(
    text=f"""
Sales Report:
{sales_text}
"""
)

index = VectorStoreIndex.from_documents([document])

query_engine = index.as_query_engine()

response = query_engine.query(
    "Which product generated the highest total revenue? Show calculation."
)
print(response)

#------------------------------------

#7.Create a Market Research Agent with RAG & Cohere

!pip install -U cohere numpy pandas
import os, cohere, numpy as np

os.environ["COHERE_API_KEY"] = "bVXzmXod4Xu6tkBhPk5P7BO6H2Of996pERVMFtWO"
co = cohere.ClientV2(api_key=os.environ["COHERE_API_KEY"])

docs = [
    "EVs are growing due to fuel prices, incentives and environmental awareness.",
    "Indian EV market is driven by two-wheelers, three-wheelers and urban mobility.",
    "Challenges include charging, battery cost, range anxiety and supply chain.",
    "Competitors include Tata, Mahindra, Ola, Ather and MG.",
    "Customers prefer EVs due to low running cost and reduced emissions.",
    "Battery swapping and fast charging are major opportunities."
]

e = co.embed(
    model="embed-v4.0",
    texts=docs,
    input_type="search_document",
    embedding_types=["float"]
).embeddings.float

query = "Market research on electric vehicles in India"

qe = co.embed(
    model="embed-v4.0",
    texts=[query],
    input_type="search_query",
    embedding_types=["float"]
).embeddings.float[0]

scores = [
    np.dot(qe, d) / (np.linalg.norm(qe) * np.linalg.norm(d))
    for d in e
]

retrieved = [
    docs[i] for i in np.argsort(scores)[-5:][::-1]
]

r = co.rerank(
    model="rerank-v3.5",
    query=query,
    documents=retrieved,
    top_n=3
)

context = "\n".join(
    retrieved[x.index] for x in r.results
)

answer = co.chat(
    model="command-a-03-2025",
    messages=[{
        "role": "user",
        "content": f"Write a market research report on {query} using:\n{context}"
    }]
)

print(answer.message.content[0].text)


#------------------------------------

#8.Design a Data Analysis Agent with Phidata

!pip install -q phidata groq pandas
import os
import pandas as pd
from phi.agent import Agent
from phi.model.groq import Groq
os.environ["GROQ_API_KEY"]=""
df=pd.DataFrame({
    "month":["jan","feb","march"],
    "product":["mob","lap","com"],
    "revenue":[400,600,880],
    "profit":[12,23,45]
})
display(df)
data_text=df.to_string(index=False)
agnt=Agent(
    model=Groq(id="openai/gpt-oss-120b"),
    instructions=[
        "you are an data analysis agent",
        "analyze the given data carefully",
        "show calculation clearly",
        "generate report"
    ],
    markdown=True
)
qsn="which product has highest revenue?show calculation."
response=agnt.run(
    f"""
    here is response
    {data_text}
    qsn:{qsn}
    """
)
print(response.content)

#------------------------------------

#9.Simple Customer Support Chatbot using LangGraph Multi-Agent Workflow
import os
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from IPython.display import Image, display

# Add your Groq API key
os.environ["GROQ_API_KEY"] = "YOUR KEY"

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0
)

class ChatState(TypedDict):
    query: str
    category: str
    response: str

def router_agent(state):
    query = state["query"]

    prompt = f"""
Classify this customer query into one category:
faq, order, or complaint.

Query: {query}

Return only one word.
"""
    result = llm.invoke([HumanMessage(content=prompt)])
    category = result.content.strip().lower()

    if "order" in category:
        category = "order"
    elif "complaint" in category:
        category = "complaint"
    else:
        category = "faq"

    return {"category": category}

def faq_agent(state):
    query = state["query"]

    prompt = f"""
You are an FAQ support agent.
Answer this customer question politely:

{query}
"""
    result = llm.invoke([HumanMessage(content=prompt)])
    return {"response": result.content}

def order_agent(state):
    query = state["query"]

    prompt = f"""
You are an order support agent.
Help the customer with order-related query.
If order ID is missing, ask for it politely.

Query: {query}
"""
    result = llm.invoke([HumanMessage(content=prompt)])
    return {"response": result.content}

def complaint_agent(state):
    query = state["query"]

    prompt = f"""
You are a complaint support agent.
Apologize politely and suggest the next step.

Complaint: {query}
"""
    result = llm.invoke([HumanMessage(content=prompt)])
    return {"response": result.content}

def route(state):
    if state["category"] == "order":
        return "Order_Agent"
    elif state["category"] == "complaint":
        return "Complaint_Agent"
    else:
        return "FAQ_Agent"

workflow = StateGraph(ChatState)

workflow.add_node("Router_Agent", router_agent)
workflow.add_node("FAQ_Agent", faq_agent)
workflow.add_node("Order_Agent", order_agent)
workflow.add_node("Complaint_Agent", complaint_agent)

workflow.set_entry_point("Router_Agent")

workflow.add_conditional_edges(
    "Router_Agent",
    route,
    {
        "FAQ_Agent": "FAQ_Agent",
        "Order_Agent": "Order_Agent",
        "Complaint_Agent": "Complaint_Agent"
    }
)

workflow.add_edge("FAQ_Agent", END)
workflow.add_edge("Order_Agent", END)
workflow.add_edge("Complaint_Agent", END)

app = workflow.compile()
display(Image(app.get_graph().draw_mermaid_png()))

query = "I received a damaged product"

result = app.invoke({
    "query": query,
    "category": "",
    "response": ""
})

print("User Query:", query)
print("Category:", result["category"])
print("Bot Response:", result["response"])

#-------------------------------------
# 10.Design a Stock Analysis Agent with CrewAI

import os
import yfinance as yf
import nest_asyncio
from crewai import Agent, Task, Crew, Process, LLM

nest_asyncio.apply()

os.environ["GROQ_API_KEY"] = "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"

llm = LLM(
    model="groq/openai/gpt-oss-20b",
    api_key=os.environ["GROQ_API_KEY"]
)


info = yf.Ticker("AAPL").info

stock_data = f"""
Company: {info.get('longName')}
Price: {info.get('currentPrice')}
Market Cap: {info.get('marketCap')}
P/E: {info.get('trailingPE')}
"""

analyst = Agent(
    role="Stock Analyst",
    goal="Analyze stock data and explain it simply",
    backstory="You are a financial analyst who explains stock performance clearly.",
    llm=llm,
    verbose=True
)

writer = Agent(
    role="Report Writer",
    goal="Write a simple stock analysis report",
    backstory="You write beginner-friendly financial reports.",
    llm=llm,
    verbose=True
)

analysis_task = Task(
    description=f"Analyze this stock data:\n{stock_data}",
    expected_output="A short analysis with strengths and risks.",
    agent=analyst
)

report_task = Task(
    description="Write a simple stock analysis report using the analysis.",
    expected_output="A structured report with overview, analysis, risks, and conclusion.",
    agent=writer
)

crew = Crew(
    agents=[analyst, writer],
    tasks=[analysis_task, report_task],
    process=Process.sequential,
    verbose=True
)

# Run
result = await crew.kickoff_async()

print(result)

#------------------------------------

# #11.Develop an AI Research Agent with Autogen

import os
from autogen import AssistantAgent, UserProxyAgent

os.environ["GROQ_API_KEY"] = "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"

llm_config = {
    "config_list": [
        {
            "model": "openai/gpt-oss-120b",
            "api_key": os.environ["GROQ_API_KEY"],
            "base_url": "https://api.groq.com/openai/v1"
        }
    ]
}

research_agent = AssistantAgent(
    name="Research_Agent",
    system_message="""
You are an AI Research Agent.

Your task :
1. Study the given research topic.
2. Identify important concepts 
3. Summarize  applications.
4. Discuss advantages and limitations.
5. Present the findings in a clear research-report format.
""",
    llm_config=llm_config,
)

user_proxy = UserProxyAgent(
    name="User_Proxy",

    human_input_mode="NEVER",

    code_execution_config={
        "work_dir": "research",
        "use_docker": False
    }
)

user_proxy.initiate_chat(
    research_agent,
    message="""
Research the topic:

"Applications of Generative AI in Healthcare"

Prepare a short research report containing:
- Introduction
- Important applications
- Benefits
- Challenges
- Future scope
- Conclusion
"""
)

#---------------------

#12.AI Observability with LangSmith is to trace one simple LLM call 
#and then view that run in the LangSmith dashboard.

# !pip install -U langsmith langchain-groq

import os
from langchain_groq import ChatGroq

os.environ["GROQ_API_KEY"] = ""
os.environ["LANGSMITH_API_KEY"] = ""

os.environ["LANGSMITH_TRACING"] = "true"

os.environ["LANGSMITH_PROJECT"] = "AI-Observability-Demo"

llm = ChatGroq(
    model="openai/gpt-oss-120b"
)
response = llm.invoke(
    "Explain Artificial Intelligence in  sentences."
)

print(response.content)
