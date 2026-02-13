"""
Tool Result Visualizations
Creates charts for tool outputs.
"""

import plotly.graph_objects as go


def create_bmi_gauge(bmi: float, category: str) -> go.Figure:
    """Create BMI gauge chart."""
    color_map = {
        "Underweight": "lightblue",
        "Normal Weight": "lightgreen",
        "Overweight": "yellow",
        "Obesity Class I": "orange",
        "Obesity Class II": "darkorange",
        "Obesity Class III": "red"
    }
    
    color = color_map.get(category, "gray")
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=bmi,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Your BMI", 'font': {'size': 24}},
        gauge={
            'axis': {'range': [None, 45]},
            'bar': {'color': color},
            'steps': [
                {'range': [0, 18.5], 'color': 'lightblue'},
                {'range': [18.5, 25], 'color': 'lightgreen'},
                {'range': [25, 30], 'color': 'yellow'},
                {'range': [30, 35], 'color': 'orange'},
                {'range': [35, 40], 'color': 'darkorange'},
                {'range': [40, 45], 'color': 'red'}
            ]
        }
    ))
    
    fig.update_layout(height=400)
    return fig


def create_bmi_range_chart(current: float, height: float, 
                           healthy_min: float, healthy_max: float) -> go.Figure:
    """Create weight range chart."""
    fig = go.Figure()
    
    # Healthy range bar
    fig.add_trace(go.Bar(
        name='Healthy Range',
        x=['Weight'],
        y=[healthy_max - healthy_min],
        base=[healthy_min],
        marker_color='lightgreen',
        text=[f'{healthy_min:.1f}-{healthy_max:.1f} kg'],
        textposition='inside',
        width=0.4
    ))
    
    # Current weight marker
    fig.add_trace(go.Scatter(
        name='Your Weight',
        x=['Weight'],
        y=[current],
        mode='markers+text',
        marker=dict(size=20, color='red', symbol='diamond'),
        text=[f'{current:.1f} kg'],
        textposition='top center'
    ))
    
    fig.update_layout(
        title=f"Weight Analysis (Height: {height}cm)",
        yaxis_title="Weight (kg)",
        height=400,
        showlegend=True
    )
    
    return fig


def create_urgency_gauge(urgency: str) -> go.Figure:
    """Create urgency indicator."""
    urgency_map = {
        "low": {"value": 2, "color": "green"},
        "moderate": {"value": 5, "color": "yellow"},
        "high": {"value": 8, "color": "orange"},
        "emergency": {"value": 10, "color": "red"}
    }
    
    data = urgency_map.get(urgency.lower(), urgency_map["moderate"])
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=data["value"],
        title={'text': f"Urgency: {urgency.upper()}"},
        gauge={
            'axis': {'range': [0, 10]},
            'bar': {'color': data["color"]},
            'steps': [
                {'range': [0, 3], 'color': "lightgreen"},
                {'range': [3, 6], 'color': "lightyellow"},
                {'range': [6, 8], 'color': "orange"},
                {'range': [8, 10], 'color': "red"}
            ]
        }
    ))
    
    fig.update_layout(height=300)
    return fig