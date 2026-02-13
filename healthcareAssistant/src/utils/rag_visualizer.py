"""
RAG Process Visualizer
Visualizes the retrieval augmented generation process.
"""

import plotly.graph_objects as go
from typing import List, Dict


def create_rag_visualization(query: str, retrieved_docs: List[Dict], response: str) -> go.Figure:
    """
    Create a visualization of the RAG process.
    
    Args:
        query: User query
        retrieved_docs: List of retrieved documents
        response: Generated response
        
    Returns:
        Plotly figure
    """
    # Create stages
    stages = [
        "User Query",
        "Query Embedding",
        "Vector Search",
        f"Retrieved {len(retrieved_docs)} Documents",
        "Context Injection",
        "LLM Generation",
        "Response"
    ]
    
    # Create values for visualization
    values = [100, 95, 90, 85, 80, 75, 100]
    
    # Create colors
    colors = ['lightblue', 'lightgreen', 'lightcoral', 'lightyellow', 'lightpink', 'lightcyan', 'lightgreen']
    
    # Create figure
    fig = go.Figure()
    
    # Add funnel chart
    fig.add_trace(go.Funnel(
        name='RAG Process',
        y=stages,
        x=values,
        textinfo="label",
        marker=dict(color=colors),
        connector=dict(line=dict(color="royalblue", width=3))
    ))
    
    fig.update_layout(
        title="RAG Process Flow",
        height=500,
        showlegend=False
    )
    
    return fig


def create_similarity_chart(docs_with_scores: List[tuple]) -> go.Figure:
    """
    Create a bar chart showing document similarity scores.
    
    Args:
        docs_with_scores: List of (document, score) tuples
        
    Returns:
        Plotly figure
    """
    if not docs_with_scores:
        return None
    
    doc_names = [f"Doc {i+1}" for i in range(len(docs_with_scores))]
    scores = [1 / (1 + score) for _, score in docs_with_scores]  # Convert distance to similarity
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=doc_names,
        y=scores,
        marker_color='lightblue',
        text=[f"{score:.3f}" for score in scores],
        textposition='auto',
    ))
    
    fig.update_layout(
        title="Document Similarity Scores",
        xaxis_title="Retrieved Documents",
        yaxis_title="Similarity Score",
        height=400,
        showlegend=False
    )
    
    return fig