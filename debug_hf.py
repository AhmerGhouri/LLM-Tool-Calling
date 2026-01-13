import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient
import json

load_dotenv()

token = os.getenv("HUGGINGFACE_TOKEN")
client = InferenceClient(api_key=token)

model = "meta-llama/Llama-3.1-70B-Instruct"

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a specific city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The name of the city, e.g., London",
                    }
                },
                "required": ["city"],
            },
        },
    }
]

print("\n--- Multi-turn Simulation ---")
messages = [
    {"role": "system", "content": "You are a helpful weather assistant."},
    {"role": "user", "content": "Hello"},
    {"role": "assistant", "content": "Hello! How can I help you today?"},
    {"role": "user", "content": "What is the weather in London?"}
]

models_to_test = [
    "meta-llama/Llama-3.1-70B-Instruct",
    "meta-llama/Llama-3.2-3B-Instruct",
    "Qwen/Qwen2.5-72B-Instruct-AWQ", # Usually good at tools
    "mistralai/Mistral-7B-Instruct-v0.3"
]

for m in models_to_test:
    print(f"\n--- Testing model: {m} ---")
    try:
        response = client.chat_completion(
            model=m,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            max_tokens=500
        )
        print(f"Success with {m}!")
        print(f"Tool calls: {response.choices[0].message.tool_calls}")
    except Exception as e:
        print(f"Failed with {m}: {e}")

print("\n--- Testing without tools (sanity check) ---")
try:
    response = client.chat_completion(
        model=model,
        messages=messages,
        max_tokens=500
    )
    print("Success without tools!")
    print(response.choices[0].message.content)
except Exception as e:
    print(f"Failed without tools: {e}")
