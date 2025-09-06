# 🧠 Advanced CSV Analytics Setup Guide
## Database Storage + Machine Learning + Business Insights

This guide will help you set up the advanced features including PostgreSQL database storage, K-Means clustering, and automated business insights generation.

---

## 🚀 Quick Start

### 1. Install Database Dependencies

```bash
pip install -r database_requirements.txt
```

### 2. Set Up PostgreSQL Database

#### Option A: Local PostgreSQL Installation

**Windows:**
1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Install with default settings
3. Remember your password for the `postgres` user

**Mac:**
```bash
brew install postgresql
brew services start postgresql
```

**Linux (Ubuntu):**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

#### Option B: Docker PostgreSQL (Recommended)

```bash
# Run PostgreSQL in Docker
docker run --name csv-analytics-db \
  -e POSTGRES_DB=csv_analytics \
  -e POSTGRES_USER=csv_user \
  -e POSTGRES_PASSWORD=your_password \
  -p 5432:5432 \
  -d postgres:13
```

### 3. Configure Environment

Create `.env` file:
```bash
cp .env.example .env
```

Edit `.env` with your database credentials:
```env
DB_NAME=csv_analytics
DB_USER=csv_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

FLASK_SECRET_KEY=your-secret-key-here
FLASK_DEBUG=True
```

### 4. Start the Advanced Analytics Server

```bash
python flask_api.py
```

### 5. Open Advanced Interface

Visit: http://localhost:5000

---

## 🎯 Features Overview

### 📊 **Database Storage**
- **Automatic table creation** for each client's CSV data
- **Unique client IDs** generated from content hash + timestamp
- **Metadata tracking** (upload time, client info, row IDs)
- **Data persistence** across sessions

### 🧠 **Machine Learning Analysis**
- **Elbow Method** for optimal cluster determination
- **K-Means Clustering** with automatic feature scaling
- **Customer behavior analysis** with aggregation
- **Visual cluster analysis** with matplotlib plots

### 💡 **Business Insights**
- **Automated customer segmentation**
- **Targeted marketing recommendations**
- **Feature importance analysis**
- **Actionable business strategies**

---

## 🔧 Advanced Usage

### Python API Usage

```python
from advanced_csv_analyzer import AdvancedCSVAnalyzer

# Initialize analyzer
analyzer = AdvancedCSVAnalyzer()

# Upload CSV and create client table
csv_content = """user_id,total_spent,purchases,region
1001,2500.50,15,North
1002,890.25,8,South"""

analyzer.create_client_table(csv_content, "chocolate_sales_2024")

# Perform Elbow Method analysis
elbow_results = analyzer.elbow_method_analysis(max_clusters=10)

# Perform clustering
clustering_results = analyzer.perform_clustering(n_clusters=4)

# Generate business insights
analyzer.generate_business_insights(clustering_results)

# Close connection
analyzer.close_connection()
```

### Web API Endpoints

#### Upload CSV to Database
```bash
curl -X POST http://localhost:5000/api/upload-csv \
  -H "Content-Type: application/json" \
  -d '{
    "csv_content": "user_id,spent,purchases\n1001,2500,15",
    "client_name": "chocolate_sales"
  }'
```

#### Perform Elbow Analysis
```bash
curl http://localhost:5000/api/analyze-elbow/client_chocolate_sales?max_clusters=8
```

#### Get Business Insights
```bash
curl http://localhost:5000/api/get-business-insights/client_chocolate_sales
```

---

## 📈 Understanding Your Results

### 🔍 **Elbow Method Chart**
- **X-axis:** Number of clusters (k)
- **Y-axis:** Inertia (Within-Cluster Sum of Squares)
- **Elbow Point:** Where the curve bends - optimal cluster count
- **Interpretation:** Choose k where adding more clusters doesn't significantly improve grouping

### 🎯 **Clustering Results**
- **Cluster Summary:** Average values for each customer segment
- **Customer Count:** Number of customers in each cluster
- **Feature Analysis:** Which characteristics define each group

### 💡 **Business Insights**
- **High-Value Customers:** Premium offers, VIP treatment
- **Mid-Tier Customers:** Loyalty programs, cross-selling
- **Entry-Level Customers:** Discounts, educational content

