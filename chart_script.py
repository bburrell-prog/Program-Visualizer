# Since the mermaid service is not available, let's create a project structure diagram using plotly
import plotly.graph_objects as go
import plotly.express as px

# Create a simple tree-like visualization of the project structure
fig = go.Figure()

# Define positions for nodes
nodes = {
    'root': {'x': 0, 'y': 0, 'text': 'Project Root', 'color': '#1FB8CD'},
    'main.py': {'x': -2, 'y': -1, 'text': 'main.py<br>(python)', 'color': '#DB4545'},
    'app.js': {'x': 2, 'y': -1, 'text': 'app.js<br>(javascript)', 'color': '#2E8B57'},
    'utils': {'x': -1, 'y': -2, 'text': 'utils/', 'color': '#5D878F'},
    'models': {'x': 1, 'y': -2, 'text': 'models/', 'color': '#D2BA4C'},
    'helpers.py': {'x': -1, 'y': -3, 'text': 'helpers.py<br>(python)', 'color': '#B4413C'},
    'user.py': {'x': 0.5, 'y': -3, 'text': 'user.py<br>(python)', 'color': '#964325'},
    'database.py': {'x': 1.5, 'y': -3, 'text': 'database.py<br>(python)', 'color': '#944454'}
}

# Add nodes
for node, props in nodes.items():
    fig.add_trace(go.Scatter(
        x=[props['x']], 
        y=[props['y']], 
        mode='markers+text',
        marker=dict(size=60, color=props['color']),
        text=[props['text']],
        textposition="middle center",
        textfont=dict(size=10, color='white'),
        name=node,
        showlegend=False
    ))

# Add connecting lines
connections = [
    ('root', 'main.py'),
    ('root', 'app.js'),
    ('root', 'utils'),
    ('root', 'models'),
    ('utils', 'helpers.py'),
    ('models', 'user.py'),
    ('models', 'database.py')
]

for start, end in connections:
    start_pos = nodes[start]
    end_pos = nodes[end]
    fig.add_trace(go.Scatter(
        x=[start_pos['x'], end_pos['x']],
        y=[start_pos['y'], end_pos['y']],
        mode='lines',
        line=dict(color='gray', width=2),
        showlegend=False,
        hoverinfo='skip'
    ))

# Update layout
fig.update_layout(
    title="Project Structure",
    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
    plot_bgcolor='white',
    height=600
)

# Save as PNG and SVG
fig.write_image("project_structure.png")
fig.write_image("project_structure.svg", format="svg")

print("Project structure diagram created successfully")
print("Files saved: project_structure.png and project_structure.svg")