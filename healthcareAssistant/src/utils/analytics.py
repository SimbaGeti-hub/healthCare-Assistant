"""
Analytics and Monitoring Dashboard
Tracks usage, performance, and user interactions.
"""

import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List


class AnalyticsDashboard:
    """Analytics tracking for the healthcare chatbot."""
    
    def __init__(self):
        """Initialize analytics tracker."""
        self.sessions = []
        self.tool_usage = defaultdict(int)
        self.query_types = defaultdict(int)
        self.response_times = []
        
    def log_interaction(self, query: str, response_time: float, tool_used: str = None):
        """Log a user interaction."""
        self.sessions.append({
            "timestamp": datetime.now(),
            "query_length": len(query),
            "response_time": response_time,
            "tool_used": tool_used
        })
        
        if tool_used:
            self.tool_usage[tool_used] += 1
        
        self.response_times.append(response_time)
    
    def get_tool_usage_chart(self) -> go.Figure:
        """Create tool usage pie chart."""
        if not self.tool_usage:
            return None
        
        fig = go.Figure(data=[go.Pie(
            labels=list(self.tool_usage.keys()),
            values=list(self.tool_usage.values()),
            hole=.3
        )])
        
        fig.update_layout(
            title="Tool Usage Distribution",
            height=400
        )
        
        return fig
    
    def get_response_time_chart(self) -> go.Figure:
        """Create response time histogram."""
        if not self.response_times:
            return None
        
        fig = go.Figure(data=[go.Histogram(
            x=self.response_times,
            nbinsx=20,
            marker_color='lightblue'
        )])
        
        fig.update_layout(
            title="Response Time Distribution",
            xaxis_title="Response Time (seconds)",
            yaxis_title="Frequency",
            height=400
        )
        
        return fig
    
    def get_usage_over_time(self) -> go.Figure:
        """Create usage over time line chart."""
        if not self.sessions:
            return None
        
        # Group by hour
        hourly_counts = defaultdict(int)
        for session in self.sessions:
            hour = session['timestamp'].replace(minute=0, second=0, microsecond=0)
            hourly_counts[hour] += 1
        
        times = sorted(hourly_counts.keys())
        counts = [hourly_counts[t] for t in times]
        
        fig = go.Figure(data=[go.Scatter(
            x=times,
            y=counts,
            mode='lines+markers',
            marker=dict(size=8, color='lightcoral'),
            line=dict(width=2, color='lightcoral')
        )])
        
        fig.update_layout(
            title="Usage Over Time",
            xaxis_title="Time",
            yaxis_title="Number of Queries",
            height=400
        )
        
        return fig
    
    def get_stats_summary(self) -> Dict:
        """Get summary statistics."""
        if not self.sessions:
            return {
                "total_queries": 0,
                "avg_response_time": 0,
                "total_tools_used": 0,
                "most_used_tool": "None"
            }
        
        return {
            "total_queries": len(self.sessions),
            "avg_response_time": sum(self.response_times) / len(self.response_times) if self.response_times else 0,
            "total_tools_used": sum(self.tool_usage.values()),
            "most_used_tool": max(self.tool_usage.items(), key=lambda x: x[1])[0] if self.tool_usage else "None"
        }


# Global analytics instance
analytics = AnalyticsDashboard()