---

## 🛠️ Troubleshooting

### Database Connection Issues

**Error:** `psycopg2.OperationalError: could not connect to server`

**Solutions:**
1. Check if PostgreSQL is running:
   ```bash
   # Check status
   sudo systemctl status postgresql  # Linux
   brew services list | grep postgres  # Mac
   ```

2. Verify connection details in `.env` file
3. Test connection manually:
   ```bash
   psql -h localhost -U csv_user -d csv_analytics
   ```

### Import Errors

**Error:** `ModuleNotFoundError: No module named 'psycopg2'`

**Solution:**
```bash
pip install psycopg2-binary
# or
pip install -r database_requirements.txt
```

### Memory Issues with Large Files

**Error:** `MemoryError` during clustering

**Solutions:**
1. Reduce `max_clusters` parameter
2. Sample your data before clustering:
   ```python
   df_sample = df.sample(n=10000)  # Use 10k rows
   ```

### Flask API Not Starting

**Error:** `Address already in use`

**Solution:**
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9
# Or use different port
python flask_api.py --port 5001
```

---

## 📊 Example Use Cases

### 🍫 **Chocolate Sales Analysis**
```python
# Your chocolate sales CSV structure
csv_content = """
customer_id,total_spent,orders,avg_order,region,favorite_type
C001,450.75,12,37.56,North,Dark
C002,890.20,25,35.61,South,Milk
C003,1200.50,18,66.69,East,White
"""

# Results in customer segments like:
# - Premium Chocolate Lovers (high spend, dark chocolate)
# - Frequent Buyers (many orders, milk chocolate)  
# - Occasional Treats (low frequency, white chocolate)
```

### 🛒 **E-commerce Customer Segmentation**
```python
# E-commerce data structure
csv_content = """
user_id,total_revenue,num_purchases,avg_basket,days_since_last,category_preference
U001,2500.50,15,166.70,5,Electronics
U002,890.25,8,111.28,30,Clothing
"""

# Results in segments like:
# - VIP Customers (high revenue, frequent purchases)
# - At-Risk Customers (high value, long time since last purchase)
# - New Customers (low purchase history, recent activity)
```

---

## 🎓 Learning Resources

### Machine Learning Concepts
- **K-Means Clustering:** Groups similar customers together
- **Elbow Method:** Finds optimal number of customer segments
- **Feature Scaling:** Ensures all metrics are weighted equally
- **Inertia (WCSS):** Measures how tightly grouped clusters are

### Business Applications
- **Customer Segmentation:** Group customers by behavior
- **Targeted Marketing:** Different offers for different segments
- **Retention Strategies:** Identify at-risk customers
- **Product Recommendations:** Based on cluster preferences

### SQL & Database
- **Table Creation:** Automatic schema detection from CSV
- **Data Types:** Numeric, text, timestamp handling
- **Indexing:** Automatic primary keys and client IDs
- **Persistence:** Data survives server restarts

---

## 🚀 Next Steps

1. **Upload your chocolate sales CSV** using the web interface
2. **Analyze with Elbow Method** to find optimal customer segments
3. **Perform K-Means clustering** to group customers
4. **Review business insights** for marketing strategies
5. **Export results** for your marketing team

---

## 💡 Pro Tips

### Data Preparation
- **Clean your CSV:** Remove empty rows, fix column names
- **Include customer IDs:** For proper aggregation
- **Numeric features:** Ensure spending, quantities are numbers
- **Categorical data:** Regions, product types for grouping

### Optimal Results
- **Minimum 50 customers** for meaningful clustering
- **3-8 clusters** typically work best for business use
- **Multiple features:** Combine spending, frequency, recency
- **Regular analysis:** Re-run monthly for updated insights

### Business Implementation
- **Start small:** Test with one customer segment
- **Measure results:** Track campaign performance by cluster
- **Iterate:** Refine segments based on business outcomes
- **Automate:** Set up regular analysis schedules

---

**🎉 You're now ready to transform your CSV data into actionable business intelligence!**

For support, check the troubleshooting section or review the example code in `advanced_csv_analyzer.py`.
