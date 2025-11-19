
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Create a dashboard layout reference using plotly shapes and annotations
fig = go.Figure()

# Add invisible trace to set up the coordinate system
fig.add_trace(go.Scatter(x=[0, 10], y=[0, 10], mode='markers', marker=dict(size=0.1, opacity=0), showlegend=False, hoverinfo='skip'))

# Define colors
colors = ['#1FB8CD', '#DB4545', '#2E8B57', '#5D878F', '#D2BA4C']

# Filter Controls at top
fig.add_shape(type="rect", x0=0.2, y0=9.3, x1=9.8, y1=9.8, fillcolor=colors[0], line=dict(color='#13343B', width=2), opacity=0.3)
fig.add_trace(go.Scatter(x=[5], y=[9.55], text=['Filter Controls: Region | Date | Dept'], mode='text', textfont=dict(size=10, color='#13343B'), showlegend=False, hoverinfo='text', hovertext='Interactive filter controls'))

# KPI Cards - Header Section
kpi_y = 8.5
kpi_width = 2
kpi_spacing = 0.3
for i, (label, value) in enumerate([('Coverage %', '85.3%'), ('Investment', '$4.2M'), ('Municipalities', '127'), ('Demand Impact', '+23%')]):
    x0 = 0.5 + i * (kpi_width + kpi_spacing)
    x1 = x0 + kpi_width
    fig.add_shape(type="rect", x0=x0, y0=kpi_y-0.6, x1=x1, y1=kpi_y, fillcolor='#B3E5EC', line=dict(color=colors[0], width=2), opacity=0.8)
    fig.add_trace(go.Scatter(x=[(x0+x1)/2], y=[kpi_y-0.15], text=[label], mode='text', textfont=dict(size=9, color='#13343B'), showlegend=False, hoverinfo='text', hovertext=f'{label}: {value}'))
    fig.add_trace(go.Scatter(x=[(x0+x1)/2], y=[kpi_y-0.45], text=[value], mode='text', textfont=dict(size=12, color='#13343B', family='Arial Black'), showlegend=False, hoverinfo='skip'))

# Dual-Axis Area Chart
fig.add_shape(type="rect", x0=0.5, y0=6.2, x1=9.5, y1=7.6, fillcolor='#FFCDD2', line=dict(color=colors[1], width=2), opacity=0.6)
fig.add_trace(go.Scatter(x=[5], y=[7.3], text=['Dual-Axis Area Chart'], mode='text', textfont=dict(size=11, color='#13343B'), showlegend=False, hoverinfo='text', hovertext='Municipalities Growth & Investment Trend'))
fig.add_trace(go.Scatter(x=[5], y=[6.9], text=['Municipalities & Investment'], mode='text', textfont=dict(size=8, color='#666'), showlegend=False, hoverinfo='skip'))
fig.add_trace(go.Scatter(x=[5], y=[6.5], text=['(Hover for data points)'], mode='text', textfont=dict(size=7, color='#999'), showlegend=False, hoverinfo='skip'))

# Timeline Section
fig.add_shape(type="rect", x0=0.5, y0=5.0, x1=9.5, y1=5.9, fillcolor='#A5D6A7', line=dict(color=colors[2], width=2), opacity=0.6)
fig.add_trace(go.Scatter(x=[5], y=[5.7], text=['Event Timeline'], mode='text', textfont=dict(size=11, color='#13343B'), showlegend=False, hoverinfo='skip'))
# Timeline markers
for i, event in enumerate(['Q1 Launch', 'Q2 Expand', 'Q3 Review', 'Q4 Scale']):
    x_pos = 1.5 + i * 2
    fig.add_trace(go.Scatter(x=[x_pos], y=[5.35], mode='markers', marker=dict(size=12, color=colors[2], line=dict(width=2, color='#13343B')), showlegend=False, hoverinfo='text', hovertext=f'{event} - Event Details'))
    fig.add_trace(go.Scatter(x=[x_pos], y=[5.15], text=[event], mode='text', textfont=dict(size=7, color='#13343B'), showlegend=False, hoverinfo='skip'))

