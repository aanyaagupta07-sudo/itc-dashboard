import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import random

# Page configuration
st.set_page_config(
    page_title="ITC Reviews Dashboard",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
    }
    h1 {
        color: #1f77b4;
    }
    </style>
""", unsafe_allow_html=True)

# Generate synthetic ITC reviews data
@st.cache_data
def generate_synthetic_data(n_reviews=500):
    """Generate synthetic ITC reviews with various attributes"""
    
    categories = ['Hotels', 'Foods', 'FMCG', 'Agribusiness', 'Paperboards']
    sentiments = ['Positive', 'Neutral', 'Negative']
    
    # Review templates
    positive_reviews = [
        "Excellent experience with ITC {category}. The quality is outstanding and service is top-notch.",
        "I'm extremely satisfied with ITC {category}. Highly recommended for everyone!",
        "Amazing products from ITC {category}. Will definitely purchase again.",
        "ITC {category} never disappoints. Consistent quality and great value for money.",
        "Best in class! ITC {category} sets the standard for the industry.",
        "Wonderful experience with ITC {category}. The attention to detail is remarkable.",
        "ITC {category} exceeded my expectations. Truly world-class quality.",
        "Outstanding service and products from ITC {category}. Five stars!",
    ]
    
    neutral_reviews = [
        "ITC {category} is decent. Nothing extraordinary but gets the job done.",
        "Average experience with ITC {category}. Could be better in some aspects.",
        "ITC {category} is okay. Standard quality and service.",
        "Not bad, not great. ITC {category} is just average for the price.",
        "ITC {category} meets basic expectations. Room for improvement.",
        "Fair experience with ITC {category}. Some good points, some areas to work on.",
    ]
    
    negative_reviews = [
        "Disappointed with ITC {category}. Expected much better quality.",
        "Not satisfied with ITC {category}. Poor customer service and quality issues.",
        "ITC {category} needs significant improvement. Would not recommend.",
        "Bad experience with ITC {category}. Overpriced and underwhelming.",
        "ITC {category} failed to meet expectations. Very disappointing.",
        "Poor quality from ITC {category}. Not worth the money.",
    ]
    
    data = []
    start_date = datetime.now() - timedelta(days=365)
    
    for i in range(n_reviews):
        category = random.choice(categories)
        sentiment = random.choices(sentiments, weights=[0.6, 0.25, 0.15])[0]
        
        if sentiment == 'Positive':
            review_text = random.choice(positive_reviews).format(category=category)
            rating = random.randint(4, 5)
        elif sentiment == 'Neutral':
            review_text = random.choice(neutral_reviews).format(category=category)
            rating = 3
        else:
            review_text = random.choice(negative_reviews).format(category=category)
            rating = random.randint(1, 2)
        
        review_date = start_date + timedelta(days=random.randint(0, 365))
        
        data.append({
            'Review_ID': f'REV_{i+1:04d}',
            'Category': category,
            'Review': review_text,
            'Rating': rating,
            'Sentiment': sentiment,
            'Date': review_date,
            'Helpful_Votes': random.randint(0, 50)
        })
    
    return pd.DataFrame(data)

# Load data
df = generate_synthetic_data()

# Sidebar
st.sidebar.title("🏢 ITC Reviews Dashboard")
st.sidebar.markdown("---")

# Filters
st.sidebar.subheader("Filters")

# Category filter
selected_categories = st.sidebar.multiselect(
    "Select Categories",
    options=df['Category'].unique(),
    default=df['Category'].unique()
)

# Sentiment filter
selected_sentiments = st.sidebar.multiselect(
    "Select Sentiments",
    options=df['Sentiment'].unique(),
    default=df['Sentiment'].unique()
)

# Rating filter
rating_range = st.sidebar.slider(
    "Rating Range",
    min_value=1,
    max_value=5,
    value=(1, 5)
)

# Date filter
date_range = st.sidebar.date_input(
    "Date Range",
    value=(df['Date'].min(), df['Date'].max()),
    min_value=df['Date'].min(),
    max_value=df['Date'].max()
)

# Apply filters
filtered_df = df[
    (df['Category'].isin(selected_categories)) &
    (df['Sentiment'].isin(selected_sentiments)) &
    (df['Rating'] >= rating_range[0]) &
    (df['Rating'] <= rating_range[1]) &
    (df['Date'] >= pd.to_datetime(date_range[0])) &
    (df['Date'] <= pd.to_datetime(date_range[1]))
]

st.sidebar.markdown("---")
st.sidebar.info(f"📊 Showing {len(filtered_df)} of {len(df)} reviews")

# Main content
st.title("🏢 ITC Customer Reviews Analytics Dashboard")
st.markdown("### Comprehensive sentiment analysis and insights")

# Key Metrics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Reviews", len(filtered_df))

with col2:
    avg_rating = filtered_df['Rating'].mean()
    st.metric("Average Rating", f"{avg_rating:.2f} ⭐")

with col3:
    positive_pct = (filtered_df['Sentiment'] == 'Positive').sum() / len(filtered_df) * 100
    st.metric("Positive Reviews", f"{positive_pct:.1f}%")

with col4:
    total_votes = filtered_df['Helpful_Votes'].sum()
    st.metric("Helpful Votes", total_votes)

st.markdown("---")

# Two column layout
col_left, col_right = st.columns([1, 1])

with col_left:
    # Sentiment Distribution
    st.subheader("📊 Sentiment Distribution")
    
    sentiment_counts = filtered_df['Sentiment'].value_counts()
    
    fig_sentiment = go.Figure(data=[go.Pie(
        labels=sentiment_counts.index,
        values=sentiment_counts.values,
        hole=0.4,
        marker=dict(colors=['#2ecc71', '#f39c12', '#e74c3c'])
    )])
    
    fig_sentiment.update_layout(
        height=400,
        showlegend=True,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig_sentiment, use_container_width=True)

with col_right:
    # Rating Distribution
    st.subheader("⭐ Rating Distribution")
    
    rating_counts = filtered_df['Rating'].value_counts().sort_index()
    
    fig_rating = go.Figure(data=[go.Bar(
        x=rating_counts.index,
        y=rating_counts.values,
        marker_color='#3498db',
        text=rating_counts.values,
        textposition='auto'
    )])
    
    fig_rating.update_layout(
        xaxis_title="Rating",
        yaxis_title="Count",
        height=400,
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(tickmode='linear', tick0=1, dtick=1)
    )
    
    st.plotly_chart(fig_rating, use_container_width=True)

st.markdown("---")

# Category Analysis
st.subheader("🏷️ Category-wise Analysis")

col1, col2 = st.columns([1, 1])

with col1:
    # Reviews by category
    category_counts = filtered_df['Category'].value_counts()
    
    fig_category = px.bar(
        x=category_counts.values,
        y=category_counts.index,
        orientation='h',
        labels={'x': 'Number of Reviews', 'y': 'Category'},
        color=category_counts.values,
        color_continuous_scale='Blues'
    )
    
    fig_category.update_layout(
        height=400,
        showlegend=False,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig_category, use_container_width=True)

with col2:
    # Average rating by category
    category_ratings = filtered_df.groupby('Category')['Rating'].mean().sort_values(ascending=False)
    
    fig_cat_rating = px.bar(
        x=category_ratings.index,
        y=category_ratings.values,
        labels={'x': 'Category', 'y': 'Average Rating'},
        color=category_ratings.values,
        color_continuous_scale='Greens'
    )
    
    fig_cat_rating.update_layout(
        height=400,
        showlegend=False,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    st.plotly_chart(fig_cat_rating, use_container_width=True)

st.markdown("---")

# Word Cloud
st.subheader("☁️ Review Word Cloud")

sentiment_for_wordcloud = st.selectbox(
    "Select sentiment for word cloud:",
    options=['All'] + list(filtered_df['Sentiment'].unique())
)

if sentiment_for_wordcloud == 'All':
    text_for_cloud = ' '.join(filtered_df['Review'].values)
else:
    text_for_cloud = ' '.join(filtered_df[filtered_df['Sentiment'] == sentiment_for_wordcloud]['Review'].values)

if text_for_cloud.strip():
    wordcloud = WordCloud(
        width=1200,
        height=400,
        background_color='white',
        colormap='viridis',
        max_words=100
    ).generate(text_for_cloud)
    
    fig, ax = plt.subplots(figsize=(15, 5))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    st.pyplot(fig)
else:
    st.warning("No reviews available for the selected filters.")

st.markdown("---")

# Timeline Analysis
st.subheader("📈 Reviews Over Time")

timeline_df = filtered_df.copy()
timeline_df['Month'] = timeline_df['Date'].dt.to_period('M').astype(str)
timeline_counts = timeline_df.groupby('Month').size().reset_index(name='Count')

fig_timeline = px.line(
    timeline_counts,
    x='Month',
    y='Count',
    markers=True,
    labels={'Month': 'Month', 'Count': 'Number of Reviews'}
)

fig_timeline.update_layout(
    height=400,
    margin=dict(l=20, r=20, t=40, b=20)
)

st.plotly_chart(fig_timeline, use_container_width=True)

st.markdown("---")

# Sample Reviews
st.subheader("📝 Sample Reviews")

view_option = st.radio(
    "View reviews by:",
    options=['Most Recent', 'Highest Rated', 'Lowest Rated', 'Most Helpful'],
    horizontal=True
)

if view_option == 'Most Recent':
    sample_df = filtered_df.sort_values('Date', ascending=False).head(10)
elif view_option == 'Highest Rated':
    sample_df = filtered_df.sort_values('Rating', ascending=False).head(10)
elif view_option == 'Lowest Rated':
    sample_df = filtered_df.sort_values('Rating', ascending=True).head(10)
else:  # Most Helpful
    sample_df = filtered_df.sort_values('Helpful_Votes', ascending=False).head(10)

for idx, row in sample_df.iterrows():
    with st.expander(f"⭐ {row['Rating']} - {row['Category']} - {row['Date'].strftime('%Y-%m-%d')}"):
        st.write(f"**Review:** {row['Review']}")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.write(f"**Sentiment:** {row['Sentiment']}")
        with col2:
            st.write(f"**Helpful Votes:** {row['Helpful_Votes']}")
        with col3:
            st.write(f"**Review ID:** {row['Review_ID']}")

st.markdown("---")

# Download Section
st.subheader("💾 Download Data")

col1, col2 = st.columns(2)

with col1:
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data (CSV)",
        data=csv,
        file_name=f'itc_reviews_{datetime.now().strftime("%Y%m%d")}.csv',
        mime='text/csv',
    )

with col2:
    # Summary statistics
    summary = filtered_df.describe().to_csv().encode('utf-8')
    st.download_button(
        label="📊 Download Summary Statistics",
        data=summary,
        file_name=f'itc_summary_{datetime.now().strftime("%Y%m%d")}.csv',
        mime='text/csv',
    )

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>ITC Reviews Dashboard | Built with Streamlit 🚀</p>
        <p>Data updated in real-time | © 2025</p>
    </div>
""", unsafe_allow_html=True)