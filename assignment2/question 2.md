Question 2: High-level architecture of an LLM chatbot

An LLM-based chatbot has a few main components that work together to understand user questions and generate answers.

1. Frontend: This is the user interface where people type questions and see the chatbot's answers

2. Backend: I would use Python and FastAPI to receive user messages and manage communication between the frontend and the LLM

3. LLM Model: The backend sends the user's question to an LLM such as GPT, Gemini or Llama. The model understands the question and generates a response

4. Prompt Engineering: We provide clear instructions to the LLM so it understands what the user is asking and responds properly.

5. Database: We can use MongoDB to store user details and chat history

6. RAG and Vector Database: If the chatbot needs to answer questions using specific documents or company data(Like private data), we can use RAG. We store document information as embeddings in a vector database such as Qdrant. When a user asks a question, the system finds related information and sends it to the LLM to generate an answer.

7. Security: We should include authentication, input validation, API key protection (in .env) and error handling to keep the chatbot secure.