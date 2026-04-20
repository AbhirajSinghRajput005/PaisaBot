import pandas as pd
import plotly.express as px
import db

def get_spending_dataframe():
    transactions = db.get_all_transactions()
    if not transactions:
        return pd.DataFrame()
        
    df = pd.DataFrame(transactions)
    df_spending = df[df['type'].str.lower() == 'debit'].copy()
    
    if df_spending.empty:
        return pd.DataFrame()
        
    df_spending['amount'] = pd.to_numeric(df_spending['amount'], errors='coerce')
    # Try converting dates
    try:
        df_spending['date'] = pd.to_datetime(df_spending['date'])
    except:
        pass # fallback to string
        
    return df_spending

def generate_category_pie_chart():
    df = get_spending_dataframe()
    if df.empty:
        return None
        
    category_totals = df.groupby('category')['amount'].sum().reset_index()
    fig = px.pie(
        category_totals, 
        values='amount', 
        names='category', 
        title='Spending Breakdown by Category',
        color_discrete_sequence=px.colors.qualitative.Vivid
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig

def generate_timeline_bar_chart():
    df = get_spending_dataframe()
    if df.empty or 'date' not in df.columns:
        return None
        
    # Group by date to get daily spending
    daily_spend = df.groupby(df['date'].dt.date if pd.api.types.is_datetime64_any_dtype(df['date']) else 'date')['amount'].sum().reset_index()
    daily_spend.columns = ['Date', 'Amount']
    
    fig = px.bar(
        daily_spend, 
        x='Date', 
        y='Amount', 
        title='Daily Spending Trend',
        color='Amount',
        color_continuous_scale='Turbo'
    )
    fig.update_layout(
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig

if __name__ == "__main__":
    pie = generate_category_pie_chart()
    if pie:
        print("Generated Pie Chart correctly.")
    else:
        print("No data available for Pie Chart.")
