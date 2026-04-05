import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

st.set_page_config(page_title='Sales Dashboard', layout ='wide')
st.title("Sales Performance & Profitability Analysis Dashboard") 
st.write("This dashboard provides an overview of sales performance and profitability metrics.")

st.markdown("""
            <style>
            
            .stApp{
            background-color: #F4F6F7;
            }
            
            [data-testid = "stSidebar"] {
            background-color: #EBDEF0;
            }
            
            h1 {
            font-size: 40px;
            font-weight: bold;
            color: #2E86C1;
            }
            
            h2{
            font-size: 28px;
            color: #1B4F72;
            }
            
            .metric-card {
            background-color: white;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 2px 2px 5px grey;
            min-height: 80px;
            justify-content: space-between;
            text-align: center;
            }
            
            .metric-card p{
            font-size: 24px;
            text-align: center;
            }

            /* Remove anchor link icon from headings */
            h1 a, h2 a, h3 a, h4 a {
            display: none !important;
            }

            </style>
            """, unsafe_allow_html = True)



#load Data
df = pd.read_csv("cleaned_sales_data.csv")

# Sidebar Navigation
st.sidebar.title("Dashboard Filters 📶")
#st.sidebar.header("Data")
#st.sidebar.markdown("Hello")

# creating unique list of columns for creating filters
regions = ["All"] + list(df['Region'].unique())
categories = ["All"] + list(df['Category'].unique())
states = ["All"] + list(df['State'].unique())
years = ["All"] + list(df['Year'].unique())
months = ["All"] + list(df['Month'].unique())

# showing filters
selected_region = st.sidebar.multiselect("Select Region", regions, placeholder= "All")
selected_category = st.sidebar.multiselect("Select Category", categories, placeholder= "All")
selected_state = st.sidebar.multiselect("Select State", states, placeholder= "All")
selected_year = st.sidebar.multiselect("Select Year", years, placeholder= "All")
selected_month = st.sidebar.multiselect("Select Month", months, placeholder= "All")

# Profit Margin Slider
min_margin = round(float(df['Profit Margin'].min()), 2)
max_margin = round(float(df["Profit Margin"].max()), 2)
margin_range = st.sidebar.slider("Select Profit Margin Range", min_margin, max_margin, value = (min_margin, max_margin))

# Top N Selector
top_n = st.sidebar.selectbox("Select Top N", [5,10,15,20])

# Metric Selector
metric_option = st.sidebar.selectbox("Select Metric", ["Sales", "Profit"])
# metric backend working
if metric_option == "Sales":
    metric_col = 'Sales'
else:
    metric_col = 'Profit'


#apply filters
filtered_df = df.copy()
if "All" not in selected_category and len(selected_category) > 0:
    filtered_df = filtered_df[ filtered_df['Category'].isin(selected_category)]
if "All" not in selected_region and len(selected_region) > 0:
    filtered_df = filtered_df[ filtered_df['Region'].isin(selected_region)]
if "All" not in selected_state and len(selected_state) > 0:
    filtered_df = filtered_df[ filtered_df['State'].isin(selected_state)]
if "All" not in selected_year and len(selected_year) > 0:
    filtered_df = filtered_df[ filtered_df['Year'].isin(selected_year)]
if "All" not in selected_month and len(selected_month) > 0:
    filtered_df = filtered_df[ filtered_df['Month'].isin(selected_month)]

# Margin Slider
filtered_df = filtered_df[(filtered_df['Profit Margin'] >= margin_range[0]) & (filtered_df['Profit Margin'] <= margin_range[1])]

# Creating KPI Values
total_sales = filtered_df['Sales'].sum()
total_profit = filtered_df['Profit'].sum()
total_orders = filtered_df['Order_ID'].nunique()
overall_profit_margin = filtered_df['Profit'].sum() / filtered_df['Sales'].sum()
avg_discount = filtered_df['Discount'].mean()
unique_customers = filtered_df['Customer_Name'].nunique()

# 4 KPI column layout for 1st row
col1, col2, col3, col4, col5, col6 = st.columns(6)

# Creating KPI Card
with col1:
    st.markdown(f""" <div class = "metric-card">
                <h3> Total Sales </h3>
                <p> ₹ {total_sales:} </p>
                </div> """ , unsafe_allow_html=True)
with col2:
    st.markdown(f""" <div class = "metric-card">
                <h3> Total Profit </h3>
                <p> ₹ {total_profit:} </p>
                </div> """ , unsafe_allow_html=True)
with col3:
    st.markdown(f""" <div class = "metric-card">
                <h3> Total Orders </h3>
                <p> {total_orders:} </p>
                </div> """ , unsafe_allow_html=True)
with col4:
    st.markdown(f""" <div class = "metric-card">
                <h3> Profit Margin </h3>
                <p> {overall_profit_margin:.2%} </p>
                </div> """ , unsafe_allow_html=True)
with col5:
    st.markdown(f""" <div class = "metric-card">
                <h3> Avg Discount </h3>
                <p> {avg_discount:.2%} </p>
                </div> """ , unsafe_allow_html=True)