# Regional Impact Map
fig.add_shape(type="rect", x0=0.5, y0=3.2, x1=9.5, y1=4.7, fillcolor='#9FA8B0', line=dict(color=colors[3], width=2), opacity=0.6)
fig.add_trace(go.Scatter(x=[5], y=[4.45], text=['Regional Impact Map'], mode='text', textfont=dict(size=11, color='#13343B'), showlegend=False, hoverinfo='skip'))
# Color-coded pins
pin_colors = ['#DB4545', '#D2BA4C', '#2E8B57']
pin_labels = ['High Impact', 'Med Impact', 'Low Impact']
for i, (pcolor, plabel) in enumerate(zip(pin_colors, pin_labels)):
    x_base = 2 + i * 2
    fig.add_trace(go.Scatter(x=[x_base], y=[3.9], mode='markers', marker=dict(size=15, color=pcolor, symbol='circle', line=dict(width=2, color='#fff')), showlegend=False, hoverinfo='text', hovertext=f'{plabel} - Regional Metrics'))
    fig.add_trace(go.Scatter(x=[x_base], y=[3.6], text=[plabel], mode='text', textfont=dict(size=7, color='#13343B'), showlegend=False, hoverinfo='skip'))

# Bottom Section - Projection Cards
proj_y = 1.8
proj_width = 1.8
for i, (label, value) in enumerate([('30-Day', '+12%'), ('60-Day', '+18%'), ('90-Day', '+25%')]):
    x0 = 0.7 + i * (proj_width + 0.3)
    x1 = x0 + proj_width
    fig.add_shape(type="rect", x0=x0, y0=proj_y-0.6, x1=x1, y1=proj_y, fillcolor='#FFEB8A', line=dict(color=colors[4], width=2), opacity=0.8)
    fig.add_trace(go.Scatter(x=[(x0+x1)/2], y=[proj_y-0.15], text=[label], mode='text', textfont=dict(size=9, color='#13343B'), showlegend=False, hoverinfo='text', hovertext=f'{label} Forecast'))
    fig.add_trace(go.Scatter(x=[(x0+x1)/2], y=[proj_y-0.45], text=[value], mode='text', textfont=dict(size=11, color='#13343B', family='Arial Black'), showlegend=False, hoverinfo='skip'))

# Action Checklist
fig.add_shape(type="rect", x0=6.5, y0=0.5, x1=9.5, y1=2.4, fillcolor='#B3E5EC', line=dict(color=colors[0], width=2), opacity=0.8)
fig.add_trace(go.Scatter(x=[8], y=[2.2], text=['Action Checklist'], mode='text', textfont=dict(size=10, color='#13343B'), showlegend=False, hoverinfo='skip'))
checklist_items = ['Finance: Budget', 'Ops: Resources', 'IT: Systems', 'HR: Training']
for i, item in enumerate(checklist_items):
    y_pos = 1.9 - i * 0.3
    fig.add_trace(go.Scatter(x=[8], y=[y_pos], text=[f'☐ {item}'], mode='text', textfont=dict(size=7, color='#13343B'), showlegend=False, hoverinfo='text', hovertext=f'{item} - Click to toggle'))

# Update layout
fig.update_layout(
    title='Dashboard Layout Reference',
    xaxis=dict(range=[0, 10], showticklabels=False, showgrid=False, zeroline=False),
    yaxis=dict(range=[0, 10], showticklabels=False, showgrid=False, zeroline=False),
    plot_bgcolor='#f8f9fa',
    paper_bgcolor='#ffffff',
    hovermode='closest'
)

fig.update_traces(cliponaxis=False)

# Save the chart
fig.write_image('dashboard_layout.png')
fig.write_image('dashboard_layout.svg', format='svg')
