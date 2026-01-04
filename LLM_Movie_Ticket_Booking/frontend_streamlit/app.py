import streamlit as st
import requests


st.title('Natural Language MangoDB CRUD')

backend_url = 'http://localhost:4000/graphql'
llm_url =  'http://127.0.0.1:5001/parse'
nl = st.text_area('Enter a natural language command (create, retrieve, update, delete):', height=120)

if st.button('Translate & Execute'):
    if nl.strip() == '':
        st.warning('Enter a natural language command first.')
    else:
        try:
            resp = requests.post(llm_url, json={'text': nl}, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                gql_text = data.get('graphql')
                st.subheader('Translated GraphQL:')
                st.code(gql_text or '<no graphql returned>')
                if gql_text:
                    gql_resp = requests.post(backend_url, json={'query': gql_text}, timeout=15)
                    st.subheader('Execution result:')
                    st.json(gql_resp.json())
            else:
                st.error(f'LLM parse error: {resp.status_code} {resp.text}')
        except Exception as e:
            st.error(f'Error calling LLM parsing endpoint: {e}')
