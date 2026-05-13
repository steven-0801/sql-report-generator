"""
Configuration file for SQL Automated Report Generator
Copy this file as config.py and update with your settings
"""

import os
from pathlib import Path

# ============================================================
# 数据库配置
# ============================================================

# 数据库文件路径（可以是相对路径或绝对路径）
DATABASE_PATH = os.environ.get('DB_PATH', 'ecommerce_sales.db')

# 查询文件目录
QUERIES_DIR = Path(__file__).parent / 'queries'

# 模板文件目录
TEMPLATES_DIR = Path(__file__).parent / 'templates'

# 输出目录
OUTPUT_DIR = Path(__file__).parent / 'output'

# ============================================================
# 报告配置
# ============================================================

# 报告标题
REPORT_TITLE = "Sales Performance Report"

# 公司名称
COMPANY_NAME = "E-Commerce Analytics"

# 报告语言
LANGUAGE = "en"  # 'en' or 'zh'

# 默认输出文件名
DEFAULT_OUTPUT_FILENAME = "sales_report.html"

# ============================================================
# 图表配置
# ============================================================

# 图表配色方案
CHART_COLORS = {
    'primary': '#667eea',
    'secondary': '#764ba2', 
    'success': '#10b981',
    'danger': '#ef4444',
    'warning': '#f59e0b',
    'info': '#3b82f6'
}

# 图表尺寸（英寸）
CHART_SIZE = (12, 6)

# 图表分辨率（DPI）
CHART_DPI = 150

# ============================================================
# 邮件配置（可选）
# ============================================================

# SMTP 服务器配置（使用环境变量更安全）
SMTP_CONFIG = {
    'server': os.environ.get('SMTP_SERVER', 'smtp.gmail.com'),
    'port': int(os.environ.get('SMTP_PORT', 587)),
    'username': os.environ.get('SMTP_USERNAME'),
    'password': os.environ.get('SMTP_PASSWORD'),
    'from_email': os.environ.get('FROM_EMAIL')
}

# 默认收件人（多个用逗号分隔）
DEFAULT_RECIPIENTS = os.environ.get('REPORT_RECIPIENTS', '').split(',')

# ============================================================
# 日志配置
# ============================================================

# 日志级别
LOG_LEVEL = "INFO"

# 日志文件路径
LOG_FILE = Path(__file__).parent / 'logs' / 'report_generator.log'

# ============================================================
# 辅助函数
# ============================================================

def get_config_summary():
    """打印配置摘要（用于调试）"""
    print("="*50)
    print("Configuration Summary")
    print("="*50)
    print(f"Database: {DATABASE_PATH}")
    print(f"Queries directory: {QUERIES_DIR}")
    print(f"Templates directory: {TEMPLATES_DIR}")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Report title: {REPORT_TITLE}")
    print("="*50)


# 如果是直接运行此文件，显示配置摘要
if __name__ == '__main__':
    get_config_summary()