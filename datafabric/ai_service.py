import requests
import json
import re
from django.db import connection
from typing import Dict, Any

class AIAnalyticsService:
    """Service to handle AI-powered SQL generation and query execution"""
    
    def __init__(self):
        self.api_key = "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   "  # Replace with your key
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"
        
        # Database schema for context
        self.schema_context = """
        Database Schema:
        1. customers: unique_id (PK), name, email, phone_number, address, gender
        2. orders: order_id (PK), unique_id (FK to customers), orders_ordered, category, quantity, money_paid
        3. product: product_id (PK), product_name, category, price, stock_quantity, brand
        4. payment: payment_id (PK), order_id (FK to orders), payment_method, payment_date, payment_status, transaction_amount
        5. delivery: delivery_id (PK), order_id (FK to orders), shipping_address, shipping_date, delivery_date, delivery_status, carrier
        6. review: review_id (PK), customer_id (FK to customers), product_id (FK to product), rating, review_text, review_date
        7. customer_activity: activity_id (PK), customer_id (FK to customers), activity_type, activity_timestamp, page_visited, session_duration
        8. supplier: supplier_id (PK), supplier_name, contact_email, phone_number, address
        9. inventory: inventory_id (PK), product_id (FK to product), supplier_id (FK to supplier), quantity_available, last_updated
        """
    
    def generate_sql(self, user_question: str) -> str:
        """Use AI to generate SQL from natural language"""
        
        prompt = f"""You are a PostgreSQL expert. Given this database schema:
        
{self.schema_context}

Generate ONLY a valid PostgreSQL SELECT query (read-only) for this question:
"{user_question}"

Rules:
- Return ONLY the SQL query, no explanations
- Use proper JOINs when needed
- Include appropriate WHERE, GROUP BY, ORDER BY clauses
- Limit results to 100 rows max
- No INSERT, UPDATE, DELETE, or DROP statements
- Use PostgreSQL syntax

SQL Query:"""

        try:
            response = requests.post(
                url=self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                data=json.dumps({
                    "model": "nvidia/nemotron-nano-12b-v2-vl:free",
                    "messages": [{"role": "user", "content": prompt}]
                }),
                timeout=30
            )
            
            response.raise_for_status()
            result = response.json()
            
            sql_query = result['choices'][0]['message']['content'].strip()
            
            # Clean up the SQL (remove markdown formatting if present)
            sql_query = re.sub(r'```sql\s*', '', sql_query)
            sql_query = re.sub(r'```\s*$', '', sql_query)
            sql_query = sql_query.strip()
            
            return sql_query
            
        except Exception as e:
            raise Exception(f"AI SQL generation failed: {str(e)}")
    
    def execute_query(self, sql_query: str) -> Dict[str, Any]:
        """Execute SQL query safely and return results"""
        
        # Security check: only allow SELECT statements
        if not sql_query.strip().upper().startswith('SELECT'):
            raise ValueError("Only SELECT queries are allowed")
        
        # Check for dangerous keywords
        dangerous_keywords = ['INSERT', 'UPDATE', 'DELETE', 'DROP', 'ALTER', 'CREATE', 'TRUNCATE']
        sql_upper = sql_query.upper()
        for keyword in dangerous_keywords:
            if keyword in sql_upper:
                raise ValueError(f"Query contains forbidden keyword: {keyword}")
        
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql_query)
                columns = [col[0] for col in cursor.description]
                results = cursor.fetchall()
                
                # Convert to list of dictionaries
                data = [dict(zip(columns, row)) for row in results]
                
                return {
                    'success': True,
                    'columns': columns,
                    'data': data,
                    'row_count': len(data),
                    'sql_query': sql_query
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'sql_query': sql_query
            }
    
    def generate_insight(self, user_question: str, query_result: Dict[str, Any]) -> str:
        """Generate natural language insight from query results"""
        
        if not query_result['success']:
            return f"Query execution failed: {query_result['error']}"
        
        # Prepare data summary
        data_summary = json.dumps(query_result['data'][:5], default=str)  # First 5 rows
        
        prompt = f"""Based on this data analysis:

User Question: "{user_question}"

Query Results (first 5 rows): {data_summary}
Total Rows: {query_result['row_count']}

Provide a concise, insightful summary in 2-3 sentences that directly answers the user's question. Focus on key findings and actionable insights."""

        try:
            response = requests.post(
                url=self.api_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                data=json.dumps({
                    "model": "minimax/minimax-m2:free",
                    "messages": [{"role": "user", "content": prompt}]
                }),
                timeout=30
            )
            
            response.raise_for_status()
            result = response.json()
            insight = result['choices'][0]['message']['content'].strip()
            
            return insight
            
        except Exception as e:
            return f"Insight generation failed: {str(e)}"
    
    def analyze(self, user_question: str) -> Dict[str, Any]:
        """Complete analysis pipeline: question -> SQL -> execute -> insight"""
        
        try:
            # Step 1: Generate SQL
            sql_query = self.generate_sql(user_question)
            
            # Step 2: Execute query
            query_result = self.execute_query(sql_query)
            
            # Step 3: Generate insight
            if query_result['success']:
                insight = self.generate_insight(user_question, query_result)
                query_result['insight'] = insight
            
            return query_result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
