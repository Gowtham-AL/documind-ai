# DocuMind AI
Chat with PDF, DOCX, TXT and Markdown files.

## Run
1. Install Ollama from https://ollama.com and open it.
2. In a terminal:

       ollama pull llama3.2
       pip install -r requirements.txt
       streamlit run app.py

To use another model, set DOCUMIND_MODEL.

## Notes
- Search is keyword-based (BM25), so no embedding service is needed.
- Scanned PDFs need OCR first.
- Answers are generated on your computer by Ollama.