with col6:
    st.markdown(f""" <div class = "metric-card">
                <h3> Total Customers </h3>
                <p> {unique_customers} </p>
                </div> """ , unsafe_allow_html=True)

# Gap between kpi & charts
st.markdown("<br>", unsafe_allow_html=True)

# Chart Styling
def style_chart(fig):
    fig.update_layout(
        
        height=400,

        title_font=dict(size=20, color='black'),
        title_x=0.3,

        xaxis=dict(
            title_font=dict(size=14, color='black'),
            tickfont=dict(size=12, color='black')
        ),

        yaxis=dict(
            title_font=dict(size=14, color='black'),
            tickfont=dict(size=12, color='black')
        ),

        legend=dict(
            title_font=dict(size=13, color='black'),
            font=dict(size=12, color='black')
        )
    )

    return fig


# Layout for 2 charts side by side (for 2nr row)
col1, col2 = st.columns(2)

with col1:
    # prepare data for chart 1 - Sales/Profit/Discount/Margin by Category
    category_data = filtered_df.groupby('Category')[metric_col].sum().reset_index().sort_values(by=metric_col, ascending=False)
    
    # Chart create
    fig = px.bar(category_data, x = 'Category', y = metric_col, color = 'Category',title = f"{metric_option} by Category", text_auto = True)
    fig = style_chart(fig)
    fig.update_traces(
        texttemplate='%{y:.2s}'
        )
    
    st.plotly_chart(fig, use_container_width=True )

with col2:
    # Prepare data for chart 2 - Top N product name by Sales/Profit/Discount/Margin
    top_data = filtered_df.groupby('Product Name')[metric_col].sum().reset_index().sort_values(by=metric_col, ascending=False).head(top_n)

    # Chart create
    fig1 = px.bar(top_data, y = 'Product Name', x = metric_col, orientation= 'h', color = metric_col, title = f"Top {top_n} Products by {metric_option}", text_auto = True)
    fig1 = style_chart(fig1)
    fig1.update_traces(
        text = top_data[metric_col],
        texttemplate='%{text:.2s}',
        )
    
    st.plotly_chart(fig1, use_container_width=True)

# Gap between kpi & charts
st.markdown("<br>", unsafe_allow_html=True)

# 2 column layout for charts(3rd row)
col1, col2 = st.columns(2)

with col1:

    #Prepare data for chart 3 - Sales/Profit Trend by Month
    trend_data = filtered_df.groupby(["Month_Num", "Month"])[metric_col].sum().reset_index()
    trend_data = trend_data.sort_values("Month_Num")

    # Chart Banayein
    fig2 = px.line(trend_data, x="Month", y=metric_col,
            title=f"Monthly Trend by {metric_option}",
            markers=True,)
    fig2 = style_chart(fig2)
    # Styling Fixes
    fig2.update_traces(
        mode="lines+markers+text", 
        text=trend_data[metric_col],
        texttemplate='%{text:.2s}',
        textposition="top center",
        textfont=dict(size=12, color='black'))

    # Axis lines ko saaf dikhane ke liye
    fig2.update_xaxes(type='category') 

    st.plotly_chart(fig2, use_container_width=True)

with col2:
    if metric_option == "Sales":
        drill_data = filtered_df.groupby(['Region', 'State'])['Sales'].sum().reset_index()

        fig3 = px.sunburst(drill_data,
    path=["Region", "State"],
    values= metric_col,  # Helps represent quantity visually
    title=f"{metric_option} Distribution by Region and State",
    )

        fig3.update_traces(textinfo="label+percent entry", textfont=dict(size=12))
        fig3 = style_chart(fig3)
        fig3.update_layout(margin = dict(t=90, l=10, r=10, b=10))
        st.plotly_chart(fig3, use_container_width=True)
    else:
        drill_data = filtered_df.groupby(['Region', 'State'])['Profit'].sum().reset_index()

        # 2. Size ke liye ek naya column banayein (sirf positive values)
        # Isse chart gayab nahi hoga
        drill_data['Size_Metric'] = drill_data[metric_col].abs()

        # 3. Chart banayein
        fig_sun = px.sunburst(
    drill_data,
    path=['Region', 'State'],
    values='Size_Metric', # Size ke liye absolute value use karein
    title=f"{metric_option} Distribution by Region and State",
    color=metric_col, # Color asli Profit (positive/negative) ke hisaab se dikhega
    color_continuous_scale='RdYlGn', # Red (Loss) to Green (Profit) scale
    hover_data={metric_col: ':,.2f', 'Size_Metric': False} # Hover mein asli value dikhegi
)

        fig_sun.update_traces(
    textinfo="label+percent parent",
    insidetextorientation='horizontal'
)

        fig_sun.update_layout(margin=dict(t=70, l=10, r=10, b=50))
        fig_sun = style_chart(fig_sun)
        st.plotly_chart(fig_sun, use_container_width=True)

