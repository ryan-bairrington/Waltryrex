# 🐶 DataFlow Studio - Pandas Edition

A visual, browser-based data filtering tool powered by Streamlit and Pandas.

## ✨ Features

✅ **File Upload** - CSV and JSON support  
✅ **Data Preview** - See your first 10 rows  
✅ **Statistics** - Row count, columns, memory usage, null values  
✅ **Filter Operations** - Filter by any column with 6 operators (>, <, ==, !=, >=, <=)  
✅ **Download Results** - CSV or JSON format  
✅ **Beautiful UI** - Modern, responsive interface  
✅ **No Setup Required** - Works everywhere Streamlit runs  

## 🚀 Quick Start (Local)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the App
```bash
streamlit run app.py
```

### 3. Open in Browser
```
http://localhost:8501
```

## 📊 How to Use

1. **Upload Data** - Click the file uploader and select a CSV or JSON file
2. **Preview** - See statistics and first 10 rows
3. **Filter** - Choose column, operator, and value
4. **Download** - Get results as CSV or JSON

## 📁 Files

- **app.py** - Main Streamlit application
- **pandas_operations.py** - Data operations library (Pandas-based)
- **requirements.txt** - Python dependencies
- **README.md** - This file

## 🌐 Deploy Online (Free!)

Use Streamlit Cloud for free hosting:

1. Push to GitHub
2. Go to https://streamlit.io/cloud
3. Sign in with GitHub
4. Click "New app"
5. Select your repository
6. Deploy!

## 🎯 Example Filters

```
amount > 1000          # Sales over 1000
region == "North"      # Only North region
date >= "2024-01-01"   # After January 1st
status != "Cancelled"  # Exclude cancelled
```

## 💡 Tips

- Filter expressions are case-sensitive for text
- Use numeric values without quotes
- Text values need to match exactly
- You can chain operations if deploying locally

## 📦 Requirements

- Python 3.7+
- Streamlit 1.28+
- Pandas 1.3+

## 🐛 Troubleshooting

**App won't start**
```bash
pip install --upgrade streamlit pandas
streamlit run app.py
```

**File upload fails**
- Use CSV or JSON format only
- Make sure file isn't corrupted
- Try a smaller file

**Filter doesn't work**
- Check column name (case-sensitive)
- Verify value type (number vs text)
- Look for typos

## 📚 Learn More

- Streamlit docs: https://docs.streamlit.io
- Pandas docs: https://pandas.pydata.org
- GitHub: https://github.com

## 🐶 Built By

Rico 🐶 - Your code puppy!

Made with ❤️ to replace expensive tools like Alteryx.

---

**Questions?** Check the deployment guides included in this folder!
