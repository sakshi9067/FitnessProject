import mysql.connector

1. Create a virtualenv and install requirements:
   python -m venv venv
   source venv/bin/activate # or venv\Scripts\activate on Windows
   pip install -r requirements.txt

````
2. Run the app:
```bash
python app.py
````

3. Open http://127.0.0.1:5000 in your browser.

Database file fitness will be created automatically on first run.

## Files

- app.py - Flask application
- templates/ - Jinja2 templates (index, add, stats)
- static/ - CSS
