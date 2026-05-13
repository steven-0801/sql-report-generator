#!/usr/bin/env python3
"""
SQL Automated Report Generator
Generates HTML sales reports from SQLite database
"""

import argparse
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import os
import sys
from pathlib import Path

# 导入配置文件
try:
    from config import (
        DATABASE_PATH, QUERIES_DIR, TEMPLATES_DIR, OUTPUT_DIR,
        REPORT_TITLE, COMPANY_NAME, CHART_COLORS, CHART_SIZE, CHART_DPI
    )
    print("✅ Loaded configuration from config.py")
except ImportError:
    print("⚠️ config.py not found, using defaults")
    DATABASE_PATH = 'ecommerce_sales.db'
    QUERIES_DIR = Path(__file__).parent / 'queries'
    TEMPLATES_DIR = Path(__file__).parent / 'templates'
    OUTPUT_DIR = Path(__file__).parent / 'output'
    REPORT_TITLE = "Sales Performance Report"
    COMPANY_NAME = "E-Commerce Analytics"
    CHART_COLORS = {'primary': '#667eea'}
    CHART_SIZE = (12, 6)
    CHART_DPI = 150

# 尝试导入 Jinja2（如果没有则提示安装）
try:
    from jinja2 import Environment, FileSystemLoader
    from jinja2 import filters
except ImportError:
    print("Error: Jinja2 not installed. Run: pip install jinja2")
    sys.exit(1)

# 配置中文显示（适用于 macOS/Windows）
plt.rcParams['font.sans-serif'] = ['PingFang SC', 'SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")


def load_sql_query(query_path: str) -> str:
    """Load SQL query from file."""
    try:
        with open(query_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: Query file not found: {query_path}")
        sys.exit(1)


def execute_query(conn: sqlite3.Connection, query_path: str) -> pd.DataFrame:
    """Execute SQL query from file and return DataFrame."""
    sql = load_sql_query(query_path)
    return pd.read_sql_query(sql, conn)


def calculate_kpis(conn: sqlite3.Connection, start_date: str = None, end_date: str = None) -> dict:
    """Calculate KPI metrics."""
    
    # 如果没有指定日期范围，使用全部数据
    date_filter = ""
    if start_date and end_date:
        date_filter = f"WHERE order_date BETWEEN '{start_date}' AND '{end_date}'"
    
    # 总销售额
    query_total_revenue = f"""
    SELECT COALESCE(SUM(total_amount), 0) as total_revenue,
           COUNT(DISTINCT order_id) as total_orders,
           COALESCE(AVG(total_amount), 0) as avg_order_value
    FROM sales_orders
    {date_filter}
    """
    
    # 获取当前周期数据
    current_data = pd.read_sql_query(query_total_revenue, conn)
    
    # 计算环比增长（需要上一周期）
    if start_date and end_date:
        # 计算上一个周期
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        period_days = (end_dt - start_dt).days
        prev_end = start_dt - timedelta(days=1)
        prev_start = prev_end - timedelta(days=period_days)
        
        query_prev_revenue = f"""
        SELECT COALESCE(SUM(total_amount), 0) as prev_revenue
        FROM sales_orders
        WHERE order_date BETWEEN '{prev_start.strftime('%Y-%m-%d')}' AND '{prev_end.strftime('%Y-%m-%d')}'
        """
        prev_data = pd.read_sql_query(query_prev_revenue, conn)
        prev_revenue = prev_data['prev_revenue'].iloc[0]
        
        if prev_revenue > 0:
            revenue_growth = ((current_data['total_revenue'].iloc[0] - prev_revenue) / prev_revenue) * 100
        else:
            revenue_growth = 0
    else:
        revenue_growth = 0
    
    return {
        'total_revenue': current_data['total_revenue'].iloc[0],
        'total_orders': current_data['total_orders'].iloc[0],
        'avg_order_value': current_data['avg_order_value'].iloc[0],
        'revenue_growth': revenue_growth
    }


def generate_charts(conn: sqlite3.Connection, output_dir: str, start_date: str = None, end_date: str = None):
    """Generate charts and save as images."""
    
    # 设置图表样式
    sns.set_palette("husl")
    
    # 图表1：月度销售趋势
    query_monthly = """
    SELECT 
        month,
        SUM(total_amount) as total_sales
    FROM sales_orders
    WHERE month IS NOT NULL
    GROUP BY month
    ORDER BY month
    """
    monthly_data = pd.read_sql_query(query_monthly, conn)
    
    if len(monthly_data) > 0:
        plt.figure(figsize=(12, 6))
        bars = plt.bar(monthly_data['month'].astype(str), 
                       monthly_data['total_sales'] / 10000, 
                       color='steelblue', alpha=0.8)
        plt.title('Monthly Sales Trend', fontsize=16, fontweight='bold')
        plt.xlabel('Month', fontsize=12)
        plt.ylabel('Sales (10K)', fontsize=12)
        plt.grid(axis='y', alpha=0.3)
        
        # 在柱子上添加数值
        for bar, val in zip(bars, monthly_data['total_sales'] / 10000):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                     f'{val:.1f}K', ha='center', fontsize=9)
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'monthly_sales_chart.png'), 
                    dpi=150, bbox_inches='tight')
        plt.close()
    
    # 图表2：品类销售占比
    query_category = """
    SELECT 
        category,
        SUM(total_amount) as total_sales
    FROM sales_orders
    GROUP BY category
    ORDER BY total_sales DESC
    """
    category_data = pd.read_sql_query(query_category, conn)
    
    if len(category_data) > 0:
        plt.figure(figsize=(10, 8))
        colors = sns.color_palette("Set2", len(category_data))
        plt.pie(category_data['total_sales'], 
                labels=category_data['category'], 
                autopct='%1.1f%%',
                colors=colors,
                startangle=90)
        plt.title('Sales by Category', fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, 'category_pie_chart.png'), 
                    dpi=150, bbox_inches='tight')
        plt.close()


