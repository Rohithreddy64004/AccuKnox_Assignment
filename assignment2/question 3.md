Please explain vector databases. If you were to select a vector database for a hypothetical problem (you may define the problem) which one will you choose, and why?

A vector database is used to store information as numerical values called embeddings. It helps find information based on meaning rather than just matching exact words

In my internship at Proficon Labs, I worked on an employee work and knowledge assistant where managers could ask questions about employee work updates and get relevant information.

For this project, we needed a way to find relevant information from MongoDB based on the manager's question. A normal database search mainly looks for matching words, but a vector database can find information based on meaning.

We used embeddings to convert the information into numerical vectors and stored them in Qdrant. When a manager asked a question, the system converted the question into an embedding and searched Qdrant for similar information. The retrieved results were then passed to the LLM to generate an answer

I would choose Qdrant because it supports similarity search, metadata filtering and integrates well with Python and LangChain. It is also useful for building RAG-based applications

This approach helps the chatbot retrieve relevant information and give more accurate answers based on the available data
