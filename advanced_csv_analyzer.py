import os
import pandas as pd
import psycopg2
import numpy as np
from dotenv import load_dotenv
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import hashlib
import json

class AdvancedCSVAnalyzer:
    def __init__(self, env_path=".env"):
        """Initialize the advanced CSV analyzer with database connectivity"""
        load_dotenv(dotenv_path=env_path)
        self.conn = None
        self.client_id = None
        self.table_name = None
        self.df = None
        self.connect_database()
    
    def connect_database(self):
        """Connect to PostgreSQL database"""
        try:
            self.conn = psycopg2.connect(
                dbname=os.getenv("DB_NAME", "csv_analytics").strip(),
                user=os.getenv("DB_USER", "postgres").strip(),
                password=os.getenv("DB_PASSWORD", "").strip(),
                host=os.getenv("DB_HOST", "localhost").strip(),
                port=os.getenv("DB_PORT", "5432").strip(),
            )
            print("✅ Database connection established")
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            print("💡 Make sure PostgreSQL is running and .env file is configured")
    
    def generate_client_id(self, csv_content):
        """Generate unique client ID based on CSV content"""
        content_hash = hashlib.md5(csv_content.encode()).hexdigest()[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"client_{timestamp}_{content_hash}"
    
    def create_client_table(self, csv_content, client_name=None):
        """Create a table for the client's CSV data"""
        if not self.conn:
            print("❌ No database connection")
            return False
        
        try:
            # Generate client ID and table name
            self.client_id = client_name or self.generate_client_id(csv_content)
            self.table_name = f"client_{self.client_id.replace('-', '_').lower()}"
            
            # Parse CSV to determine column structure
            df_sample = pd.read_csv(pd.StringIO(csv_content), nrows=5)
            
            # Create table schema based on data types
            columns_sql = []
            for col, dtype in df_sample.dtypes.items():
                col_clean = col.strip().replace(' ', '_').replace('-', '_').lower()
                if pd.api.types.is_numeric_dtype(dtype):
                    columns_sql.append(f'"{col_clean}" NUMERIC')
                elif pd.api.types.is_datetime64_any_dtype(dtype):
                    columns_sql.append(f'"{col_clean}" TIMESTAMP')
                else:
                    columns_sql.append(f'"{col_clean}" TEXT')
            
            # Add metadata columns
            columns_sql.extend([
                'upload_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP',
                'client_id TEXT',
                'row_id SERIAL PRIMARY KEY'
            ])
            
            with self.conn.cursor() as cur:
                # Drop table if exists
                cur.execute(f'DROP TABLE IF EXISTS "{self.table_name}";')
                
                # Create new table
                create_sql = f'''
                    CREATE TABLE "{self.table_name}" (
                        {', '.join(columns_sql)}
                    );
                '''
                cur.execute(create_sql)
                
                # Insert data
                df_full = pd.read_csv(pd.StringIO(csv_content))
                df_full.columns = [col.strip().replace(' ', '_').replace('-', '_').lower() 
                                 for col in df_full.columns]
                df_full['client_id'] = self.client_id
                
                # Convert DataFrame to SQL insert
                for _, row in df_full.iterrows():
                    placeholders = ', '.join(['%s'] * len(row))
                    columns = ', '.join([f'"{col}"' for col in row.index])
                    insert_sql = f'INSERT INTO "{self.table_name}" ({columns}) VALUES ({placeholders})'
                    cur.execute(insert_sql, tuple(row.values))
                
                self.conn.commit()
                print(f"✅ Created table '{self.table_name}' with {len(df_full)} rows")
                
                # Store DataFrame for analysis
                self.df = df_full
                return True
                
        except Exception as e:
            print(f"❌ Error creating client table: {e}")
            if self.conn:
                self.conn.rollback()
            return False
    
    def load_client_data(self, table_name):
        """Load existing client data from database"""
        if not self.conn:
            print("❌ No database connection")
            return False
        
        try:
            self.table_name = table_name
            query = f'SELECT * FROM "{table_name}"'
            self.df = pd.read_sql(query, self.conn)
            print(f"✅ Loaded {len(self.df)} rows from table '{table_name}'")
            return True
        except Exception as e:
            print(f"❌ Error loading client data: {e}")
            return False
    
    def get_client_tables(self):
        """Get list of all client tables"""
        if not self.conn:
            return []
        
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name LIKE 'client_%'
                """)
                tables = [row[0] for row in cur.fetchall()]
                return tables
        except Exception as e:
            print(f"❌ Error getting client tables: {e}")
            return []
    
    def analyze_customer_behavior(self):
        """Analyze customer behavior for clustering"""
        if self.df is None:
            print("❌ No data loaded")
            return None
        
        # Look for common e-commerce columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Remove metadata columns
        numeric_cols = [col for col in numeric_cols if col not in ['row_id', 'client_id']]
        
        if len(numeric_cols) < 2:
            print("❌ Need at least 2 numeric columns for clustering analysis")
            return None
        
        print(f"📊 Found numeric columns for analysis: {numeric_cols}")
        
        # Create customer aggregation if we have user/customer ID
        user_cols = [col for col in self.df.columns if 'user' in col.lower() or 'customer' in col.lower() or 'client' in col.lower()]
        
        if user_cols and len(user_cols) > 0:
            user_col = user_cols[0]
            print(f"👤 Using '{user_col}' as customer identifier")
            
            # Aggregate by customer
            agg_dict = {}
            for col in numeric_cols:
                if 'price' in col.lower() or 'amount' in col.lower() or 'revenue' in col.lower():
                    agg_dict[col] = ['sum', 'mean', 'count']
                else:
                    agg_dict[col] = ['sum', 'mean']
            
            df_customers = self.df.groupby(user_col).agg(agg_dict).reset_index()
            df_customers.columns = [f"{col[0]}_{col[1]}" if col[1] else col[0] for col in df_customers.columns]
            
        else:
            print("📊 No customer ID found, using raw data for clustering")
            df_customers = self.df[numeric_cols].copy()
        
        return df_customers
    
    def elbow_method_analysis(self, max_clusters=10):
        """Perform Elbow Method analysis for optimal cluster count"""
        df_customers = self.analyze_customer_behavior()
        
        if df_customers is None:
            return None
        
        # Prepare features for clustering
        numeric_cols = df_customers.select_dtypes(include=[np.number]).columns.tolist()
        X = df_customers[numeric_cols].fillna(0)
        
        # Scale the features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Calculate inertias for different cluster counts
        cluster_range = range(2, min(max_clusters + 1, len(X) // 2))
        inertias = []
        
        print(f"🔍 Testing cluster counts: {list(cluster_range)}")
        
        for k in cluster_range:
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            kmeans.fit(X_scaled)
            inertias.append(kmeans.inertia_)
        
        # Create the elbow plot
        plt.figure(figsize=(12, 8))
        
        # Main elbow plot
        plt.subplot(2, 2, 1)
        plt.plot(cluster_range, inertias, marker='o', linewidth=2, markersize=8)
        plt.title("🔍 Elbow Method for Optimal Clusters", fontsize=14, fontweight='bold')
        plt.xlabel("Number of Clusters (k)")
        plt.ylabel("Inertia (WCSS)")
        plt.grid(True, alpha=0.3)
        
        # Find elbow point (simple method)
        if len(inertias) >= 3:
            # Calculate rate of change
            rates = []
            for i in range(1, len(inertias)):
                rate = inertias[i-1] - inertias[i]
                rates.append(rate)
            
            # Find the elbow (where rate of improvement slows down significantly)
            if len(rates) >= 2:
                elbow_idx = 0
                max_diff = 0
                for i in range(1, len(rates)):
                    diff = rates[i-1] - rates[i]
                    if diff > max_diff:
                        max_diff = diff
                        elbow_idx = i
                
                optimal_k = list(cluster_range)[elbow_idx]
                plt.axvline(x=optimal_k, color='red', linestyle='--', alpha=0.7)
                plt.text(optimal_k, max(inertias) * 0.8, f'Optimal k = {optimal_k}', 
                        rotation=90, verticalalignment='bottom', color='red', fontweight='bold')
        
        # Feature importance plot
        plt.subplot(2, 2, 2)
        feature_importance = np.std(X_scaled, axis=0)
        plt.bar(range(len(numeric_cols)), feature_importance)
        plt.title("📊 Feature Importance (Standard Deviation)")
        plt.xlabel("Features")
        plt.ylabel("Standard Deviation")
        plt.xticks(range(len(numeric_cols)), [col[:10] + '...' if len(col) > 10 else col for col in numeric_cols], rotation=45)
        
        # Data distribution
        plt.subplot(2, 2, 3)
        plt.hist(X_scaled.flatten(), bins=30, alpha=0.7, color='skyblue')
        plt.title("📈 Scaled Data Distribution")
        plt.xlabel("Scaled Values")
        plt.ylabel("Frequency")
        
        # Cluster analysis summary
        plt.subplot(2, 2, 4)
        plt.text(0.1, 0.8, f"📋 Analysis Summary", fontsize=12, fontweight='bold', transform=plt.gca().transAxes)
        plt.text(0.1, 0.7, f"• Dataset: {len(df_customers)} records", transform=plt.gca().transAxes)
        plt.text(0.1, 0.6, f"• Features: {len(numeric_cols)}", transform=plt.gca().transAxes)
        plt.text(0.1, 0.5, f"• Cluster range: {min(cluster_range)}-{max(cluster_range)}", transform=plt.gca().transAxes)
        plt.text(0.1, 0.4, f"• Table: {self.table_name}", transform=plt.gca().transAxes)
        plt.text(0.1, 0.3, f"• Client: {self.client_id}", transform=plt.gca().transAxes)
        plt.axis('off')
        
        plt.tight_layout()
        plt.savefig(f'elbow_analysis_{self.client_id}.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return {
            'cluster_range': list(cluster_range),
            'inertias': inertias,
            'features': numeric_cols,
            'data_shape': X.shape,
            'optimal_k': optimal_k if 'optimal_k' in locals() else None
        }
    
    def perform_clustering(self, n_clusters=None):
        """Perform K-Means clustering with specified number of clusters"""
        df_customers = self.analyze_customer_behavior()
        
        if df_customers is None:
            return None
        
        # If no clusters specified, use elbow method
        if n_clusters is None:
            elbow_results = self.elbow_method_analysis()
            n_clusters = elbow_results.get('optimal_k', 4)
        
        # Prepare features
        numeric_cols = df_customers.select_dtypes(include=[np.number]).columns.tolist()
        X = df_customers[numeric_cols].fillna(0)
        
        # Scale features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Perform clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(X_scaled)
        
        # Add cluster labels to data
        df_customers['cluster'] = clusters
        
        # Analyze clusters
        cluster_summary = df_customers.groupby('cluster')[numeric_cols].mean()
        
        print(f"🎯 Clustering Results:")
        print(f"   • {n_clusters} clusters created")
        print(f"   • {len(df_customers)} customers analyzed")
        print("\n📊 Cluster Summary:")
        print(cluster_summary)
        
        # Save results to database
        self.save_clustering_results(df_customers, cluster_summary, n_clusters)
        
        return {
            'clusters': clusters,
            'customer_data': df_customers,
            'cluster_summary': cluster_summary,
            'n_clusters': n_clusters
        }
    
    def save_clustering_results(self, df_customers, cluster_summary, n_clusters):
        """Save clustering results to database"""
        if not self.conn:
            return
        
        try:
            # Create clustering results table
            results_table = f"{self.table_name}_clustering_results"
            
            with self.conn.cursor() as cur:
                # Drop existing results table
                cur.execute(f'DROP TABLE IF EXISTS "{results_table}";')
                
                # Create results table
                cur.execute(f'''
                    CREATE TABLE "{results_table}" (
                        analysis_id SERIAL PRIMARY KEY,
                        client_id TEXT,
                        n_clusters INTEGER,
                        cluster_summary JSONB,
                        analysis_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                ''')
                
                # Insert results
                cur.execute(f'''
                    INSERT INTO "{results_table}" (client_id, n_clusters, cluster_summary)
                    VALUES (%s, %s, %s)
                ''', (self.client_id, n_clusters, cluster_summary.to_json()))
                
                self.conn.commit()
                print(f"✅ Clustering results saved to '{results_table}'")
                
        except Exception as e:
            print(f"❌ Error saving clustering results: {e}")
    
    def generate_business_insights(self, clustering_results):
        """Generate business insights from clustering results"""
        if not clustering_results:
            return
        
        cluster_summary = clustering_results['cluster_summary']
        n_clusters = clustering_results['n_clusters']
        
        print("\n" + "="*60)
        print("🧠 BUSINESS INSIGHTS & RECOMMENDATIONS")
        print("="*60)
        
        for cluster_id in range(n_clusters):
            cluster_data = cluster_summary.loc[cluster_id]
            print(f"\n🎯 CLUSTER {cluster_id} PROFILE:")
            
            # Analyze cluster characteristics
            high_value_features = cluster_data.nlargest(3)
            low_value_features = cluster_data.nsmallest(3)
            
            print(f"   📈 Highest metrics:")
            for feature, value in high_value_features.items():
                print(f"      • {feature}: {value:.2f}")
            
            print(f"   📉 Lowest metrics:")
            for feature, value in low_value_features.items():
                print(f"      • {feature}: {value:.2f}")
            
            # Generate recommendations
            print(f"   💡 Recommended Actions:")
            if 'total_spent' in cluster_data.index or any('price' in col for col in cluster_data.index):
                if cluster_data.max() == cluster_data[cluster_data.idxmax()]:
                    print(f"      • VIP treatment - premium offers and exclusive deals")
                    print(f"      • Personal account manager assignment")
                elif cluster_data.min() == cluster_data[cluster_data.idxmin()]:
                    print(f"      • Entry-level promotions and discounts")
                    print(f"      • Educational content about product benefits")
                else:
                    print(f"      • Targeted mid-tier promotions")
                    print(f"      • Loyalty program enrollment")
        
        print("\n" + "="*60)
    
    def close_connection(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("✅ Database connection closed")

def main():
    """Example usage of the Advanced CSV Analyzer"""
    print("🚀 Advanced CSV Analyzer with Database & Machine Learning")
    print("="*60)
    
    # Initialize analyzer
    analyzer = AdvancedCSVAnalyzer()
    
    # Example: Load CSV content (in real app, this comes from web upload)
    sample_csv = """user_id,total_spent,num_purchases,avg_basket,region
1001,2500.50,15,166.70,North
1002,890.25,8,111.28,South
1003,3200.75,22,145.49,East
1004,1200.00,10,120.00,West
1005,4500.80,35,128.59,North
1006,750.25,5,150.05,South
1007,2800.90,18,155.61,East
1008,1800.45,12,150.04,West"""
    
    # Create client table
    if analyzer.create_client_table(sample_csv, "chocolate_sales_demo"):
        
        # Perform elbow method analysis
        print("\n🔍 Performing Elbow Method Analysis...")
        elbow_results = analyzer.elbow_method_analysis()
        
        # Perform clustering
        print("\n🎯 Performing K-Means Clustering...")
        clustering_results = analyzer.perform_clustering()
        
        # Generate business insights
        if clustering_results:
            analyzer.generate_business_insights(clustering_results)
    
    # Close connection
    analyzer.close_connection()

if __name__ == "__main__":
    main()
