
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Netflix Data Visualization",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Netflix Data Visualization Dashboard")
st.write(
    "Netflix film ve dizilerinin izlenme süreleri, "
    "dil dağılımları ve içerik özelliklerinin analizi."
)

# CSV dosyasını otomatik oku
df = pd.read_csv("netflix_content.csv")

df.columns = df.columns.str.strip()

required_columns = [
    'Content Type',
    'Hours Viewed',
    'Language Indicator',
    'Available Globally?',
    'Release Date'
]

missing = [col for col in required_columns if col not in df.columns]

if missing:
    st.error(f"Eksik sütunlar: {missing}")
    st.stop()

# Veri tiplerini düzenleme
# Veri tiplerini düzenleme
df['Hours Viewed'] = pd.to_numeric(
    df['Hours Viewed'].astype(str).str.replace(',', '', regex=False),
    errors='coerce'
)

# Release Date sütunundan yılı oluştur
df['Release Date'] = pd.to_datetime(
    df['Release Date'],
    errors='coerce'
)

df['Release Year'] = df['Release Date'].dt.year

st.success(f"Veri seti yüklendi: {len(df):,} kayıt")

# 1. Film ve Dizilerin Toplam İzlenme Süreleri
st.subheader("1. Film ve Dizilerin Toplam İzlenme Süreleri")

izlenme = (
    df.groupby('Content Type')['Hours Viewed']
    .sum()
    .reset_index()
)

fig = px.bar(
    izlenme,
    x='Content Type',
    y='Hours Viewed',
    color='Content Type',
    color_discrete_map={
        'Movie': 'skyblue',
        'TV Show': 'orange'
    },
    title='Film ve Dizilerin Toplam İzlenme Süreleri'
)

fig.update_layout(
    xaxis_title='İçerik Türü',
    yaxis_title='Toplam İzlenme Saati',
    xaxis_tickangle=0,
    yaxis_tickformat=','
)

st.plotly_chart(fig, use_container_width=True)

# 2. Dillere Göre Toplam İzlenme Süreleri
st.subheader("2. Dillere Göre Toplam İzlenme Süreleri")

