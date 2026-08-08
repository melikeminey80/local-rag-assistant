from pathlib import Path

import streamlit as st

from src.ingest import process_pdf
from src.rag_app import answer_question_with_sources


DATA_FOLDER = Path("data")
DATA_FOLDER.mkdir(parents=True, exist_ok=True)


st.set_page_config(
    page_title="Local RAG Assistant",
    page_icon="📚",
    layout="centered",
)


# -------------------------
# SESSION STATE
# -------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# -------------------------
# SIDEBAR
# -------------------------

with st.sidebar:
    st.header("📄 Documents")

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"],
    )

    if uploaded_file is not None:
        file_path = DATA_FOLDER / uploaded_file.name

        if st.button(
            "Process Document",
            type="primary",
            use_container_width=True,
        ):
            try:
                with st.spinner(
                    "PDF is being processed..."
                ):
                    file_path.write_bytes(
                        uploaded_file.getbuffer()
                    )

                    chunk_count = process_pdf(file_path)

                st.success(
                    f"Document processed successfully. "
                    f"{chunk_count} chunks created."
                )

            except Exception as error:
                st.error(f"Error: {error}")

    st.divider()

    st.subheader("Available PDFs")

    pdf_files = sorted(DATA_FOLDER.glob("*.pdf"))

    if pdf_files:
        for pdf_file in pdf_files:
            st.write(f"✓ {pdf_file.name}")
    else:
        st.caption("No PDF has been added yet.")

    st.divider()

    if st.button(
        "🗑 Clear Chat",
        use_container_width=True,
    ):
        st.session_state.messages = []
        st.rerun()


# -------------------------
# MAIN PAGE
# -------------------------

st.title("📚 Local RAG Assistant")

st.caption(
    "Offline document Q&A powered by "
    "Microsoft Foundry Local, SQLite and embeddings."
)


# -------------------------
# DISPLAY CHAT HISTORY
# -------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if (
            message["role"] == "assistant"
            and message.get("sources")
        ):
            with st.expander("📚 Sources"):
                for source in message["sources"]:
                    st.markdown(
                        f"**{source['source']}**  \n"
                        f"Chunk {source['chunk_index']} · "
                        f"Similarity: {source['score']:.3f}"
                    )


# -------------------------
# USER INPUT
# -------------------------

question = st.chat_input(
    "Ask a question about your documents..."
)


if question:
    # Kullanıcı mesajını hafızaya ekle
    st.session_state.messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    # Kullanıcı mesajını göster
    with st.chat_message("user"):
        st.markdown(question)

    # Asistan cevabı
    with st.chat_message("assistant"):
        with st.spinner(
            "Searching documents and generating an answer..."
        ):
            try:
                answer, sources = (
                    answer_question_with_sources(question)
                )

                st.markdown(answer)

                # Kaynakları ayrı alanda göster
                with st.expander("📚 Sources"):
                    for source in sources:
                        st.markdown(
                            f"**{source['source']}**  \n"
                            f"Chunk {source['chunk_index']} · "
                            f"Similarity: {source['score']:.3f}"
                        )

                # Cevabı ve kaynakları sohbet geçmişine kaydet
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                    }
                )

            except Exception as error:
                st.error(f"Error: {error}")