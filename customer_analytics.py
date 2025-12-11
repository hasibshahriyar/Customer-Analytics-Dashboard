import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import random

# Set style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")

def generate_customer_data(n_customers=5000):
    """Generate synthetic customer transaction data"""
    
    np.random.seed(42)
    
    # Generate customers
    customers = []
    for i in range(n_customers):
        reg_date = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 365))
        customers.append({
            'customer_id': f'CUST{i+1:05d}',
            'registration_date': reg_date,
            'age': random.randint(18, 65),
            'gender': random.choice(['Male', 'Female']),
            'location': random.choice(['Urban', 'Suburban', 'Rural']),
            'segment': random.choice(['Premium', 'Standard', 'Basic'])
        })
    
    customers_df = pd.DataFrame(customers)
    
    # Generate transactions
    transactions = []
    for customer in customers:
        n_transactions = random.randint(1, 20)
        for j in range(n_transactions):
            txn_date = customer['registration_date'] + timedelta(days=random.randint(0, 365))
            if txn_date <= datetime(2024, 12, 31):
                transactions.append({
                    'transaction_id': f'TXN{len(transactions)+1:07d}',
                    'customer_id': customer['customer_id'],
                    'purchase_date': txn_date,
                    'amount': round(random.uniform(20, 500), 2),
                    'category': random.choice(['Electronics', 'Clothing', 'Food', 'Home', 'Beauty']),
                    'payment_method': random.choice(['Credit Card', 'Debit Card', 'Cash', 'Mobile'])
                })
    
    transactions_df = pd.DataFrame(transactions)
    
    return customers_df, transactions_df