dil_izlenme = (
    df.groupby('Language Indicator')['Hours Viewed']
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

colors = px.colors.sample_colorscale(
    "Viridis",
    [
        i / max(len(dil_izlenme) - 1, 1)
        for i in range(len(dil_izlenme))
    ]
)

fig = px.bar(
    dil_izlenme,
    x='Hours Viewed',
    y='Language Indicator',
    orientation='h',
    color='Language Indicator',
    color_discrete_sequence=colors,
    title='Dillere Göre Toplam İzlenme Süreleri'
)

fig.update_layout(
    xaxis_title='Toplam İzlenme Saati',
    yaxis_title='Dil',
    showlegend=False
)

st.plotly_chart(fig, use_container_width=True)

# 3. Netflix İçerik Türlerinin Dağılımı
st.subheader("3. Netflix İçerik Türlerinin Dağılımı")

icerik = df['Content Type'].value_counts()

fig = px.pie(
    names=icerik.index,
    values=icerik.values,
    title='Netflix İçerik Türlerinin Dağılımı',
    color_discrete_sequence=['skyblue', 'orange']
)

fig.update_traces(
    textinfo='percent+label',
    textposition='inside'
)

st.plotly_chart(fig, use_container_width=True)

# 4. Global Erişim Durumuna Göre İçerik Sayısı
st.subheader("4. Global Erişim Durumuna Göre İçerik Sayısı")

global_data = (
    df['Available Globally?']
    .value_counts()
    .reset_index()
)

global_data.columns = ['Available Globally?', 'Content Count']

fig = px.bar(
    global_data,
    x='Available Globally?',
    y='Content Count',
    color='Available Globally?',
    color_discrete_sequence=px.colors.qualitative.Set2,
    title='Global Erişim Durumuna Göre İçerik Sayısı'
)

fig.update_layout(
    xaxis_title='Global Erişim Durumu',
    yaxis_title='İçerik Sayısı',
    showlegend=False
)

st.plotly_chart(fig, use_container_width=True)

# 5. Netflix İçerik Türlerinin Yüzdelik Dağılımı
st.subheader("5. Netflix İçerik Türlerinin Yüzdelik Dağılımı")

fig = px.pie(
    names=icerik.index,
    values=icerik.values,
    title='Netflix İçerik Türlerinin Yüzdelik Dağılımı',
    color_discrete_sequence=['skyblue', 'orange']
)

fig.update_traces(
    textinfo='percent+label',
    pull=[0.05] + [0] * (len(icerik) - 1)
)

st.plotly_chart(fig, use_container_width=True)

# 6. Sunburst: İçerik Türleri ve Diller
st.subheader("6. Netflix İçerik Türleri ve Dillere Göre İzlenme")

sunburst_df = df.dropna(
    subset=['Content Type', 'Language Indicator', 'Hours Viewed']
)

fig = px.sunburst(
    sunburst_df,
    path=['Content Type', 'Language Indicator'],
    values='Hours Viewed',
    title='Netflix İçerik Türleri ve Dillere Göre İzlenme Dağılımı'
)

st.plotly_chart(fig, use_container_width=True)

# 7. Yayın Yılına Göre İzlenme Dağılımı
st.subheader("7. Netflix İçeriklerinin Yayın Yılına Göre İzlenmesi")

bubble_df = df.dropna(
    subset=['Release Year', 'Hours Viewed', 'Content Type']
)

bubble_df = bubble_df[bubble_df['Hours Viewed'] > 0]

if 'Title' in bubble_df.columns:
    fig = px.scatter(
        bubble_df,
        x='Release Year',
        y='Hours Viewed',
        size='Hours Viewed',
        color='Content Type',
        hover_name='Title',
        size_max=50,
        title='Netflix İçeriklerinin Yayın Yılına Göre İzlenme Dağılımı',
        labels={
            'Release Year': 'Yayın Yılı',
            'Hours Viewed': 'İzlenme Saati',
            'Content Type': 'İçerik Türü'
        }
    )

    st.plotly_chart(fig, use_container_width=True)

# 8. Sankey: İçerik Türleri ve Diller
st.subheader("8. Netflix İçerik Türleri ve Dillere Göre İzlenme Akışı")

sankey_df = df.dropna(
    subset=['Content Type', 'Language Indicator', 'Hours Viewed']
)

sankey_df = sankey_df.groupby(
    ['Content Type', 'Language Indicator']
)['Hours Viewed'].sum().reset_index()

content_types = sankey_df['Content Type'].unique().tolist()
languages = sankey_df['Language Indicator'].unique().tolist()

labels = content_types + languages

content_index = {
    name: i for i, name in enumerate(content_types)
}

language_index = {
    name: len(content_types) + i
    for i, name in enumerate(languages)
}

source = [
    content_index[row['Content Type']]
    for _, row in sankey_df.iterrows()
]

target = [
    language_index[row['Language Indicator']]
    for _, row in sankey_df.iterrows()
]

values = sankey_df['Hours Viewed'].tolist()

fig = go.Figure(data=[go.Sankey(
    node=dict(
        pad=20,
        thickness=20,
        line=dict(color="black", width=0.5),
        label=labels
    ),
    link=dict(
        source=source,
        target=target,
        value=values
    )
)])

fig.update_layout(
    title_text="Netflix İçerik Türleri ve Dillere Göre İzlenme Akışı",
    font_size=12
)

st.plotly_chart(fig, use_container_width=True)

# 9. Yıllara Göre İzlenme Performansı
st.subheader("9. Netflix İçeriklerinin Yıllara Göre İzlenme Performansı")

bubble_df = df.dropna(
    subset=['Release Year', 'Hours Viewed', 'Content Type']
)

bubble_df = bubble_df.groupby(
    ['Release Year', 'Content Type'],
    as_index=False
)['Hours Viewed'].sum()

bubble_df = bubble_df[bubble_df['Hours Viewed'] > 0]

fig = px.scatter(
    bubble_df,
    x='Release Year',
    y='Hours Viewed',
    size='Hours Viewed',
    color='Content Type',
    hover_name='Content Type',
    size_max=65,
    title='Netflix İçeriklerinin Yıllara Göre İzlenme Performansı',
    labels={
        'Release Year': 'Yayın Yılı',
        'Hours Viewed': 'Toplam İzlenme Saati',
        'Content Type': 'İçerik Türü'
    },
    log_y=True
)

fig.update_traces(
    marker=dict(
        opacity=0.75,
        line=dict(width=1, color='white')
    )
)

fig.update_layout(
    template='plotly_white',
    height=600
)

st.plotly_chart(fig, use_container_width=True)

# 10. Treemap: Netflix İzlenme Dağılımı
st.subheader("10. Netflix İçeriklerinin Dillere Göre İzlenme Dağılımı")

tree_df = df.dropna(
    subset=['Content Type', 'Language Indicator', 'Hours Viewed']
)

tree_df = tree_df.groupby(
    ['Content Type', 'Language Indicator'],
    as_index=False
)['Hours Viewed'].sum()

tree_df = tree_df.sort_values(
    'Hours Viewed',
    ascending=False
)

fig = px.treemap(
    tree_df,
    path=['Content Type', 'Language Indicator'],
    values='Hours Viewed',
    color='Hours Viewed',
    color_continuous_scale='Plasma',
    title='🎬 Netflix İzlenme Dağılımı',
    hover_data={'Hours Viewed': ':,.0f'}
)

fig.update_traces(
    textinfo='label+percent parent',
    textfont_size=16,
    marker=dict(
        line=dict(color='white', width=3)
    ),
    hovertemplate=(
        '<b>%{label}</b><br>'
        'İzlenme: %{value:,.0f} saat<br>'
        'Pay: %{percentRoot:.1%}<extra></extra>'
    )
)

fig.update_layout(
    template='plotly_dark',
    title=dict(
        text='🎬 Netflix İçeriklerinin Dillere Göre İzlenme Dağılımı',
        x=0.5,
        font=dict(size=22)
    ),
    height=700,
    margin=dict(t=80, l=20, r=20, b=20),
    coloraxis_colorbar=dict(title='İzlenme Saati')
)

st.plotly_chart(fig, use_container_width=True)

# Veri tablosu ve indirme
st.divider()
st.subheader("Netflix Veri Seti")

st.dataframe(df, use_container_width=True)

st.download_button(
    "Analiz Verisini İndir",
    data=df.to_csv(index=False).encode('utf-8'),
    file_name='netflix_analysis.csv',
    mime='text/csv'
)
