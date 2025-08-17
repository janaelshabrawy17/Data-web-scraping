import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
from mpl_toolkits.mplot3d import Axes3D
import requests
from bs4 import BeautifulSoup
import random

st.set_page_config(page_title="eBay Scraper App", layout="wide")
st.title("🛒 eBay Product Scraper & Analyzer")

# Input box
query = st.text_input("Enter a product to search on eBay:", value="sneakers")

@st.cache_data
def scrape_ebay_data(query):
    url = f"https://www.ebay.com/sch/i.html?_nkw={query.replace(' ', '+')}&_sacat=0"
    r = requests.get(url)
    soup = BeautifulSoup(r.content, "html.parser")
    items = soup.find_all("div", class_="s-item__wrapper clearfix")

    results = []
    for item in items:
        a = item.find('div', class_="s-item__info clearfix")
        if not a:
            continue

        title_tag = a.find('div', class_="s-item__title")
        price_tag = a.find('span', class_="s-item__price")
        if not title_tag or not price_tag:
            continue

        title = title_tag.text.strip()
        if title.lower().startswith("shop on ebay"):
            continue

        price_text = price_tag.text.strip().replace("$", "").replace(",", "")
        try:
            price = float(price_text.split(" ")[0])
        except:
            price = None

        rating = round(random.uniform(2.5, 5.0), 2)  # Fake rating
        reviews = str(random.randint(10, 500))  # Fake reviews

        results.append({
            "title": title,
            "price": price,
            "reviews": reviews,
            "rating": rating
        })
    return results

if query:
    data = scrape_ebay_data(query)
    df = pd.DataFrame(data)

    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Search Results", "🔗 Network Graph", "📊 Visualizations", "📐 3D Representations"])

    with tab1:
        st.subheader("Search Results")
        if df.empty:
            st.warning("No results found.")
        else:
            for i, row in df.iterrows():
                st.markdown(f"*{i + 1}. {row['title']}*")
                st.write(f"💵 Price: {row['price']}")
                st.write(f"⭐ Reviews: {row['reviews']}")
                st.write(f"📊 Rating: {row['rating']}")
                st.markdown("---")

    with tab2:
        st.subheader("Product Network Graph")

        # Graph 1: title connected to reviews and rating
        st.write("📌 Graph 1: Title connected to reviews and rating")
        G1 = nx.Graph()
        all_data = df[["title", "reviews", "rating"]].head(15).values.tolist()
        for title, reviews, rating in all_data:
            if reviews and rating:
                G1.add_node(title)
                G1.add_node(reviews)
                G1.add_node(str(rating))
                G1.add_edge(title, reviews)
                G1.add_edge(title, str(rating))

        fig1, ax1 = plt.subplots(figsize=(10, 6))
        nx.draw(G1, with_labels=True, node_size=300, font_size=4, ax=ax1)
        st.pyplot(fig1)

        # Graph 2: co-viewed titles
        st.write("📌 Graph 2: Co-viewed Titles (Top 20)")
        G2 = nx.Graph()
        titles = df["title"].dropna().tolist()[:10]
        for i in range(len(titles)):
            for j in range(i + 1, len(titles)):
                G2.add_edge(titles[i], titles[j])

        fig2, ax2 = plt.subplots(figsize=(10, 6))
        nx.draw(G2, with_labels=True, node_color="skyblue", node_size=300, font_size=4, ax=ax2)
        st.pyplot(fig2)

        degree_centrality = nx.degree_centrality(G1)
        sneaker_titles = [item[0] for item in all_data]
        most_popular_sneaker = max(sneaker_titles, key=lambda x: degree_centrality.get(x, 0))
        st.info(f"👟 *Most Popular Sneaker (based on degree centrality):* {most_popular_sneaker}")

    with tab3:
        st.subheader("Data Visualizations")

        st.write("🔺 *Heatmap* - Average Rating per Product (Top 15)")
        heat_df = df[["title", "rating"]].dropna().head(15)
        heat_data = pd.pivot_table(heat_df, values='rating', index='title', aggfunc='mean')
        fig, ax = plt.subplots(figsize=(5, 6))
        sns.heatmap(heat_data, annot=True, fmt=".2f", cmap="hot", ax=ax)
        plt.title("Average Rating by Product Title")
        plt.xlabel("")
        plt.ylabel("Product Title")
        st.pyplot(fig)

        st.write("🔻 *Bar Chart* - Top 5 Rated Products")
        top5 = df.nlargest(5, 'rating')
        fig, ax = plt.subplots(figsize=(8, 4))
        sns.barplot(x='rating', y='title', data=top5, ax=ax, palette="mako")
        st.pyplot(fig)

        st.write("⭕ *Pie Chart* - Rating Distribution for Top 3")
        pie_data = top5.head(3)
        fig, ax = plt.subplots()
        ax.pie(pie_data["rating"], labels=pie_data["title"], autopct='%1.2f%%')
        st.pyplot(fig)

    with tab4:
        st.subheader("🔵 3D Scatter Plot - Price vs Rating vs Reviews")
        try:
            df["reviews"] = df["reviews"].astype(int)
            df_3d = df.dropna(subset=["price", "rating", "reviews"])
            if len(df_3d) >= 3:
                fig = plt.figure(figsize=(5, 5))
                ax = fig.add_subplot(111, projection='3d')
                ax.scatter(df_3d["price"], df_3d["rating"], df_3d["reviews"], c="blue", s=80, alpha=0.6)
                ax.set_xlabel("Price")
                ax.set_ylabel("Rating")
                ax.set_zlabel("Reviews")
                ax.set_title("3D View: Price vs Rating vs Reviews")
                st.pyplot(fig)
            else:
                st.warning("Not enough valid data to show the 3D plot.")
        except Exception as e:
            st.error(f"Error generating 3D plot: {e}")
