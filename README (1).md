# Restaurant Sales Dashboard
**Spice Garden Restaurant — March 2026**
Built by: [Your Name] | [Your Startup] | Nagpur

---

## Files in this project

| File | Purpose |
|------|---------|
| `restaurant_dashboard.py` | Main dashboard app |
| `Spice_Garden_Sales_March2026.xlsx` | Demo data (300 transactions) |
| `requirements.txt` | Python packages needed |
| `README.md` | This guide |

---

## Step 1 — Run locally (test on your laptop)

```bash
# Install packages (only once)
pip install streamlit pandas plotly openpyxl

# Run the dashboard
streamlit run restaurant_dashboard.py
```

Your browser opens automatically at http://localhost:8501
You will see the demo data dashboard immediately.

---

## Step 2 — Deploy FREE online (Streamlit Cloud)

### 2a. Create a GitHub account
Go to https://github.com → Sign up (free)

### 2b. Create a new repository
1. Click the "+" button → New repository
2. Name it: `restaurant-dashboard` (or any name)
3. Set to **Public**
4. Click "Create repository"

### 2c. Upload your files
1. Click "uploading an existing file"
2. Drag and drop ALL 4 files:
   - `restaurant_dashboard.py`
   - `Spice_Garden_Sales_March2026.xlsx`
   - `requirements.txt`
   - `README.md`
3. Click "Commit changes"

### 2d. Deploy on Streamlit Cloud
1. Go to https://share.streamlit.io
2. Sign in with your GitHub account
3. Click "New app"
4. Select your repository: `restaurant-dashboard`
5. Main file path: `restaurant_dashboard.py`
6. Click "Deploy!"

**Wait 2-3 minutes** → Your dashboard is live at:
`https://[your-username]-restaurant-dashboard-restaurant-dashboard-[random].streamlit.app`

---

## Step 3 — Share with client

### WhatsApp message to send client:
```
Namaste! Aapka dashboard ready hai:
🔗 [PASTE YOUR STREAMLIT URL HERE]

Mobile ya laptop dono pe kaam karta hai.
Screenshot bhi bhej raha hun.

Data update karne ke liye:
1. Tally mein Sales Register kholo
2. Alt+E → Export as Excel
3. Mujhe WhatsApp pe bhejo
4. Main 1 din mein update kar dunga
```

---

## Step 4 — Update data monthly

### Client sends you Excel → you update in 10 minutes:
1. Download client's Tally export
2. Clean column names to match:
   - Date, Category, Item Name, Qty, Unit Price (₹), Total Amount (₹), Channel
3. Save as Excel
4. Replace `Spice_Garden_Sales_March2026.xlsx` in GitHub
5. Streamlit auto-refreshes in 1-2 minutes

OR: Client uploads directly via the "Upload Sales Excel" button in the sidebar.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Dashboard shows error on upload | Check column names match exactly |
| Date column not reading | Ensure format is DD/MM/YYYY |
| Numbers showing as text | Remove ₹ symbol and commas from Excel |
| App crashes on Streamlit Cloud | Check requirements.txt has all packages |

---

## Pricing to charge client

| Service | Price |
|---------|-------|
| Dashboard setup (one-time) | ₹15,000 – ₹20,000 |
| Monthly data update (you do it) | ₹2,500 – ₹4,000/month |
| Training session (1 hr) | ₹1,500 (include free first time) |
| Custom features / new charts | ₹3,000 – ₹8,000 per feature |

**Total recurring per client: ₹2,500–₹4,000/month**
**10 clients = ₹25,000–₹40,000/month passive income**
