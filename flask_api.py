from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import os
import json
from advanced_csv_analyzer import AdvancedCSVAnalyzer
import base64
import io
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure Flask
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'your-secret-key-here')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

@app.route('/')
def index():
    """Serve the main HTML page"""
    with open('index.html', 'r', encoding='utf-8') as f:
        return f.read()

@app.route('/api/upload-csv', methods=['POST'])
def upload_csv():
    """Handle CSV file upload and create client table"""
    try:
        # Get CSV content from request
        if 'csv_content' not in request.json:
            return jsonify({'error': 'No CSV content provided'}), 400
        
        csv_content = request.json['csv_content']
        client_name = request.json.get('client_name', None)
        
        # Initialize analyzer
        analyzer = AdvancedCSVAnalyzer()
        
        # Create client table
        success = analyzer.create_client_table(csv_content, client_name)
        
        if success:
            response = {
                'success': True,
                'message': f'CSV data uploaded successfully',
                'client_id': analyzer.client_id,
                'table_name': analyzer.table_name,
                'rows_count': len(analyzer.df) if analyzer.df is not None else 0
            }
        else:
            response = {
                'success': False,
                'message': 'Failed to upload CSV data'
            }
        
        analyzer.close_connection()
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze-elbow/<table_name>', methods=['GET'])
def analyze_elbow(table_name):
    """Perform Elbow Method analysis"""
    try:
        analyzer = AdvancedCSVAnalyzer()
        
        # Load client data
        if not analyzer.load_client_data(table_name):
            return jsonify({'error': 'Failed to load client data'}), 404
        
        # Perform elbow analysis
        max_clusters = int(request.args.get('max_clusters', 10))
        results = analyzer.elbow_method_analysis(max_clusters)
        
        if results:
            # Convert plot to base64 image
            plt.savefig('temp_elbow.png', dpi=150, bbox_inches='tight')
            
            with open('temp_elbow.png', 'rb') as img_file:
                img_base64 = base64.b64encode(img_file.read()).decode()
            
            # Clean up temp file
            os.remove('temp_elbow.png')
            
            response = {
                'success': True,
                'results': results,
                'plot_image': img_base64
            }
        else:
            response = {
                'success': False,
                'message': 'Failed to perform elbow analysis'
            }
        
        analyzer.close_connection()
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/perform-clustering/<table_name>', methods=['POST'])
def perform_clustering(table_name):
    """Perform K-Means clustering"""
    try:
        analyzer = AdvancedCSVAnalyzer()
        
        # Load client data
        if not analyzer.load_client_data(table_name):
            return jsonify({'error': 'Failed to load client data'}), 404
        
        # Get number of clusters from request
        n_clusters = request.json.get('n_clusters', None)
        
        # Perform clustering
        results = analyzer.perform_clustering(n_clusters)
        
        if results:
            # Convert numpy arrays to lists for JSON serialization
            cluster_summary = results['cluster_summary'].to_dict()
            
            response = {
                'success': True,
                'n_clusters': results['n_clusters'],
                'cluster_summary': cluster_summary,
                'total_customers': len(results['customer_data'])
            }
        else:
            response = {
                'success': False,
                'message': 'Failed to perform clustering'
            }
        
        analyzer.close_connection()
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get-client-tables', methods=['GET'])
def get_client_tables():
    """Get list of all client tables"""
    try:
        analyzer = AdvancedCSVAnalyzer()
        tables = analyzer.get_client_tables()
        
        # Get table info
        table_info = []
        for table in tables:
            if analyzer.load_client_data(table):
                info = {
                    'table_name': table,
                    'rows_count': len(analyzer.df),
                    'columns': list(analyzer.df.columns),
                    'client_id': analyzer.df['client_id'].iloc[0] if 'client_id' in analyzer.df.columns else 'unknown'
                }
                table_info.append(info)
        
        analyzer.close_connection()
        return jsonify({'tables': table_info})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/get-business-insights/<table_name>', methods=['GET'])
def get_business_insights(table_name):
    """Get business insights for a client table"""
    try:
        analyzer = AdvancedCSVAnalyzer()
        
        # Load client data
        if not analyzer.load_client_data(table_name):
            return jsonify({'error': 'Failed to load client data'}), 404
        
        # Perform clustering to get insights
        clustering_results = analyzer.perform_clustering()
        
        if clustering_results:
            cluster_summary = clustering_results['cluster_summary']
            insights = []
            
            for cluster_id in range(clustering_results['n_clusters']):
                cluster_data = cluster_summary.loc[cluster_id]
                
                # Get top and bottom features
                high_features = cluster_data.nlargest(3).to_dict()
                low_features = cluster_data.nsmallest(3).to_dict()
                
                # Generate recommendations
                recommendations = []
                if any('spent' in col or 'price' in col for col in cluster_data.index):
                    if cluster_data.max() == cluster_data[cluster_data.idxmax()]:
                        recommendations = [
                            "VIP treatment - premium offers and exclusive deals",
                            "Personal account manager assignment",
                            "Early access to new products"
                        ]
                    elif cluster_data.min() == cluster_data[cluster_data.idxmin()]:
                        recommendations = [
                            "Entry-level promotions and discounts",
                            "Educational content about product benefits",
                            "Welcome bonus campaigns"
                        ]
                    else:
                        recommendations = [
                            "Targeted mid-tier promotions",
                            "Loyalty program enrollment",
                            "Cross-selling opportunities"
                        ]
                
                insight = {
                    'cluster_id': cluster_id,
                    'high_features': high_features,
                    'low_features': low_features,
                    'recommendations': recommendations,
                    'customer_count': len(clustering_results['customer_data'][
                        clustering_results['customer_data']['cluster'] == cluster_id
                    ])
                }
                insights.append(insight)
            
            response = {
                'success': True,
                'insights': insights,
                'total_clusters': clustering_results['n_clusters']
            }
        else:
            response = {
                'success': False,
                'message': 'Failed to generate insights'
            }
        
        analyzer.close_connection()
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/database-status', methods=['GET'])
def database_status():
    """Check database connection status"""
    try:
        analyzer = AdvancedCSVAnalyzer()
        if analyzer.conn:
            analyzer.close_connection()
            return jsonify({'status': 'connected', 'message': 'Database connection successful'})
        else:
            return jsonify({'status': 'disconnected', 'message': 'Database connection failed'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

# Error handlers
@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 16MB.'}), 413

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("🚀 Starting Flask API Server...")
    print("📊 Advanced CSV Analytics with Database & Machine Learning")
    print("🌐 Access your tool at: http://localhost:5000")
    print("📡 API endpoints available:")
    print("   • POST /api/upload-csv - Upload CSV and create client table")
    print("   • GET /api/analyze-elbow/<table_name> - Perform Elbow Method analysis")
    print("   • POST /api/perform-clustering/<table_name> - Perform K-Means clustering")
    print("   • GET /api/get-client-tables - Get all client tables")
    print("   • GET /api/get-business-insights/<table_name> - Get business insights")
    print("   • GET /api/database-status - Check database connection")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
