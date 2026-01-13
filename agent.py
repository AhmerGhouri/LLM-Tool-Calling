from huggingface_hub import InferenceClient
import json
from weather_service import get_weather

class WeatherAgent:
    def __init__(self, hf_token, openweather_api_key):
        # Using a more recent and stable model for tool calling
        self.model = "meta-llama/Llama-3.3-70B-Instruct"
        self.client = InferenceClient(api_key=hf_token)
        self.openweather_api_key = openweather_api_key
        self.messages = [
            {"role": "system", "content": "You are a helpful weather assistant. Use the provided tool to fetch weather data when asked about the weather in a specific city."}
        ]
        
        # Tool definition for Hugging Face (OpenAI compatible format)
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "get_weather",
                    "description": "Get the current weather for a specific city or city area.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "city": {
                                "type": "string",
                                "description": "The name of the city or city area, e.g., London or Westminster",
                            }
                        },
                        "required": ["city"],
                    },
                },
            }
        ]

    def _prepare_messages(self, messages):
        """Ensure all messages are dicts for the API."""
        prepared = []
        for msg in messages:
            if hasattr(msg, "to_dict"):
                prepared.append(msg.to_dict())
            elif not isinstance(msg, dict):
                # Manual conversion for assistant messages with tool calls if needed
                d = {"role": msg.role, "content": msg.content}
                if hasattr(msg, "tool_calls") and msg.tool_calls:
                    d["tool_calls"] = [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        } for tc in msg.tool_calls
                    ]
                prepared.append(d)
            else:
                prepared.append(msg)
        return prepared

    def ask(self, query):
        self.messages.append({"role": "user", "content": query})
        
        try:
            # First request to check for tool calls
            response = self.client.chat_completion(
                model=self.model,
                messages=self._prepare_messages(self.messages),
                tools=self.tools,
                tool_choice="auto",
                max_tokens=500
            )
            
            response_message = response.choices[0].message
            tool_calls = response_message.tool_calls
            
            if tool_calls:
                # Add the assistant's message with tool calls to history
                self.messages.append(response_message)
                
                # Handle tool calls
                for tool_call in tool_calls:
                    if tool_call.function.name == "get_weather":
                        args = tool_call.function.parameters if hasattr(tool_call.function, 'parameters') else json.loads(tool_call.function.arguments)
                        if isinstance(args, str):
                            args = json.loads(args)
                        
                        weather_info = get_weather(args["city"], self.openweather_api_key)
                        
                        # Add tool response to history
                        self.messages.append({
                            "tool_call_id": tool_call.id,
                            "role": "tool",
                            "name": "get_weather",
                            "content": weather_info,
                        })
                
                # Get final response from model
                second_response = self.client.chat_completion(
                    model=self.model,
                    messages=self._prepare_messages(self.messages),
                    max_tokens=500
                )
                final_text = second_response.choices[0].message.content
                self.messages.append({"role": "assistant", "content": final_text})
                return final_text
            
            else:
                final_text = response_message.content
                self.messages.append({"role": "assistant", "content": final_text})
                return final_text

        except Exception as e:
            return f"Error communicating with Hugging Face: {str(e)}"

if __name__ == "__main__":
    # Example usage:
    # agent = WeatherAgent("HF_TOKEN", "OWM_KEY")
    # print(agent.ask("What is the weather in Paris?"))
    pass
