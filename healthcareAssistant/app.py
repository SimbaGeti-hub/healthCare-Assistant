"""
Main Streamlit Application for Healthcare Information Assistant
Professional medical chatbot with RAG and tool calling.
"""

import streamlit as st
import sys
import time
import json
import csv
from pathlib import Path
from io import StringIO, BytesIO
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config.settings import (
    APP_TITLE,
    APP_ICON,
    PAGE_TITLE,
    MEDICAL_DISCLAIMER,
    MAX_CONVERSATION_HISTORY,
    validate_config
)
from src.llm.chain import HealthcareLLMChain
from src.utils.logger import logger
from src.utils.validators import validate_input
from src.utils.rate_limiter import rate_limiter


# Page configuration
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "selected_model" not in st.session_state:
        from config.settings import DEFAULT_MODEL
        st.session_state.selected_model = DEFAULT_MODEL
    
    if "llm_chain" not in st.session_state:
        try:
            validate_config()
            st.session_state.llm_chain = HealthcareLLMChain()
            logger.info("LLM Chain initialized in session state")
        except Exception as e:
            st.error(f"Failed to initialize application: {str(e)}")
            st.stop()
    
    if "show_sources" not in st.session_state:
        st.session_state.show_sources = True
    
    if "request_count" not in st.session_state:
        st.session_state.request_count = 0


def display_sidebar():
    """Display sidebar with app information and controls."""
    with st.sidebar:
        st.title(f"{APP_ICON} Healthcare Assistant")
        
        st.markdown("---")
        
        # MODEL SELECTION
        st.subheader("🤖 AI Model")
        from config.settings import AVAILABLE_MODELS
        
        selected = st.selectbox(
            "Choose AI Model",
            options=list(AVAILABLE_MODELS.keys()),
            index=list(AVAILABLE_MODELS.keys()).index(st.session_state.selected_model),
            help="Select which AI model to use for responses"
        )
        
        if selected != st.session_state.selected_model:
            st.session_state.selected_model = selected
            st.session_state.llm_chain.llm.model_name = AVAILABLE_MODELS[selected]
            st.success(f"✅ Switched to {selected}")
        
        st.markdown("---")
        
        # About section
        st.subheader("📋 About")
        st.write("""
        This AI-powered healthcare assistant provides accurate medical information 
        using advanced RAG technology and specialized medical tools.
        """)
        
        st.markdown("---")
        
        # Features
        st.subheader("✨ Features")
        st.write("""
        - 🔍 Medical knowledge retrieval
        - 🩺 Symptom analysis
        - 💊 Medication information
        - 📊 BMI calculator
        - 📅 Appointment scheduling
        - ⚡ Smart caching
        - 💰 Cost tracking
        """)
        
        st.markdown("---")
        
        # Settings
        st.subheader("⚙️ Settings")
        st.session_state.show_sources = st.checkbox(
            "Show information sources",
            value=st.session_state.show_sources
        )
        
        st.markdown("---")
        
        # Usage stats
        st.subheader("📊 Usage Stats")
        stats = rate_limiter.get_stats()
        st.metric("Requests this minute", f"{stats['requests_this_minute']}/{stats['max_per_minute']}")
        st.metric("Requests this hour", f"{stats['requests_this_hour']}/{stats['max_per_hour']}")
        st.metric("Total messages", len(st.session_state.messages))
        
        st.markdown("---")
        
        # TOKEN & COST STATS
        st.subheader("💰 Session Costs")
        try:
            from src.utils.token_counter import token_counter
            
            stats = token_counter.get_session_stats()
            
            st.metric("Total Queries", stats['total_queries'])
            st.metric("Total Tokens", f"{stats['total_tokens']:,}")
            st.metric("Session Cost", f"${stats['total_cost']:.4f}")
            
            if stats['avg_cost_per_query'] > 0:
                st.metric("Avg/Query", f"${stats['avg_cost_per_query']:.4f}")
            
            if st.button("🔄 Reset Token Stats", use_container_width=True, key="reset_tokens"):
                token_counter.reset_session()
                st.success("✅ Stats reset!")
        except:
            st.info("Token tracking unavailable")
        
        st.markdown("---")
        
        # CACHE STATS
        st.subheader("⚡ Cache Performance")
        try:
            from src.utils.cache_manager import cache_manager
            
            stats = cache_manager.get_stats()
            
            st.metric("Hit Rate", f"{stats['hit_rate']:.1f}%")
            st.metric("Saved $", f"${stats['total_saved_cost']:.4f}")
            
            col1, col2 = st.columns(2)
            col1.metric("Hits", stats['hits'])
            col2.metric("Misses", stats['misses'])
            
            if st.button("🗑️ Clear Cache", use_container_width=True, key="clear_cache"):
                cache_manager.clear_cache()
                cache_manager.clear_stats()
                st.success("✅ Cache cleared!")
        except:
            st.info("Cache unavailable")
        
        st.markdown("---")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        st.markdown("---")
        
        # Disclaimer
        st.caption(MEDICAL_DISCLAIMER)


