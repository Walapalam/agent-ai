# app.py
from flask import Flask, request, jsonify, render_template

# Import our Agent class from agent.py
from agent import Agent

# 1. Initialize Flask
# This creates the web application instance
app = Flask(__name__)

# 2. --- CRITICAL ---
# Initialize the Agent *once* when the server starts.
# This creates a single, persistent 'brain' for all users.
# This is what allows the agent to remember your chat history.
print("--- Initializing AI Agent ---")
try:
    my_agent = Agent()
except Exception as e:
    print(f"FATAL ERROR: Could not initialize agent. {e}")
    my_agent = None


# 3. Create a simple "home" route
@app.route('/')
def index():
    """Serve the interactive chat interface."""
    if not my_agent:
        return "<h1>ERROR: AI Agent failed to initialize. Check server logs.</h1>", 500
    return render_template('chat.html')


# 4. Create the main chat API endpoint
@app.route('/api/chat', methods=['POST'])
def chat():
    """
    The main chat endpoint.
    Accepts a JSON body: { "prompt": "your message" }
    Returns a JSON body: { "response": "agent's response" }
    """
    if not my_agent:
        # Safety check if the agent failed to load
        return jsonify({"error": "Agent is not initialized. Check server logs."}), 500

    # 1. Get the user's prompt from the incoming JSON data
    data = request.get_json()
    if not data or 'prompt' not in data:
        return jsonify({"error": "Missing 'prompt' in JSON body"}), 400

    user_prompt = data['prompt']

    try:
        # 2. Run the agent's 'brain' with the prompt
        # The agent.run() method does all the hard work (tool calls, etc.)
        # and returns a dictionary like {"response": "..."}
        agent_response = my_agent.run(user_prompt)

        # 3. Return the agent's final response as JSON
        return jsonify(agent_response)

    except Exception as e:
        print(f"🔥 An error occurred in /api/chat: {e}")
        return jsonify({"error": f"An internal server error occurred: {e}"}), 500


# 5. --- This part runs the web server ---
if __name__ == "__main__":
    # We run on port 5001 to avoid conflicts with other apps.
    # debug=True will auto-reload the server when you save changes.
    app.run(host='0.0.0.0', port=5001, debug=True)