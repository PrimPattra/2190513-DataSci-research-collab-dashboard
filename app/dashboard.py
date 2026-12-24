import streamlit as st
import pandas as pd
import altair as alt
import os
import plotly.express as px
import networkx as nx
from pyvis.network import Network
import seaborn as sns
import streamlit.components.v1 as components

st.set_page_config(layout="wide")

selected_year = st.sidebar.selectbox(
    'Select Year',
    ('2018-2023', '2018', '2019', '2020', '2021', '2022', '2023')
)

st.title(f'{selected_year}')

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
AFFIL_DIR = os.path.join(DATA_DIR, 'affiliation')
FIELDS_DIR = os.path.join(DATA_DIR, 'fields')

if selected_year == '2018-2023':
    file_path = os.path.join(FIELDS_DIR, 'split_field_frequency.csv')
    file_name = os.path.join(AFFIL_DIR, 'merged_summed_affiliation.csv')
    field_path = os.path.join(FIELDS_DIR, 'merged_field_edges_summed.csv')
else:
    file_path = os.path.join(FIELDS_DIR, 'frequency_by_year', f'field_data{selected_year}_addmain.csv')
    file_name = os.path.join(AFFIL_DIR, 'by_year', f'{selected_year}_colab_affiliation.csv')
    field_path = os.path.join(FIELDS_DIR, 'cooccurrence_by_year', f'{selected_year}field_cooccurrence_edges.csv')

if os.path.exists(file_path):
    df_split = pd.read_csv(file_path)
    df = pd.read_csv(file_name)
else:
    df = pd.DataFrame({
        'affil_a': ['Uni A']*100,
        'affil_b': [f'Partner Uni {i}' for i in range(100)],
        'weight': [i for i in range(100)],
        'country_b': ['USA', 'UK', 'Japan', 'Thailand'] * 25
    })
    df_split = pd.DataFrame({
        'field': [f'Field {i}' for i in range(20)],
        'frequency': [i*10 for i in range(20)]
    })

