# Healthcare Information Assistant

A professional AI-powered healthcare chatbot built with Streamlit, LangChain, and advanced RAG (Retrieval Augmented Generation) capabilities. This application provides accurate medical information from verified sources with tool calling for practical healthcare tasks.

## 🌟 Features

- **Advanced RAG Implementation**: Query translation, structured retrieval, and semantic search
- **Tool Calling**: 4 specialized medical tools (symptom checker, medication info, BMI calculator, appointment scheduler)
- **Domain Specialization**: Focused on healthcare with verified medical knowledge base
- **Jinja2 Templates**: Professional prompt engineering with templating
- **Security**: Input validation, rate limiting, and API key management
- **User-Friendly UI**: Intuitive Streamlit interface with source citations

## 📋 Prerequisites

- Python 3.9 or higher
- OpenAI API key
- Basic understanding of virtual environments

## 🚀 Installation

1. **Clone the repository**
```bash
git clone <your-repository-url>
cd healthcare-rag-chatbot
```

2. **Create a virtual environment**
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-...
```

5. **Initialize the vector database**
```bash
python -c "from src.rag.document_loader import DocumentLoader; DocumentLoader().load_and_index_documents()"
```

## 🎯 Usage

Run the Streamlit application:
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 🛠️ Available Tools

1. **Symptom Checker**: Analyzes symptoms and provides potential conditions
2. **Medication Information**: Provides detailed drug information and interactions
3. **BMI Calculator**: Calculates Body Mass Index and health recommendations
4. **Appointment Scheduler**: Helps schedule and manage medical appointments

## 🏗️ Project Structure

```
healthcare-rag-chatbot/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Dependencies
├── config/                         # Configuration
├── data/                          # Knowledge base and vector store
├── src/
│   ├── rag/                       # RAG implementation
│   ├── tools/                     # Medical tools
│   ├── prompts/                   # Jinja2 templates
│   ├── utils/                     # Utilities
│   └── llm/                       # LangChain integration
└── tests/                         # Unit tests
```

## 🔒 Security Features

- Input validation and sanitization
- Rate limiting (10 requests/minute, 100/hour)
- API key management
- Error handling and logging
- Medical disclaimer on all responses

## 📊 Technical Details

- **Framework**: Streamlit
- **LLM Integration**: LangChain with OpenAI
- **Vector Database**: FAISS
- **Embeddings**: OpenAI text-embedding-3-small
- **Prompt Templates**: Jinja2
- **Model**: GPT-4-turbo-preview

## 🎓 Learning Outcomes

This project demonstrates:
- Advanced RAG implementation
- Tool calling with LangChain
- Domain-specific chatbot development
- Production-ready code organization
- Security best practices

## ⚠️ Disclaimer

This chatbot is for informational purposes only and does not replace professional medical advice. Always consult with qualified healthcare providers for medical decisions.

## 📝 License

This project is created for educational purposes as part of a programming sprint.

## 👨‍💻 Author

Created as part of the "Building Applications with LangChain, RAGs, and Streamlit" sprint project.