def generate_html_report(data: dict, output_dir: str, output_file: str, 
                         start_date: str = None, end_date: str = None):
    """Generate HTML report using Jinja2 template."""
    
    # 设置 Jinja2 环境
    template_dir = os.path.join(os.path.dirname(__file__), 'templates')
    if not os.path.exists(template_dir):
        print(f"Error: Template directory not found: {template_dir}")
        sys.exit(1)
    
    env = Environment(loader=FileSystemLoader(template_dir))
    
    # 添加自定义过滤器
    def format_currency(value):
        if value >= 1000000:
            return f'${value/1000000:.1f}M'
        elif value >= 1000:
            return f'${value/1000:.0f}K'
        else:
            return f'${value:,.0f}'
    
    def format_number(value):
        return f'{value:,.0f}'
    
    env.filters['format_currency'] = format_currency
    env.filters['format_number'] = format_number
    
    # 加载模板
    try:
        template = env.get_template('report_template.html')
    except Exception as e:
        print(f"Error loading template: {e}")
        sys.exit(1)
    
    # 准备数据
    context = {
        'start_date': start_date or 'All Time',
        'end_date': end_date or 'All Time',
        'generation_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'total_revenue': data['kpis']['total_revenue'],
        'total_orders': data['kpis']['total_orders'],
        'avg_order_value': data['kpis']['avg_order_value'],
        'revenue_growth': data['kpis']['revenue_growth'],
        'monthly_sales': data.get('monthly_sales', []),
        'category_data': data.get('category_data', []),
        'top_customers': data.get('top_customers', [])
    }
    
    # 渲染 HTML
    html_output = template.render(**context)
    
    # 输出目录
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # 保存 HTML 文件
    output_path = os.path.join(output_dir, output_file)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_output)
    
    print(f"✅ HTML report generated: {output_path}")
    return output_path


