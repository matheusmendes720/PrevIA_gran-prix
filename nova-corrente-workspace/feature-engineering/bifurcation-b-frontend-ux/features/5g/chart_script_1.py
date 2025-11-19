
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Data
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
municipalities = [600, 620, 645, 670, 695, 720, 750, 780, 810, 850, 880, 900]
investment = [150, 165, 180, 195, 210, 230, 260, 290, 320, 350, 380, 420]

# Event data
event_month = "Oct"
event_idx = months.index(event_month)

# Create figure with secondary y-axis
fig = make_subplots(specs=[[{"secondary_y": True}]])

# Add area trace for municipalities (teal) on primary y-axis
fig.add_trace(
    go.Scatter(
        x=months,
        y=municipalities,
        name='Municipalities',
        fill='tozeroy',
        line=dict(color='#1FB8CD', width=2),
        fillcolor='rgba(31, 184, 205, 0.3)',
        mode='lines',
        hovertemplate='<b>%{x}</b><br>Municipalities: %{y}<extra></extra>'
    ),
    secondary_y=False
)

# Add line trace for investment (orange) on secondary y-axis
fig.add_trace(
    go.Scatter(
        x=months,
        y=investment,
        name='Investment',
        line=dict(color='#964325', width=3),
        mode='lines+markers',
        marker=dict(size=6),
        hovertemplate='<b>%{x}</b><br>Investment: %{y}m<extra></extra>'
    ),
    secondary_y=True
)

# Add event marker for Oct 15 (Salvador Phase 2)
fig.add_trace(
    go.Scatter(
        x=[event_month],
        y=[investment[event_idx]],
        mode='markers',
        marker=dict(size=14, color='#DB4545', symbol='diamond', line=dict(width=2, color='white')),
        name='Event',
        hovertemplate='<b>15/10/2024</b><br>Salvador Phase 2<br>Investment: ' + str(investment[event_idx]) + 'm<br>Municipalities: ' + str(municipalities[event_idx]) + '<extra></extra>',
        showlegend=False
    ),
    secondary_y=True
)

# Update layout
fig.update_layout(
    title='Coverage Growth Trend',
    showlegend=True,
    legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='center', x=0.5),
    hovermode='closest',
    xaxis=dict(showgrid=True, title='Month'),
)

# Update y-axes
fig.update_yaxes(title_text="Municipalities", secondary_y=False, showgrid=True)
fig.update_yaxes(title_text="Investment (m)", secondary_y=True, showgrid=False)

fig.update_traces(cliponaxis=False)

# Save as PNG and SVG
fig.write_image('chart.png')
fig.write_image('chart.svg', format='svg')
