
import plotly.graph_objects as go

# Data for the 7 stages
stages = [
    {"stage": 1, "name": "KPI Summary", "time": "5 sec", "focus": "Quick metrics", "color": "#A5D6A7"},
    {"stage": 2, "name": "Trend Chart", "time": "10 sec", "focus": "Growth patterns", "color": "#A5D6A7"},
    {"stage": 3, "name": "Events", "time": "15 sec", "focus": "Demand drivers", "color": "#FFEB8A"},
    {"stage": 4, "name": "Regional Impact", "time": "20 sec", "focus": "Geography", "color": "#FFEB8A"},
    {"stage": 5, "name": "Projections", "time": "25 sec", "focus": "Future outlook", "color": "#B3E5EC"},
    {"stage": 6, "name": "Actions", "time": "30 sec", "focus": "Execution", "color": "#FFCDD2"},
    {"stage": 7, "name": "Sales Play", "time": "40 sec", "focus": "Revenue", "color": "#A5D6A7"}
]

fig = go.Figure()

# Create a vertical flow diagram
y_spacing = 1
x_center = 0.5

for i, stage in enumerate(stages):
    y_pos = 7 - i  # Reverse order to start from top
    
    # Add box for each stage
    fig.add_shape(
        type="rect",
        x0=x_center - 0.35, y0=y_pos - 0.35,
        x1=x_center + 0.35, y1=y_pos + 0.35,
        fillcolor=stage["color"],
        line=dict(color="#333333", width=2),
    )
    
    # Add stage text
    fig.add_annotation(
        x=x_center, y=y_pos + 0.15,
        text=f"<b>{stage['name']}</b>",
        showarrow=False,
        font=dict(size=14, color="#000000"),
        xanchor="center",
        yanchor="middle"
    )
    
    # Add time
    fig.add_annotation(
        x=x_center, y=y_pos,
        text=stage["time"],
        showarrow=False,
        font=dict(size=12, color="#000000"),
        xanchor="center",
        yanchor="middle"
    )
    
    # Add focus
    fig.add_annotation(
        x=x_center, y=y_pos - 0.15,
        text=stage["focus"],
        showarrow=False,
        font=dict(size=11, color="#333333"),
        xanchor="center",
        yanchor="middle"
    )
    
    # Add arrow to next stage (except for last stage)
    if i < len(stages) - 1:
        fig.add_annotation(
            x=x_center, y=y_pos - 0.5,
            ax=x_center, ay=y_pos - 0.35,
            xref="x", yref="y",
            axref="x", ayref="y",
            showarrow=True,
            arrowhead=2,
            arrowsize=1.5,
            arrowwidth=3,
            arrowcolor="#333333"
        )

# Update layout
fig.update_layout(
    title="5G Dashboard Journey",
    xaxis=dict(
        showgrid=False,
        showticklabels=False,
        zeroline=False,
        range=[0, 1]
    ),
    yaxis=dict(
        showgrid=False,
        showticklabels=False,
        zeroline=False,
        range=[0, 8]
    ),
    plot_bgcolor="white",
    showlegend=False
)

# Save the figure
fig.write_image("dashboard_journey.png")
fig.write_image("dashboard_journey.svg", format="svg")