def generate_pdf_report(messages):
    """Generate PDF report from messages."""
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f77b4'),
        spaceAfter=30
    )
    story.append(Paragraph("Healthcare Chat History", title_style))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    story.append(Spacer(1, 0.3*inch))
    
    # Disclaimer
    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.red,
        spaceAfter=20
    )
    story.append(Paragraph(
        "<b>MEDICAL DISCLAIMER:</b> Educational purposes only.",
        disclaimer_style
    ))
    story.append(Spacer(1, 0.3*inch))
    
    # Messages
    for msg in messages:
        role_style = ParagraphStyle(
            'Role',
            parent=styles['Heading2'],
            fontSize=12,
            textColor=colors.HexColor('#2ca02c') if msg['role'] == 'user' else colors.HexColor('#1f77b4')
        )
        story.append(Paragraph(f"{msg['role'].upper()}:", role_style))
        
        content = msg['content'].replace('<', '&lt;').replace('>', '&gt;').replace('\n', '<br/>')
        story.append(Paragraph(content, styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
    
    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    return pdf_bytes


def display_chat_messages():
    """Display chat message history."""
    for idx, message in enumerate(st.session_state.messages):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # EXPORT BUTTONS FOR ASSISTANT RESPONSES
            if message["role"] == "assistant":
                with st.expander("📥 Export this response"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        single_export = {
                            "timestamp": datetime.now().isoformat(),
                            "query": st.session_state.messages[idx-1]["content"] if idx > 0 else "",
                            "response": message["content"],
                            "sources": message.get("sources", [])
                        }
                        
                        st.download_button(
                            label="📄 Download JSON",
                            data=json.dumps(single_export, indent=2),
                            file_name=f"response_{idx}.json",
                            mime="application/json",
                            key=f"json_{idx}",
                            use_container_width=True
                        )
                    
                    with col2:
                        output = StringIO()
                        writer = csv.writer(output)
                        writer.writerow(["Role", "Content"])
                        if idx > 0:
                            writer.writerow(["user", st.session_state.messages[idx-1]["content"][:500]])
                        writer.writerow(["assistant", message["content"][:500]])
                        
                        st.download_button(
                            label="📊 Download CSV",
                            data=output.getvalue(),
                            file_name=f"response_{idx}.csv",
                            mime="text/csv",
                            key=f"csv_{idx}",
                            use_container_width=True
                        )
                    
                    with col3:
                        try:
                            messages_to_export = []
                            if idx > 0:
                                messages_to_export.append(st.session_state.messages[idx-1])
                            messages_to_export.append(message)
                            
                            pdf_bytes = generate_pdf_report(messages_to_export)
                            
                            st.download_button(
                                label="📕 Download PDF",
                                data=pdf_bytes,
                                file_name=f"response_{idx}.pdf",
                                mime="application/pdf",
                                key=f"pdf_{idx}",
                                use_container_width=True
                            )
                        except:
                            st.button("📕 Download PDF", disabled=True, use_container_width=True)
            
            # Display sources
            if (message["role"] == "assistant" and 
                "sources" in message and 
                st.session_state.show_sources and 
                message["sources"]):
                
                with st.expander("📚 View Sources"):
                    for source in message["sources"]:
                        st.markdown(f"**Source {source['index']}:** {source['source']}")
                        st.text(source['content'])
                        st.markdown("---")


def display_export_section():
    """Display export section."""
    if not st.session_state.messages:
        return
    
    st.markdown("---")
    
    with st.expander("📥 Export Full Conversation", expanded=False):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            export_data = {
                "export_date": datetime.now().isoformat(),
                "conversation_length": len(st.session_state.messages),
                "messages": st.session_state.messages
            }
            
            st.download_button(
                label="📄 Download JSON",
                data=json.dumps(export_data, indent=2),
                file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True,
                key="full_json"
            )
        
        with col2:
            output = StringIO()
            writer = csv.writer(output)
            writer.writerow(["Timestamp", "Role", "Message"])
            
            for msg in st.session_state.messages:
                writer.writerow([
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    msg["role"],
                    msg["content"][:500]
                ])
            
            st.download_button(
                label="📊 Download CSV",
                data=output.getvalue(),
                file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True,
                key="full_csv"
            )
        
        with col3:
            try:
                pdf_bytes = generate_pdf_report(st.session_state.messages)
                
                st.download_button(
                    label="📕 Download PDF",
                    data=pdf_bytes,
                    file_name=f"chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    key="full_pdf"
                )
            except:
                st.button("📕 Download PDF", disabled=True, use_container_width=True)


def process_user_input(prompt: str):
    """Process user input and generate response."""
    is_valid, error_msg = validate_input(prompt, "query")
    if not is_valid:
        st.error(f"❌ {error_msg}")
        return
    
    can_proceed, limit_msg = rate_limiter.can_proceed()
    if not can_proceed:
        st.warning(f"⚠️ {limit_msg}")
        return
    
    rate_limiter.add_request()
    st.session_state.request_count += 1
    
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    chat_history = st.session_state.messages[-MAX_CONVERSATION_HISTORY:]
    
    try:
        start_time = time.time()
        
        result = st.session_state.llm_chain.get_response(
            query=prompt,
            chat_history=chat_history
        )
        
        response_time = time.time() - start_time
        response_text = result["response"]
        sources = result.get("sources", [])
        tool_used = result.get("tool_used")
        cached = result.get("cached", False)
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": response_text,
            "sources": sources,
            "tool_used": tool_used,
            "cached": cached
        })
        
        # Log token usage
        try:
            from src.utils.token_counter import token_counter
            
            context = ""
            if sources:
                context = "\n".join([doc.get('content', '') for doc in sources[:3]])
            
            token_counter.log_query(
                query=prompt,
                response=response_text,
                model=st.session_state.llm_chain.llm.model_name,
                context=context
            )
        except:
            pass
        
        logger.info(f"Response generated for: {prompt[:50]}...")
        
        # Log to analytics
        try:
            from src.utils.analytics import analytics
            analytics.log_interaction(prompt, response_time, tool_used)
        except:
            pass
        
        st.rerun()
        
    except Exception as e:
        error_message = f"I apologize, but I encountered an error: {str(e)}"
        st.error(error_message)
        logger.error(f"Error: {str(e)}", exc_info=True)


def display_tool_visualizations(tool_used):
    """Display visualizations for tool results."""
    try:
        # BMI Visualizations
        if tool_used == "bmi_calculator":
            with st.expander("📊 BMI Visualization", expanded=True):
                from src.utils.tool_visualizer import create_bmi_gauge, create_bmi_range_chart
                from src.tools.bmi_calculator import bmi_calculator
                
                if hasattr(bmi_calculator, 'last_calculation'):
                    data = bmi_calculator.last_calculation
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        gauge = create_bmi_gauge(data['bmi'], data['category'])
                        st.plotly_chart(gauge, use_container_width=True)
                    
                    with col2:
                        range_chart = create_bmi_range_chart(
                            data['weight'], data['height'],
                            data['healthy_min'], data['healthy_max']
                        )
                        st.plotly_chart(range_chart, use_container_width=True)
        
        # Symptom Visualizations
        elif tool_used == "symptom_checker":
            with st.expander("📊 Urgency Level", expanded=True):
                from src.utils.tool_visualizer import create_urgency_gauge
                from src.tools.symptom_checker import symptom_checker
                
                if hasattr(symptom_checker, 'last_analysis'):
                    urgency = symptom_checker.last_analysis.get('urgency', 'moderate')
                    gauge = create_urgency_gauge(urgency)
                    st.plotly_chart(gauge, use_container_width=True)
    except Exception as e:
        st.caption(f"Visualization unavailable: {e}")


def display_welcome_message():
    """Display welcome message."""
    st.markdown(f"""
    # {APP_ICON} Welcome to Healthcare Information Assistant!
    
    I'm here to help you with:
    - 🩺 General health questions
    - 💊 Medication information
    - 📊 Health calculations (BMI, etc.)
    - 📅 Appointment scheduling guidance
    - 🔍 Symptom information
    
    **Try asking:**
    - "What are the symptoms of diabetes?"
    - "Tell me about ibuprofen"
    - "Calculate my BMI: I weigh 70kg and I'm 175cm tall"
    - "I have a fever and cough, what could it be?"
    
    {MEDICAL_DISCLAIMER}
    """)


def display_analytics_dashboard():
    """Display analytics dashboard."""
    st.title("📊 Analytics Dashboard")
    
    try:
        from src.utils.analytics import analytics
        
        stats = analytics.get_stats_summary()
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Queries", stats['total_queries'])
        col2.metric("Avg Response Time", f"{stats['avg_response_time']:.2f}s")
        col3.metric("Tools Used", stats['total_tools_used'])
        col4.metric("Most Used Tool", stats['most_used_tool'])
        
        st.markdown("---")
        
        col_left, col_right = st.columns(2)
        
        with col_left:
            tool_chart = analytics.get_tool_usage_chart()
            if tool_chart:
                st.plotly_chart(tool_chart, use_container_width=True)
            else:
                st.info("No tool usage data yet")
        
        with col_right:
            time_chart = analytics.get_response_time_chart()
            if time_chart:
                st.plotly_chart(time_chart, use_container_width=True)
            else:
                st.info("No response time data yet")
        
        usage_chart = analytics.get_usage_over_time()
        if usage_chart:
            st.plotly_chart(usage_chart, use_container_width=True)
            
    except ImportError:
        st.error("Analytics module not available")


def main():
    """Main application function."""
    initialize_session_state()
    display_sidebar()
    
    tab1, tab2 = st.tabs(["💬 Chat", "📊 Analytics"])
    
    with tab1:
        st.title(f"{APP_ICON} {APP_TITLE}")
        
        if not st.session_state.messages:
            display_welcome_message()
        else:
            # Display messages
            for idx, message in enumerate(st.session_state.messages):
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
                    
                    # Show cost/cache info for assistant
                    if message["role"] == "assistant":
                        if message.get("cached"):
                            st.caption("⚡ Retrieved from cache (instant, $0.00)")
                        
                        # Show visualizations if tool was used
                        if message.get("tool_used"):
                            display_tool_visualizations(message["tool_used"])
                        
                        # Export buttons
                        with st.expander("📥 Export this response"):
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                single_export = {
                                    "timestamp": datetime.now().isoformat(),
                                    "query": st.session_state.messages[idx-1]["content"] if idx > 0 else "",
                                    "response": message["content"],
                                    "sources": message.get("sources", [])
                                }
                                
                                st.download_button(
                                    label="📄 JSON",
                                    data=json.dumps(single_export, indent=2),
                                    file_name=f"response_{idx}.json",
                                    mime="application/json",
                                    key=f"json_{idx}",
                                    use_container_width=True
                                )
                            
                            with col2:
                                output = StringIO()
                                writer = csv.writer(output)
                                writer.writerow(["Role", "Content"])
                                if idx > 0:
                                    writer.writerow(["user", st.session_state.messages[idx-1]["content"][:500]])
                                writer.writerow(["assistant", message["content"][:500]])
                                
                                st.download_button(
                                    label="📊 CSV",
                                    data=output.getvalue(),
                                    file_name=f"response_{idx}.csv",
                                    mime="text/csv",
                                    key=f"csv_{idx}",
                                    use_container_width=True
                                )
                            
                            with col3:
                                try:
                                    messages_to_export = []
                                    if idx > 0:
                                        messages_to_export.append(st.session_state.messages[idx-1])
                                    messages_to_export.append(message)
                                    
                                    pdf_bytes = generate_pdf_report(messages_to_export)
                                    
                                    st.download_button(
                                        label="📕 PDF",
                                        data=pdf_bytes,
                                        file_name=f"response_{idx}.pdf",
                                        mime="application/pdf",
                                        key=f"pdf_{idx}",
                                        use_container_width=True
                                    )
                                except:
                                    pass
                        
                        # Display sources
                        if (message.get("sources") and 
                            st.session_state.show_sources):
                            with st.expander("📚 View Sources"):
                                for source in message["sources"]:
                                    st.markdown(f"**Source {source['index']}:** {source['source']}")
                                    st.text(source['content'])
                                    st.markdown("---")
        
        display_export_section()
        
        # CHAT INPUT
        if prompt := st.chat_input("Ask me anything about health and medicine..."):
            process_user_input(prompt)
    
    with tab2:
        display_analytics_dashboard()


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        logger.error(f"Error: {str(e)}", exc_info=True)