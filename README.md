# SQL Automated Report Generator

A Python-based tool that automatically generates HTML sales reports from SQLite databases.

## 🎯 What It Does

- Connects to a SQLite database
- Executes predefined SQL queries
- Generates charts and visualizations
- Produces a professional HTML report
- Supports date-range filtering via command line

## 🚀 Quick Start

### Prerequisites

```bash
pip install -r requirements.txt
```

Basic Usage
```bash
python report_generator.py --db ecommerce_sales.db
```

With Date Range
```bash
python report_generator.py --db ecommerce_sales.db --start 2024-01-01 --end 2024-12-31
```

Custom Output
```bash
python report_generator.py --db ecommerce_sales.db --output quarterly_report.html
```

📊 Command Line Arguments
Argument	Description	Required
--db, -d	Path to SQLite database	Yes
--start, -s	Start date (YYYY-MM-DD)	No
--end, -e	End date (YYYY-MM-DD)	No
--output, -o	Output HTML filename	No
--email	Email address to send report	No

📁 Project Structure
text
sql-report-generator/
├── report_generator.py   # Main script
├── config.py             # Configuration
├── queries/              # SQL query files
├── templates/            # HTML template
└── output/               # Generated reports

🛠️ How It Works
Connect to SQLite database

Load SQL queries from queries/ folder

Calculate KPIs (revenue, orders, growth)

Generate charts (monthly trend, category pie)

Render HTML report using Jinja2 template

Save report to output/ folder

📈 Sample Output
The generated HTML report includes:

KPI cards (Total Revenue, Orders, Avg Order Value, Growth)

Monthly sales trend chart

Category performance breakdown

Top 10 customers table

🔧 Customization
Modify SQL Queries
Edit files in the queries/ folder to change what data is analyzed.

Modify Report Appearance
Edit templates/report_template.html to customize styling and layout.

Add New Charts
Add new chart functions in report_generator.py and call them in generate_charts().

📦 Dependencies
pandas - Data manipulation

matplotlib - Chart generation

seaborn - Chart styling

jinja2 - HTML templating

📝 License
MIT

👤 Author
Steven Xiong - GitHub Profile