def calculate_rfm(transactions_df, analysis_date=None):
    """Calculate RFM (Recency, Frequency, Monetary) scores"""
    
    if analysis_date is None:
        analysis_date = transactions_df['purchase_date'].max() + timedelta(days=1)
    
    rfm = transactions_df.groupby('customer_id').agg({
        'purchase_date': lambda x: (analysis_date - x.max()).days,  # Recency
        'transaction_id': 'count',  # Frequency
        'amount': 'sum'  # Monetary
    }).rename(columns={
        'purchase_date': 'recency',
        'transaction_id': 'frequency',
        'amount': 'monetary'
    })
    
    # Score RFM (1-5 scale, 5 being best)
    rfm['r_score'] = pd.qcut(rfm['recency'], q=5, labels=[5, 4, 3, 2, 1])
    rfm['f_score'] = pd.qcut(rfm['frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5])
    rfm['m_score'] = pd.qcut(rfm['monetary'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5])
    
    # Combined RFM Score
    rfm['rfm_score'] = rfm['r_score'].astype(str) + rfm['f_score'].astype(str) + rfm['m_score'].astype(str)
    
    return rfm

def segment_customers(rfm_df):
    """Segment customers based on RFM scores"""
    
    def get_segment(row):
        r, f, m = int(row['r_score']), int(row['f_score']), int(row['m_score'])
        
        if r >= 4 and f >= 4 and m >= 4:
            return 'Champions'
        elif r >= 3 and f >= 3:
            return 'Loyal Customers'
        elif r >= 4 and f <= 2:
            return 'New Customers'
        elif r >= 3 and f >= 1 and m >= 3:
            return 'Potential Loyalists'
        elif r <= 2 and f >= 3:
            return 'At Risk'
        elif r <= 2 and f <= 2:
            return 'Hibernating'
        else:
            return 'Others'
    
    rfm_df['segment'] = rfm_df.apply(get_segment, axis=1)
    
    return rfm_df

def calculate_clv(transactions_df, customers_df):
    """Calculate Customer Lifetime Value"""
    
    clv_data = transactions_df.groupby('customer_id').agg({
        'transaction_id': 'count',
        'amount': ['sum', 'mean'],
        'purchase_date': ['min', 'max']
    })
    
    clv_data.columns = ['total_orders', 'total_spent', 'avg_order_value', 'first_purchase', 'last_purchase']
    clv_data['customer_lifespan_days'] = (clv_data['last_purchase'] - clv_data['first_purchase']).dt.days + 1
    clv_data['purchase_frequency'] = clv_data['total_orders'] / (clv_data['customer_lifespan_days'] / 30)  # Monthly
    
    # Simple CLV = AOV × Purchase Frequency × Avg Lifespan
    avg_lifespan_months = 24  # Assume 2 years
    clv_data['clv'] = clv_data['avg_order_value'] * clv_data['purchase_frequency'] * avg_lifespan_months
    
    return clv_data

def cohort_analysis(transactions_df):
    """Perform cohort analysis"""
    
    # Get first purchase month for each customer
    transactions_df['purchase_month'] = transactions_df['purchase_date'].dt.to_period('M')
    
    cohort_data = transactions_df.groupby('customer_id')['purchase_month'].min().reset_index()
    cohort_data.columns = ['customer_id', 'cohort_month']
    
    transactions_with_cohort = transactions_df.merge(cohort_data, on='customer_id')
    
    # Calculate month number
    transactions_with_cohort['month_number'] = (
        transactions_with_cohort['purchase_month'].astype(str).str[:7].apply(lambda x: datetime.strptime(x, '%Y-%m')) -
        transactions_with_cohort['cohort_month'].astype(str).str[:7].apply(lambda x: datetime.strptime(x, '%Y-%m'))
    ).apply(lambda x: x.days // 30)
    
    # Create cohort matrix
    cohort_matrix = transactions_with_cohort.groupby(['cohort_month', 'month_number'])['customer_id'].nunique().unstack(fill_value=0)
    
    # Calculate retention rate
    cohort_size = cohort_matrix.iloc[:, 0]
    retention_matrix = cohort_matrix.divide(cohort_size, axis=0) * 100
    
    return cohort_matrix, retention_matrix

def plot_segment_distribution(rfm_df):
    """Plot customer segment distribution"""
    
    segment_counts = rfm_df['segment'].value_counts()
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Bar chart
    axes[0].barh(segment_counts.index, segment_counts.values, color='steelblue')
    axes[0].set_xlabel('Number of Customers', fontsize=12)
    axes[0].set_title('Customer Segments Distribution', fontsize=14, fontweight='bold')
    
    # Pie chart
    axes[1].pie(segment_counts.values, labels=segment_counts.index, autopct='%1.1f%%')
    axes[1].set_title('Customer Segments Share', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    return fig

def plot_rfm_heatmap(rfm_df):
    """Plot RFM score heatmap"""
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Create pivot table for heatmap
    heatmap_data = rfm_df.groupby(['r_score', 'f_score']).size().unstack(fill_value=0)
    
    sns.heatmap(heatmap_data, annot=True, fmt='d', cmap='YlGnBu', ax=ax)
    ax.set_xlabel('Frequency Score', fontsize=12)
    ax.set_ylabel('Recency Score', fontsize=12)
    ax.set_title('RFM Score Distribution', fontsize=14, fontweight='bold')
    
    plt.tight_layout()
    return fig

def plot_clv_distribution(clv_df):
    """Plot CLV distribution"""
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.hist(clv_df['clv'], bins=50, edgecolor='black', alpha=0.7)
    ax.axvline(clv_df['clv'].mean(), color='red', linestyle='--', label=f"Mean: ${clv_df['clv'].mean():,.2f}")
    ax.axvline(clv_df['clv'].median(), color='green', linestyle='--', label=f"Median: ${clv_df['clv'].median():,.2f}")
    
    ax.set_xlabel('Customer Lifetime Value ($)', fontsize=12)
    ax.set_ylabel('Number of Customers', fontsize=12)
    ax.set_title('Customer Lifetime Value Distribution', fontsize=14, fontweight='bold')
    ax.legend()
    
    plt.tight_layout()
    return fig

def generate_summary_report(rfm_df, clv_df):
    """Generate summary report"""
    
    report = {
        'Total Customers': len(rfm_df),
        'Champions': len(rfm_df[rfm_df['segment'] == 'Champions']),
        'At Risk Customers': len(rfm_df[rfm_df['segment'] == 'At Risk']),
        'Average CLV': f"${clv_df['clv'].mean():,.2f}",
        'Total Revenue': f"${clv_df['total_spent'].sum():,.2f}",
        'Avg Order Value': f"${clv_df['avg_order_value'].mean():,.2f}",
        'Avg Orders per Customer': f"{clv_df['total_orders'].mean():.1f}"
    }
    
    return report

# Main execution
if __name__ == "__main__":
    print("Generating customer data...")
    customers_df, transactions_df = generate_customer_data(5000)
    
    print("\nCalculating RFM scores...")
    rfm_df = calculate_rfm(transactions_df)
    rfm_df = segment_customers(rfm_df)
    
    print("\nCalculating CLV...")
    clv_df = calculate_clv(transactions_df, customers_df)
    
    # Print Summary
    print("\n" + "="*50)
    print("CUSTOMER ANALYTICS SUMMARY")
    print("="*50)
    
    report = generate_summary_report(rfm_df, clv_df)
    for key, value in report.items():
        print(f"{key}: {value}")
    
    # Segment Distribution
    print("\n" + "="*50)
    print("CUSTOMER SEGMENTS")
    print("="*50)
    print(rfm_df['segment'].value_counts())
    
    # RFM Statistics
    print("\n" + "="*50)
    print("RFM STATISTICS")
    print("="*50)
    print(rfm_df[['recency', 'frequency', 'monetary']].describe())
    
    # Save data
    rfm_df.to_csv('customer_rfm_analysis.csv')
    clv_df.to_csv('customer_clv_analysis.csv')
    print("\nAnalysis data saved!")
    
    # Generate visualizations
    plot_segment_distribution(rfm_df)
    plt.savefig('segment_distribution.png', dpi=300, bbox_inches='tight')
    
    plot_rfm_heatmap(rfm_df)
    plt.savefig('rfm_heatmap.png', dpi=300, bbox_inches='tight')
    
    plot_clv_distribution(clv_df)
    plt.savefig('clv_distribution.png', dpi=300, bbox_inches='tight')
    
    print("Visualizations saved!")
