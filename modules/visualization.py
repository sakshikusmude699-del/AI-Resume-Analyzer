# modules/visualization.py
# Creates all Plotly charts and visual analytics for the dashboard

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


# Shared color palette for consistent theming
COLORS = {
    "primary": "#6C63FF",
    "success": "#00C896",
    "warning": "#FFB700",
    "danger": "#FF6B6B",
    "info": "#4CC9F0",
    "dark": "#1A1A2E",
    "card": "#16213E",
    "text": "#E0E0E0"
}

CATEGORY_COLORS = [
    "#6C63FF", "#4CC9F0", "#00C896", "#FFB700",
    "#FF6B6B", "#F72585", "#7209B7", "#3A0CA3"
]


def create_ats_gauge(score: float) -> go.Figure:
    """
    Create a circular gauge chart for ATS score visualization.
    
    Args:
        score: ATS score 0-100
    Returns:
        Plotly Figure object
    """
    # Determine color based on score range
    if score >= 70:
        color = COLORS["success"]
    elif score >= 40:
        color = COLORS["warning"]
    else:
        color = COLORS["danger"]
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        number={
            "suffix": "/100",
            "font": {"size": 36, "color": color, "family": "Space Grotesk"}
        },
        delta={
            "reference": 70,
            "increasing": {"color": COLORS["success"]},
            "decreasing": {"color": COLORS["danger"]}
        },
        gauge={
            "axis": {
                "range": [0, 100],
                "tickwidth": 1,
                "tickcolor": "#333",
                "tickfont": {"color": "#aaa", "size": 10}
            },
            "bar": {"color": color, "thickness": 0.3},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 40], "color": "rgba(255,107,107,0.15)"},
                {"range": [40, 70], "color": "rgba(255,183,0,0.15)"},
                {"range": [70, 100], "color": "rgba(0,200,150,0.15)"}
            ],
            "threshold": {
                "line": {"color": "#fff", "width": 2},
                "thickness": 0.8,
                "value": score
            }
        },
        title={
            "text": "ATS Compatibility Score",
            "font": {"size": 14, "color": "#aaa", "family": "Space Grotesk"}
        }
    ))
    
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=280,
        margin=dict(t=60, b=20, l=20, r=20),
        font={"family": "Space Grotesk"}
    )
    
    return fig


def create_skill_match_donut(matched_count: int, missing_count: int) -> go.Figure:
    """
    Create a donut chart showing matched vs missing skills distribution.
    
    Args:
        matched_count: Number of skills matched
        missing_count: Number of missing skills
    Returns:
        Plotly Figure object
    """
    labels = ["Matched Skills", "Missing Skills"]
    values = [matched_count, missing_count]
    colors = [COLORS["success"], COLORS["danger"]]
    
    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.6,
        marker=dict(colors=colors, line=dict(color="#0D0D1A", width=2)),
        textinfo="label+percent",
        textfont=dict(size=11, color="#fff"),
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>"
    ))
    
    # Add center annotation
    total = matched_count + missing_count
    match_pct = round((matched_count / total * 100) if total > 0 else 0)
    
    fig.update_layout(
        annotations=[dict(
            text=f"<b>{match_pct}%</b><br>Match",
            x=0.5, y=0.5,
            font=dict(size=18, color=COLORS["success"], family="Space Grotesk"),
            showarrow=False
        )],
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(t=20, b=20, l=20, r=20),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5,
            font=dict(color="#ccc", size=11)
        ),
        font={"family": "Space Grotesk"}
    )
    
    return fig