row1_1, row1_2 = st.columns(2)
with row1_1:
    selected_uni = st.selectbox(
        "Select Main University (Affiliation A):",
        options=df['affil_a'].unique()
    )

    filtered_df = df[df['affil_a'] == selected_uni]

    top_n_show = 50
    top_df = filtered_df.sort_values(by='weight', ascending=False).head(top_n_show)

    chart_data = top_df.sort_values(by='weight', ascending=True)

    with st.container(border=True):
        if not chart_data.empty:
            fixed_height = 600

            huge_color_palette = (
                px.colors.qualitative.Alphabet +
                px.colors.qualitative.Dark24 +
                px.colors.qualitative.Light24 +
                px.colors.qualitative.Vivid
            )

            fig = px.bar(
                chart_data,
                x='affil_b',
                y='weight',
                text='weight',
                color='country_b',
                title=f"Top {len(chart_data)} Co-Universities for {selected_uni}",
                labels={'affil_b': '', 'weight': 'Frequency', 'country_b': 'Country'},
                height=fixed_height,
                color_discrete_sequence=huge_color_palette
            )

            fig.update_layout(xaxis={'categoryorder':'total descending'})

            fig.update_traces(texttemplate='%{text}', textposition='outside')

            fig.update_layout(
                yaxis_title="Collaboration Weight",
                xaxis_title="",
                font=dict(size=14),
                legend_title_text='Country',
                xaxis_tickangle=-45
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No data found.")

    with st.expander("See full data (Click to expand)"):
        st.write(f"Total entries: {len(df_split)} fields")
        st.dataframe(df_split, use_container_width=True)


with row1_2:
    top_n = st.selectbox(
        "Select number of top collaborations (Global):",
        options=list(range(50, 301, 50)),
        index=1
    )

    df_net_global = df.nlargest(top_n, 'weight')

    if df_net_global.empty:
        st.warning("No data available for network.")
    else:
        G = nx.Graph()

        for _, row in df_net_global.iterrows():
            a = row["affil_a"]
            b = row["affil_b"]
            w = row["weight"]
            ca = row["country_a"]
            cb = row["country_b"]

            G.add_node(a, country=ca)
            G.add_node(b, country=cb)
            G.add_edge(a, b, weight=w)

        countries = sorted(list(set(nx.get_node_attributes(G, "country").values())))
        palette = sns.color_palette("husl", n_colors=len(countries)).as_hex()
        country_colors = {c: palette[i] for i, c in enumerate(countries)}

        net = Network(
            height="500px",
            width="100%",
            bgcolor="#FFFFFF",
            font_color="#333333",
            directed=False
        )

        net.set_options("""
        {
            "physics": {
                "forceAtlas2Based": {
                    "gravitationalConstant": -70,
                    "centralGravity": 0.015,
                    "springLength": 50,
                    "springConstant": 0.05,
                    "damping" : 0.4,
                    "avoidOverlap": 0.2
                },
                "minVelocity": 0.75,
                "solver": "forceAtlas2Based",
                "stabilization": {
                    "enabled": true,
                    "iterations": 1500,
                    "updateInterval": 25,
                    "onlyDynamicEdges": false,
                    "fit": true
                }
            },
            "nodes": {
                "shape": "dot",
                "borderWidth": 2,
                "font": { "size": 25, "color": "#333333" }
            },
            "edges": {
                "color": { "color": "#A0A0A0", "opacity": 0.5 },
                "smooth": true
            },
            "interaction": {
                "zoomView": true,
                "dragView": true
            }
        }
        """)

        deg = dict(G.degree(weight="weight"))
        max_deg = max(deg.values()) if deg else 1

        all_weights = nx.get_edge_attributes(G, "weight").values()
        max_w = max(all_weights) if all_weights else 1

        for node, data_n in G.nodes(data=True):
            country = data_n["country"]
            color = country_colors.get(country, "#888888")
            size = (deg[node] / max_deg) * 40 + 10

            net.add_node(
                node,
                label=node,
                size=size,
                color=color,
                borderWidth=2,
                title=f"{node}, {country}"
            )

        for u, v, w in G.edges(data="weight"):
            width = (w / max_w) * 6 + 1.5
            net.add_edge(u, v, width=width)

        try:
            net.save_graph("network.html")
            with open("network.html", "r", encoding="utf-8") as f:
                components.html(f.read(), height=550, scrolling=True)
        except Exception as e:
            st.error(f"Error displaying graph: {e}")

row2_1, row2_2, row2_3 = st.columns([2,1,1])

with row2_1:
    df_net_subject = pd.read_csv(field_path).nlargest(150, 'weight')
    if df_net_subject.empty:
        st.warning("No data available for network.")
    else:
        G = nx.Graph()

        for _, row in df_net_subject.iterrows():
            a = row["field_a"]
            b = row["field_b"]
            w = row["weight"]

            G.add_node(a)
            G.add_node(b)
            G.add_edge(a, b, weight=w)

        fields_list = list(G.nodes())
        palette = sns.color_palette("husl", n_colors=len(fields_list)).as_hex()
        field_colors = {f: palette[i] for i, f in enumerate(fields_list)}

        net = Network(
            height="500px",
            width="100%",
            bgcolor="#FFFFFF",
            font_color="#333333",
            directed=False
        )

        net.set_options("""
        {
            "physics": {
                "forceAtlas2Based": {
                    "gravitationalConstant": -70,
                    "centralGravity": 0.015,
                    "springLength": 50,
                    "springConstant": 0.05,
                    "damping" : 0.4,
                    "avoidOverlap": 0.2
                },
                "minVelocity": 0.75,
                "solver": "forceAtlas2Based",
                "stabilization": {
                    "enabled": true,
                    "iterations": 1500,
                    "updateInterval": 25,
                    "onlyDynamicEdges": false,
                    "fit": true
                }
            },
            "nodes": {
                "shape": "dot",
                "borderWidth": 2,
                "font": { "size": 25, "color": "#333333" }
            },
            "edges": {
                "color": { "color": "#A0A0A0", "opacity": 0.5 },
                "smooth": true
            },
            "interaction": {
                "zoomView": true,
                "dragView": true
            }
        }
        """)

        deg = dict(G.degree(weight="weight"))
        max_deg = max(deg.values()) if deg else 1

        all_weights = nx.get_edge_attributes(G, "weight").values()
        max_w = max(all_weights) if all_weights else 1

        for node in G.nodes():
            color = field_colors.get(node, "#888888")
            size = (deg[node] / max_deg) * 30 + 10

            hover_html = (
                f"{node}, "
                f"Total Weight: {int(deg[node])}"
            )

            net.add_node(
                node,
                label=node,
                size=size,
                color=color,
                borderWidth=2,
                title=hover_html
            )

        for u, v, w in G.edges(data="weight"):
            width = (w / max_w) * 6 + 1.5
            net.add_edge(u, v, width=width)

        try:
            net.save_graph("field_network.html")
            with open("field_network.html", "r", encoding="utf-8") as f:
                components.html(f.read(), height=550, scrolling=True)
        except Exception as e:
            st.error(f"Error displaying graph: {e}")


with row2_2:
    if 'field' in df_split.columns and 'frequency' in df_split.columns:
        df_split = df_split.sort_values(by='frequency', ascending=False)
        top_10 = df_split.head(10)

        if selected_year == '2018-2023':
            st.subheader(f"Top 10 Most Frequent Fields from 2018 to 2023")
        else:
            st.subheader(f"Top 10 Most Frequent Fields in {selected_year}")

        chart = alt.Chart(top_10).mark_arc(outerRadius=120).encode(
            theta=alt.Theta("frequency", stack=True),
            color=alt.Color("field", legend=alt.Legend(title="Field")),
            order=alt.Order("frequency", sort="descending"),
            tooltip=['field', 'frequency']
        ).properties(
            height=500
        )

        st.altair_chart(chart, use_container_width=True)

with row2_3:
    st.write(f"Total entries: {len(df_split)} fields")
    st.dataframe(df_split, use_container_width=True)
