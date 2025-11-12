# agent.py
import os
import json
from dotenv import load_dotenv

# We will ONLY use the 'google.generativeai' library
import google.generativeai as genai

import google.ai.generativelanguage as glm

# --- Import our tools ---
from tools import get_current_time, get_weather, available_tools


class Agent:
    """
    The main agent "brain" or orchestrator.
    """

    def __init__(self):
        # 1. Load API Key
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found. Please set it in your .env file.")

        genai.configure(api_key=api_key)

        # 2. Get our tool definitions and the lookup dictionary
        self.tool_definitions = [get_current_time, get_weather]
        self.tool_registry = available_tools

        print("Agent Initializing...")
        print(f"  Discovered Tools: {', '.join(self.tool_registry.keys())}")

        # 3. Initialize the Gemini Model
        #
        #    *** THIS IS THE MAIN FIX ***
        #    We are using the stable 'gemini-pro' model
        #
        self.model = genai.GenerativeModel(
            model_name='gemini-2.5-flash',  # Changed from gemini-1.5-flash
            tools=self.tool_definitions
        )

        # 4. Start a new chat session
        self.chat = self.model.start_chat()
        print("✅ Agent is online and ready.")

    def run(self, user_prompt):
        """
        The main run loop for the agent.
        Takes a user prompt, orchestrates tool calls, and returns a final response.
        """
        print(f"\n👤 You: {user_prompt}")

        try:
            # 1. Send the prompt to the model
            response = self.chat.send_message(user_prompt)

            # 2. Check if the model wants to call a function
            try:
                call = response.candidates[0].content.parts[0].function_call
                function_name = call.name

                # Debug: print the raw call object to see what's happening
                print(f"  🔍 Debug - Raw call object: {call}")

                if not function_name:
                    raise AttributeError("Function name is empty")

            except (AttributeError, IndexError, ValueError):
                # No function call, just a text response
                print(f"✨ Agent: {response.text}")
                return {"response": response.text}

            # 3. --- ⛔️ GUARDRAIL SPOT ⛔️ ---
            # The model wants to call a function. We intercept it here.
            function_name = call.name

            # Safely handle possible None or non-mapping call.args
            raw_args = getattr(call, "args", None) or {}
            try:
                # If raw_args supports .items(), build a dict from it
                function_args = {key: value for key, value in raw_args.items()}
            except Exception:
                # Fallbacks: if it's already a dict-like, cast; otherwise empty
                if isinstance(raw_args, dict):
                    function_args = dict(raw_args)
                else:
                    function_args = {}

            print(f"  🧠 Agent wants to call: {function_name}({function_args})")

            # This is where you build your safety logic.
            if function_name not in self.tool_registry:
                print(f"   🚫 SAFETY: Agent tried to call an unknown tool '{function_name}'. Aborting.")
                return {"response": f"I'm sorry, I don't know how to perform the action '{function_name}'."}

            print("   ✅ GUARDRAIL: Action is known and safe. Proceeding.")

            # 4. Execute the tool
            tool_function = self.tool_registry[function_name]
            tool_output_json = tool_function(**function_args)
            print(f"  Tool Output (JSON): {tool_output_json}")

            # 5. Send the tool's output back to the model
            #
            #    *** THIS IS THE OTHER FIX ***
            #    We use 'types.Part' to correctly build the function response
            #
            response = self.chat.send_message(
                glm.Part(
                    function_response=glm.FunctionResponse(
                        name=function_name,
                        response={"result": json.loads(tool_output_json)}
                    )
                )
            )

            # 6. Get the final, natural-language response
            print(f"✨ Agent: {response.text}")
            return {"response": response.text}

        except Exception as e:
            print(f"🔥 An error occurred in the agent run loop: {e}")
            return {"response": f"An unexpected error occurred: {str(e)}"}


# --- This part lets us test the file directly ---
if __name__ == "__main__":

    my_agent = Agent()

    print("--- Agent Test Mode ---")
    print("Type 'exit' to quit.")

    while True:
        user_input = input("You: ")
        if user_input.lower() == 'exit':
            break

        agent_response = my_agent.run(user_input)