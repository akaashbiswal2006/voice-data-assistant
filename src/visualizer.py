import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from config.settings import PRIMARY_COLOR, SECONDARY_COLOR, ACCENT_COLOR

# Professional color palette
COLOR_PALETTE = [
    "#2E86AB", "#A23B72", "#F18F01", "#C73E1D",
    "#009688", "#673AB7", "#FF5722", "#795548",
    "#607D8B", "#3F51B5", "#E91E63", "#4CAF50"
]

# Accessible color sequences
SEQUENTIAL_COLORS = "Viridis"
DIVERGING_COLORS = "RdBu"


def create_bar_chart(data: Dict, title: str = "", x_label: str = "", y_label: str = "") -> go.Figure:
    """Create accessible bar chart"""
    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=data.get('x', []),
        y=data.get('y', []),
        marker_color=PRIMARY_COLOR,
        marker_line_color='white',
        marker_line_width=1,
        hovertemplate=f"<b>{x_label}</b>: %{{x}}<br><b>{y_label}</b>: %{{y:,.2f}}<extra></extra>"
    ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color='#333')),
        xaxis_title=x_label,
        yaxis_title=y_label,
        template="plotly_white",
        font=dict(family="Inter, sans-serif", size=12),
        margin=dict(l=60, r=40, t=60, b=60),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter"),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )

    # Accessibility: high contrast option
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)')

    return fig


def create_line_chart(data: Dict, title: str = "", x_label: str = "", y_label: str = "") -> go.Figure:
    """Create accessible line chart"""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=data.get('x', []),
        y=data.get('y', []),
        mode='lines+markers',
        line=dict(color=PRIMARY_COLOR, width=3),
        marker=dict(size=6, color=PRIMARY_COLOR, line=dict(width=2, color='white')),
        hovertemplate=f"<b>{x_label}</b>: %{{x}}<br><b>{y_label}</b>: %{{y:,.2f}}<extra></extra>"
    ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color='#333')),
        xaxis_title=x_label,
        yaxis_title=y_label,
        template="plotly_white",
        font=dict(family="Inter, sans-serif", size=12),
        margin=dict(l=60, r=40, t=60, b=60),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter"),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )

    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)')

    return fig


def create_pie_chart(data: Dict, title: str = "") -> go.Figure:
    """Create accessible pie chart"""
    fig = go.Figure()

    fig.add_trace(go.Pie(
        labels=data.get('labels', []),
        values=data.get('values', []),
        marker=dict(colors=COLOR_PALETTE, line=dict(color='white', width=2)),
        textinfo='label+percent',
        textfont=dict(size=13, color='white'),
        hovertemplate="<b>%{label}</b><br>Value: %{value:,.0f}<br>Percentage: %{percent}<extra></extra>",
        hole=0.3
    ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color='#333')),
        template="plotly_white",
        font=dict(family="Inter, sans-serif", size=12),
        margin=dict(l=40, r=40, t=60, b=40),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter"),
        showlegend=True,
        legend=dict(orientation="v", x=1.05, y=0.5, font=dict(size=11)),
    )

    return fig


def create_scatter_chart(data: Dict, title: str = "", x_label: str = "", y_label: str = "") -> go.Figure:
    """Create accessible scatter plot"""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=data.get('x', []),
        y=data.get('y', []),
        mode='markers',
        marker=dict(
            size=8,
            color=PRIMARY_COLOR,
            opacity=0.7,
            line=dict(width=1, color='white')
        ),
        hovertemplate=f"<b>{x_label}</b>: %{{x:,.2f}}<br><b>{y_label}</b>: %{{y:,.2f}}<extra></extra>"
    ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color='#333')),
        xaxis_title=x_label,
        yaxis_title=y_label,
        template="plotly_white",
        font=dict(family="Inter, sans-serif", size=12),
        margin=dict(l=60, r=40, t=60, b=60),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter"),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )

    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)')

    return fig


def create_histogram(data: Dict, title: str = "", x_label: str = "", y_label: str = "Frequency") -> go.Figure:
    """Create accessible histogram"""
    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=data.get('x', []),
        y=data.get('y', []),
        marker_color=SECONDARY_COLOR,
        marker_line_color='white',
        marker_line_width=1,
        hovertemplate=f"<b>{x_label}</b>: %{{x:,.2f}}<br><b>{y_label}</b>: %{{y:,.0f}}<extra></extra>"
    ))

    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color='#333')),
        xaxis_title=x_label,
        yaxis_title=y_label,
        template="plotly_white",
        font=dict(family="Inter, sans-serif", size=12),
        margin=dict(l=60, r=40, t=60, b=60),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family="Inter"),
        bargap=0.05,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )

    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0,0,0,0.1)')

    return fig


CHART_CREATORS = {
    'bar': create_bar_chart,
    'line': create_line_chart,
    'pie': create_pie_chart,
    'scatter': create_scatter_chart,
    'histogram': create_histogram,
}


def create_chart(chart_type: str, data: Dict, **kwargs) -> go.Figure:
    """Factory function to create charts"""
    creator = CHART_CREATORS.get(chart_type, create_bar_chart)
    return creator(data, **kwargs)


def create_kpi_card(label: str, value: str, delta: str = "", delta_color: str = "normal") -> go.Figure:
    """Create KPI indicator card"""
    fig = go.Figure()

    fig.add_trace(go.Indicator(
        mode="number+delta" if delta else "number",
        value=float(value.replace(',', '').replace('$', '')) if value.replace(',', '').replace('$', '').replace('.',
                                                                                                                '').isdigit() else 0,
        number={'font': {'size': 36, 'color': PRIMARY_COLOR}, 'valueformat': ',.0f'},
        delta={'reference': float(delta.replace(',', '')) if delta else 0, 'relative': True, 'font': {'size': 14}},
        title={'text': label, 'font': {'size': 16, 'color': '#666'}},
        domain={'x': [0, 1], 'y': [0, 1]}
    ))

    fig.update_layout(
        template="plotly_white",
        margin=dict(l=20, r=20, t=40, b=20),
        height=120,
        paper_bgcolor='rgba(0,0,0,0)',
    )

    return fig