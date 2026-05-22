import streamlit as st
import os
import uuid
import time
import tempfile
from backend.config import settings
from backend.ingestion.parser import DocumentParser
from backend.ingestion.chunker import DocumentChunker
from backend.ingestion.metadata_extractor import MetadataExtractor
from backend.ingestion.pipeline import IngestionPipeline
from backend.vectorstore.embeddings import EmbeddingModel
from backend.vectorstore.store import VectorStore
from backend.retrieval.vector_retriever import VectorRetriever
from backend.retrieval.reranker import CrossEncoderReranker
from backend.retrieval.two_stage_retriever import TwoStageRetriever
from backend.llm.provider import LLMProvider
from backend.memory.buffer import ConversationMemory
from backend.citations.engine import CitationEngine
from backend.routing.router import SemanticQueryRouter
from backend.agents.rag_agent import RAGAgent
from backend.agents.calculation_agent import CalculationAgent
from backend.agents.summarization_agent import SummarizationAgent
from backend.routing.route_definitions import RouteType

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Enterprise Doc Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- GOOGLE/GEMINI STYLE CSS ---
st.markdown("""
    <style>
    .main { background-color: #f0f4f8; }
    .stDeployButton { display:none; }
    [data-testid="stSidebar"] { background-color: #ffffff; border-right: 1px solid #dadce0; }
    .stTextInput>div>div>input { border-radius: 20px; }
    .stButton>button { border-radius: 20px; }
    div[data-testid="stExpander"] { border: none; box-shadow: none; background: transparent; }
    
    /* Chat Bubble Styling */
    .user-msg {
        background-color: #1a73e8; color: white; padding: 15px; border-radius: 20px 20px 0px 20px;
        margin-bottom: 10px; width: fit-content; max-width: 80%; margin-left: auto;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1);
    }
    .assistant-msg {
        background-color: white; color: #3c4043; padding: 15px; border-radius: 20px 20px 20px 0px;
        margin-bottom: 10px; width: fit-content; max-width: 80%; border: 1px solid #dadce0;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    .citation-tag {
        display: inline-block; padding: 2px 8px; background: #f1f3f4; border: 1px solid #dadce0;
        border-radius: 4px; font-size: 10px; color: #5f6368; margin-right: 4px; margin-top: 4px;
    }
    </style>
""", unsafe_allow_content_allowed=True)

# --- INITIALIZATION ---
@st.cache_resource
def get_system():
    # Set API Key from Streamlit Secrets or Env
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
        settings.GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]

    embedding_model = EmbeddingModel()
    vector_store = VectorStore(settings.CHROMA_PERSIST_DIR, embedding_model)
    
    parser = DocumentParser()
    chunker = DocumentChunker(settings.CHUNK_SIZE, settings.CHUNK_OVERLAP)
    metadata_extractor = MetadataExtractor()
    pipeline = IngestionPipeline(parser, chunker, vector_store, metadata_extractor)
    
    vector_retriever = VectorRetriever(vector_store)
    reranker = CrossEncoderReranker()
    two_stage_retriever = TwoStageRetriever(vector_retriever, reranker)
    
    llm_provider = LLMProvider()
    llm = llm_provider.get_llm()
    memory = ConversationMemory()
    citation_engine = CitationEngine(embedding_model)
    
    router = SemanticQueryRouter(llm)
    rag_agent = RAGAgent(two_stage_retriever, llm, memory, citation_engine)
    calculation_agent = CalculationAgent(llm)
    summarization_agent = SummarizationAgent(vector_store, llm, memory)
    
    return {
        "pipeline": pipeline,
        "vector_store": vector_store,
        "router": router,
        "rag_agent": rag_agent,
        "calc_agent": calculation_agent,
        "sum_agent": summarization_agent,
        "memory": memory,
        "llm": llm
    }

sys = get_system()

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- SIDEBAR ---
with st.sidebar:
    st.image("https://www.gstatic.com/lamda/images/gemini_sparkle_v002_d473530c27e354391aa69.svg", width=40)
    st.title("Doc Intelligence")
    st.caption("Enterprise RAG System")
    
    st.divider()
    
    # Upload
    uploaded_file = st.file_uploader("Add Source", type=["pdf", "docx", "txt"])
    if uploaded_file:
        with st.spinner("Ingesting..."):
            res = sys["pipeline"].ingest_bytes(uploaded_file.read(), uploaded_file.name)
            if res.status == "success":
                st.success(f"Loaded {uploaded_file.name}")
            else:
                st.error(f"Error: {res.error}")

    # Documents List
    st.subheader("Sources")
    docs = sys["vector_store"].list_documents()
    for d in docs:
        cols = st.columns([0.8, 0.2])
        cols[0].text(f"📄 {d['filename']}")
        if cols[1].button("🗑️", key=d['filename']):
            sys["pipeline"].delete_document(d['filename'])
            st.rerun()
            
    if not docs:
        st.info("No documents uploaded yet.")

# --- MAIN CHAT ---
st.title("Chat with Knowledge")

# Display messages
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="user-msg">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="assistant-msg">{msg["content"]}', unsafe_allow_html=True)
        if "citations" in msg and msg["citations"]:
            st.markdown('<p style="font-size:10px; font-weight:bold; color:#5f6368; margin-top:10px;">SOURCES</p>', unsafe_allow_html=True)
            for c in msg["citations"]:
                st.markdown(f'<span class="citation-tag">{c["source_filename"]} (p.{c["page_number"]})</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# Input
if prompt := st.chat_input("Ask a question about your sources..."):
    # Show user message
    st.markdown(f'<div class="user-msg">{prompt}</div>', unsafe_allow_html=True)
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.spinner("Thinking..."):
        # 1. Route
        decision = sys["router"].route(prompt)
        
        # 2. Agent Dispatch
        if decision.route == RouteType.VECTOR_SEARCH:
            res = sys["rag_agent"].answer(prompt, st.session_state.session_id)
        elif decision.route == RouteType.CALCULATION:
            res = sys["calc_agent"].calculate(prompt)
            if "ERROR: Not a mathematical query." in res.answer:
                res = sys["rag_agent"].answer(prompt, st.session_state.session_id)
        elif decision.route == RouteType.SUMMARIZE:
            res = sys["sum_agent"].summarize(prompt, st.session_state.session_id)
        elif decision.route == RouteType.CHITCHAT:
            history = sys["memory"].get_history_string(st.session_id)
            full_prompt = f"System: Technical assistant\\nHistory: {history}\\nHuman: {prompt}\\nAssistant:"
            ans = sys["llm"].invoke(full_prompt)
            res = type('obj', (object,), {'answer': ans.content, 'citations': [], 'route_used': 'CHITCHAT'})
            sys["memory"].add_exchange(st.session_state.session_id, prompt, ans.content)

        # Save and show assistant response
        st.session_state.messages.append({
            "role": "assistant", 
            "content": res.answer, 
            "citations": getattr(res, 'citations', []),
            "route": res.route_used
        })
        st.rerun()
