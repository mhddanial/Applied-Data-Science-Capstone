
import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

spacex_df = pd.read_csv('spacex_launch_dash.csv')
spacex_df['Payload Mass (kg)'] = pd.to_numeric(spacex_df['Payload Mass (kg)'], errors='coerce')
min_payload = spacex_df['Payload Mass (kg)'].min()
max_payload = spacex_df['Payload Mass (kg)'].max()

app = dash.Dash(__name__)

# TASK 1: Launch site dropdown
site_options = [{'label': 'All Sites', 'value': 'ALL'}] + [
    {'label': site, 'value': site}
    for site in sorted(spacex_df['Launch Site'].dropna().unique())
]

app.layout = html.Div(children=[
    html.H1('SpaceX Launch Records Dashboard',
            style={'textAlign': 'center', 'color': '#503D36', 'fontSize': 40}),
    dcc.Dropdown(id='site-dropdown', options=site_options, value='ALL',
                 placeholder='Select a Launch Site here', searchable=True),
    html.Br(),
    html.Div(dcc.Graph(id='success-pie-chart')),
    html.Br(),
    html.P('Payload range (Kg):'),
    # TASK 3: Payload range slider
    dcc.RangeSlider(id='payload-slider', min=0, max=10000, step=1000,
                    marks={i: str(i) for i in range(0, 10001, 2000)},
                    value=[max(0, min_payload), min(10000, max_payload)]),
    html.Div(dcc.Graph(id='success-payload-scatter-chart')),
])

# TASK 2: Pie chart callback
@app.callback(Output('success-pie-chart', 'figure'),
              Input('site-dropdown', 'value'))
def get_pie_chart(entered_site):
    if entered_site == 'ALL':
        success_by_site = (spacex_df.groupby('Launch Site', as_index=False)['class']
                           .sum())
        fig = px.pie(success_by_site, values='class', names='Launch Site',
                     title='Total Successful Launches by Site')
    else:
        filtered_df = spacex_df[spacex_df['Launch Site'] == entered_site]
        counts = filtered_df['class'].value_counts().reindex([0, 1], fill_value=0)
        outcomes = pd.DataFrame({'Outcome': ['Failed', 'Success'],
                                 'Count': counts.values})
        fig = px.pie(outcomes, values='Count', names='Outcome',
                     title=f'Launch Outcomes for {entered_site}',
                     color='Outcome',
                     color_discrete_map={'Failed': '#EF553B', 'Success': '#636EFA'})
    return fig

# TASK 4: Scatter chart callback
@app.callback(Output('success-payload-scatter-chart', 'figure'),
              [Input('site-dropdown', 'value'), Input('payload-slider', 'value')])
def get_scatter_chart(entered_site, payload_range):
    low, high = payload_range
    filtered_df = spacex_df[
        (spacex_df['Payload Mass (kg)'] >= low) &
        (spacex_df['Payload Mass (kg)'] <= high)
    ]
    if entered_site != 'ALL':
        filtered_df = filtered_df[filtered_df['Launch Site'] == entered_site]
    fig = px.scatter(filtered_df, x='Payload Mass (kg)', y='class',
                     color='Booster Version Category',
                     title=('Correlation between Payload and Success for All Sites'
                            if entered_site == 'ALL' else
                            f'Correlation between Payload and Success for {entered_site}'),
                     hover_data=['Launch Site'])
    fig.update_yaxes(tickvals=[0, 1], ticktext=['Failed (0)', 'Success (1)'])
    return fig

if __name__ == '__main__':
    app.run(debug=True, port=8050)