def create_skills_bar_chart(skill_categories: dict) -> go.Figure:
    """
    Create a horizontal bar chart of skills grouped by category.
    
    Args:
        skill_categories: Dict of {category: count}
    Returns:
        Plotly Figure object
    """
    if not skill_categories:
        # Return empty chart
        fig = go.Figure()
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=300
        )
        return fig
    
    categories = list(skill_categories.keys())
    counts = list(skill_categories.values())
    
    # Sort by count descending
    sorted_pairs = sorted(zip(counts, categories), reverse=True)
    counts, categories = zip(*sorted_pairs) if sorted_pairs else ([], [])
    
    fig = go.Figure(go.Bar(
        y=list(categories),
        x=list(counts),
        orientation='h',
        marker=dict(
            color=CATEGORY_COLORS[:len(categories)],
            line=dict(color="rgba(0,0,0,0)", width=0)
        ),
        text=list(counts),
        textposition='outside',
        textfont=dict(color="#ccc", size=12),
        hovertemplate="<b>%{y}</b><br>Skills: %{x}<extra></extra>"
    ))
    
    fig.update_layout(
        title=dict(
            text="Skills by Category",
            font=dict(size=14, color="#ccc"),
            x=0
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            gridcolor="rgba(255,255,255,0.05)",
            color="#888",
            showgrid=True
        ),
        yaxis=dict(
            color="#ccc",
            showgrid=False
        ),
        height=max(250, len(categories) * 45),
        margin=dict(t=40, b=20, l=20, r=60),
        font={"family": "Space Grotesk"}
    )
    
    return fig


def create_keyword_frequency_chart(word_freq: dict) -> go.Figure:
    """
    Create a bar chart of top keyword frequencies.
    
    Args:
        word_freq: Dict of {word: frequency}
    Returns:
        Plotly Figure object
    """
    if not word_freq:
        fig = go.Figure()
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", height=300)
        return fig
    
    words = list(word_freq.keys())[:15]  # Top 15
    freqs = list(word_freq.values())[:15]
    
    # Color by frequency
    max_freq = max(freqs) if freqs else 1
    colors = [f"rgba(108, 99, 255, {0.4 + 0.6 * (f / max_freq)})" for f in freqs]
    
    fig = go.Figure(go.Bar(
        x=words,
        y=freqs,
        marker=dict(color=colors, line=dict(color="rgba(0,0,0,0)")),
        hovertemplate="<b>%{x}</b><br>Frequency: %{y}<extra></extra>"
    ))
    
    fig.update_layout(
        title=dict(
            text="Top Keywords in Your Resume",
            font=dict(size=14, color="#ccc"),
            x=0
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            color="#888",
            tickangle=-30,
            showgrid=False
        ),
        yaxis=dict(
            color="#888",
            gridcolor="rgba(255,255,255,0.05)"
        ),
        height=300,
        margin=dict(t=40, b=60, l=40, r=20),
        font={"family": "Space Grotesk"}
    )
    
    return fig


def create_score_breakdown_radar(components: dict) -> go.Figure:
    """
    Create a radar chart showing ATS score component breakdown.
    
    Args:
        components: Dict of {component_name: score}
    Returns:
        Plotly Figure object
    """
    # Extract clean labels and values
    labels = []
    values = []
    for label, val in components.items():
        # Remove percentage info from label for cleaner display
        clean_label = label.split(' (')[0]
        labels.append(clean_label)
        # Scale back to 0-100: each component is already the weighted value
        # Reverse the weighting to show 0-100 scale
        weight_map = {
            "Skills Match": 0.40,
            "Keyword Density": 0.20,
            "Experience": 0.20,
            "Projects": 0.10,
            "Education": 0.10
        }
        weight = weight_map.get(clean_label, 0.20)
        values.append(round(val / weight if weight > 0 else 0, 1))
    
    # Close the radar polygon
    labels_closed = labels + [labels[0]]
    values_closed = values + [values[0]]
    
    fig = go.Figure(go.Scatterpolar(
        r=values_closed,
        theta=labels_closed,
        fill='toself',
        fillcolor='rgba(108, 99, 255, 0.2)',
        line=dict(color=COLORS["primary"], width=2),
        marker=dict(color=COLORS["primary"], size=6),
        hovertemplate="<b>%{theta}</b><br>Score: %{r}/100<extra></extra>"
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(color="#888", size=9),
                gridcolor="rgba(255,255,255,0.1)",
                linecolor="rgba(255,255,255,0.1)"
            ),
            angularaxis=dict(
                tickfont=dict(color="#ccc", size=11),
                gridcolor="rgba(255,255,255,0.1)",
                linecolor="rgba(255,255,255,0.1)"
            ),
            bgcolor="rgba(0,0,0,0)"
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        height=320,
        margin=dict(t=30, b=30, l=40, r=40),
        font={"family": "Space Grotesk"}
    )
    
    return fig