def send_email_report(report_path: str, to_email: str):
    """发送邮件报告（可选功能）"""
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        from email.mime.base import MIMEBase
        from email import encoders
        
        # 配置（需要替换为实际配置）
        SMTP_SERVER = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
        SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
        FROM_EMAIL = os.environ.get('FROM_EMAIL')
        FROM_PASSWORD = os.environ.get('FROM_PASSWORD')
        
        if not FROM_EMAIL or not FROM_PASSWORD:
            print("⚠️ Email not sent: No credentials configured")
            print("   Set environment variables: FROM_EMAIL, FROM_PASSWORD")
            return
        
        # 创建邮件
        msg = MIMEMultipart()
        msg['From'] = FROM_EMAIL
        msg['To'] = to_email
        msg['Subject'] = f"Sales Report - {datetime.now().strftime('%Y-%m-%d')}"
        
        # 邮件正文
        body = f"Please find attached the automated sales report.\n\nGenerated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\nAutomated Report Generator"
        msg.attach(MIMEText(body, 'plain'))
        
        # 添加附件
        with open(report_path, 'rb') as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', f'attachment; filename={os.path.basename(report_path)}')
            msg.attach(part)
        
        # 发送邮件
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(FROM_EMAIL, FROM_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ Email sent to {to_email}")
        
    except ImportError:
        print("⚠️ Email not sent: smtplib not available")
    except Exception as e:
        print(f"⚠️ Email not sent: {e}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='Generate automated sales report from SQLite database',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python report_generator.py --db ecommerce_sales.db
  python report_generator.py --db ecommerce_sales.db --start 2024-01-01 --end 2024-12-31
  python report_generator.py --db ecommerce_sales.db --output quarterly_report.html --email boss@company.com
        """
    )
    parser.add_argument('--db', '-d', type=str, required=True,
                       help='Path to SQLite database file')
    parser.add_argument('--start', '-s', type=str, default=None,
                       help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end', '-e', type=str, default=None,
                       help='End date (YYYY-MM-DD)')
    parser.add_argument('--output', '-o', type=str, default='sales_report.html',
                       help='Output HTML filename (default: sales_report.html)')
    parser.add_argument('--email', type=str, default=None,
                       help='Email address to send report (optional)')
    parser.add_argument('--output-dir', type=str, default='output',
                       help='Output directory (default: output)')
    
    args = parser.parse_args()
    
    # 检查数据库文件
    if not os.path.exists(args.db):
        print(f"Error: Database file not found: {args.db}")
        sys.exit(1)
    
    print("="*60)
    print("📊 SQL Automated Report Generator")
    print("="*60)
    print(f"Database: {args.db}")
    print(f"Period: {args.start or 'All Time'} to {args.end or 'All Time'}")
    print(f"Output: {args.output_dir}/{args.output}")
    print()
    
    # 连接数据库
    try:
        conn = sqlite3.connect(args.db)
        print("✅ Connected to database")
    except Exception as e:
        print(f"Error connecting to database: {e}")
        sys.exit(1)
    
    # 计算 KPI
    print("\n📊 Calculating KPIs...")
    kpis = calculate_kpis(conn, args.start, args.end)
    print(f"   Total Revenue: ${kpis['total_revenue']:,.2f}")
    print(f"   Total Orders: {kpis['total_orders']:,.0f}")
    print(f"   Avg Order Value: ${kpis['avg_order_value']:.2f}")
    print(f"   Revenue Growth: {kpis['revenue_growth']:.1f}%")
    
    # 执行查询
    print("\n🔍 Loading query data...")
    
    # 月度销售数据
    try:
        monthly_sales = execute_query(conn, 'queries/monthly_sales.sql')
        print(f"   ✅ monthly_sales: {len(monthly_sales)} rows")
    except Exception as e:
        print(f"   ⚠️ monthly_sales: {e}")
        monthly_sales = []
    
    # 品类数据
    try:
        category_data = execute_query(conn, 'queries/category_performance.sql')
        print(f"   ✅ category_performance: {len(category_data)} rows")
    except Exception as e:
        print(f"   ⚠️ category_performance: {e}")
        category_data = []
    
    # Top 客户
    try:
        top_customers = execute_query(conn, 'queries/top_customers.sql')
        print(f"   ✅ top_customers: {len(top_customers)} rows")
    except Exception as e:
        print(f"   ⚠️ top_customers: {e}")
        top_customers = []
    
    # 生成图表
    print("\n📈 Generating charts...")
    generate_charts(conn, args.output_dir, args.start, args.end)
    print("   ✅ Charts saved")
    
    # 准备报告数据
    report_data = {
        'kpis': kpis,
        'monthly_sales': monthly_sales.to_dict('records') if len(monthly_sales) > 0 else [],
        'category_data': category_data.to_dict('records') if len(category_data) > 0 else [],
        'top_customers': top_customers.to_dict('records') if len(top_customers) > 0 else []
    }
    
    # 生成 HTML 报告
    print("\n📄 Generating HTML report...")
    report_path = generate_html_report(report_data, args.output_dir, args.output, 
                                        args.start, args.end)
    
    # 发送邮件（可选）
    if args.email:
        print(f"\n📧 Sending email to {args.email}...")
        send_email_report(report_path, args.email)
    
    # 关闭数据库连接
    conn.close()
    
    print("\n" + "="*60)
    print("✅ Report generation complete!")
    print("="*60)
    print(f"\n📁 Report location: {report_path}")
    print(f"📊 Open in browser: file://{os.path.abspath(report_path)}")


if __name__ == '__main__':
    main()