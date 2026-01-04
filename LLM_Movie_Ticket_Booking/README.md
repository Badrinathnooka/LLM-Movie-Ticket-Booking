
Steps to run (local Neo4j Desktop)
1. Put IMDB-Movie-Data.csv into Neo4j import directory (or upload to Aura import UI).
2. Open Neo4j Browser (or Aura console) and run import_movies.cypher to create nodes/relationships.
3. Configure backend: copy backend/.env.example -> backend/.env and set NEO4J credentials.
4. Install backend dependencies:
   cd backend
   npm install
   npm run dev   # or npm start
   Backend will be available at http://localhost:4000/graphql
5. Start the demo LLM parser for testing (optional):
   python backend/llm_parser_example.py
6. Start Streamlit frontend:
   cd frontend_streamlit
   pip install -r requirements.txt
   streamlit run app.py
7. Use the Streamlit UI to enter natural-language CRUD commands. The Streamlit app will call the LLM parser, display the translated GraphQL, and execute it on the backend GraphQL endpoint.

Sample GraphQL (manual examples)
Create movie (mutation):
mutation {
  createMovies(input:[{ids: "m10001", title:"My Test Movie", year:2025, runtime:120}]) {
    movies { ids title year runtime }
  }
}

Read (query):
query {
  movies(where: { title_CONTAINS: "Matrix" }) {
    ids title year rating actors { name } directors { name } genres { type }
  }
}

Update:
mutation {
  updateMovies(where: { ids: "m10001" }, update: { title: "My Test Movie Updated" }) {
    movies { ids title }
  }
}

Delete:
mutation {
  deleteMovies(where: { ids: "m10001" }) {
    nodesDeleted
  }
}

LLM parser notes
- The assignment requires using open-source LLMs. You can run local LLM servers (Ollama, LM Studio, Llama.cpp with an HTTP wrapper). The Streamlit app expects a simple REST endpoint that converts NL -> GraphQL.
- Example local parser (rule-based) is included in backend/llm_parser_example.py – you can implement a simple mapping or use a local LLM model and craft prompts to produce GraphQL queries/mutations.

Troubleshooting
- If you use Neo4j Aura, use the Aura connection string in .env as NEO4J_URI=neo4j+s://<HOST>:7687 and configure the import of CSV via Aura import tool.
- If GraphQL schema errors occur, check the versions of @neo4j/graphql and neo4j-driver. The package.json here pins compatible versions but upgrade carefully.
