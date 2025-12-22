# Deploying KANDARI on Netlify

This guide explains how to deploy the KANDARI Tor attribution system on Netlify.

## Overview

**Important:** Netlify is optimized for static sites and Node.js serverless functions. KANDARI is a Python Flask application with heavy ML dependencies (PyTorch, Scapy, etc.). We'll cover three deployment options:

1. **Option A:** Static Dashboard Deployment (Netlify only) - ✅ Recommended for quick demo
2. **Option B:** Hybrid Deployment (Netlify + Backend Service) - ✅ Production-ready
3. **Option C:** Full Stack on Alternative Platform - For complete solution

---

## Option A: Static Dashboard Deployment on Netlify (Fastest)

Deploy only the generated HTML dashboard and reports as a static site.

### Step 1: Prepare Static Files

1. Generate artifacts locally:
   ```bash
   python demo_prototype.py
   ```

2. Create a `public/` directory:
   ```bash
   mkdir -p public
   ```

3. Copy HTML dashboards and reports:
   ```bash
   cp data/batch_results/dashboard.html public/index.html
   cp data/batch_results/forensic_report.html public/forensic-report.html
   cp -r data/batch_results/*.json public/
   cp -r data/batch_results/*.csv public/
   ```

### Step 2: Create Netlify Configuration

Create `netlify.toml` in project root:

```toml
[build]
  command = "python demo_prototype.py && mkdir -p public && cp data/batch_results/dashboard.html public/index.html && cp data/batch_results/*.html public/ && cp data/batch_results/*.json public/ && cp data/batch_results/*.csv public/"
  publish = "public"

[dev]
  command = "python -m http.server 3000 --directory public"
  port = 3000

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```

### Step 3: Create `.gitignore`

```
venv/
__pycache__/
*.pyc
.DS_Store
node_modules/
public/
data/batch_results/*.html
data/batch_results/*.json
data/batch_results/*.csv
.env
.env.local
```

### Step 4: Initialize Git Repository

```bash
git init
git add .
git commit -m "Initial KANDARI deployment"
```

### Step 5: Deploy to Netlify

**Option A1: Via Netlify Web Interface**

1. Go to [netlify.com](https://netlify.com)
2. Click **"Add new site"** → **"Import an existing project"**
3. Connect GitHub/GitLab/Bitbucket
4. Select repository
5. Configure build:
   - **Build command:** `python demo_prototype.py && mkdir -p public && cp data/batch_results/dashboard.html public/index.html && cp data/batch_results/*.html public/ && cp data/batch_results/*.json public/ && cp data/batch_results/*.csv public/`
   - **Publish directory:** `public`
6. Click **"Deploy"**

**Option A2: Via Netlify CLI**

```bash
# Install Netlify CLI
npm install -g netlify-cli

# Login
netlify login

# Deploy
netlify deploy --prod
```

### Step 6: Configure Environment (Optional)

For dynamic updates, create a Netlify function. Create `netlify/functions/generate-report.js`:

```javascript
const { exec } = require('child_process');

exports.handler = async (event) => {
  return new Promise((resolve) => {
    exec('python demo_prototype.py', (error, stdout, stderr) => {
      if (error) {
        resolve({
          statusCode: 500,
          body: JSON.stringify({ error: stderr })
        });
        return;
      }
      resolve({
        statusCode: 200,
        body: JSON.stringify({ success: true, output: stdout })
      });
    });
  });
};
```

⚠️ **Note:** Python execution on Netlify functions requires custom build setup and may not support PyTorch/Scapy.

### Result

- Static dashboard accessible at: `https://your-netlify-domain.netlify.app`
- Forensic reports viewable online
- Auto-deployments on git push
- No backend required

---

## Option B: Hybrid Deployment (Netlify + Backend Service)

Deploy frontend on Netlify, backend on a Python-capable platform.

### Architecture

```
Netlify (Frontend)
  ├── dashboard.html
  ├── reports/
  └── API calls to backend

Backend Service (Python)
  ├── Flask API
  ├── Analysis engines
  └── Database
```

### Step 1: Prepare Frontend for Netlify

1. Create `src/index.html` with API integration:

```html
<!DOCTYPE html>
<html>
<head>
    <title>KANDARI - Tor Attribution System</title>
    <style>
        body { font-family: Arial; margin: 20px; background: #0a0e27; color: #fff; }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 { color: #00d4ff; }
        .status { padding: 10px; border-radius: 5px; margin: 10px 0; }
        .success { background: #0a3d1a; }
        .error { background: #3d0a0a; }
        button { background: #00d4ff; color: #000; border: none; padding: 10px 20px; cursor: pointer; border-radius: 5px; }
        button:hover { background: #00a8cc; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 KANDARI - Tor Attribution Dashboard</h1>
        <p>Real-time Tor network analysis and guard node attribution</p>
        
        <div id="status" class="status success">
            Status: Connecting to backend...
        </div>
        
        <div id="dashboard"></div>
        
        <button onclick="analyzeTraffic()">Run Analysis</button>
        <button onclick="viewReport()">View Forensic Report</button>
    </div>

    <script>
        const API_URL = 'https://your-backend.herokuapp.com'; // Change to your backend URL

        async function analyzeTraffic() {
            try {
                const response = await fetch(`${API_URL}/api/analyze`, { method: 'POST' });
                const data = await response.json();
                document.getElementById('status').innerHTML = `✅ Analysis Complete: ${data.message}`;
                document.getElementById('dashboard').innerHTML = JSON.stringify(data, null, 2);
            } catch (error) {
                document.getElementById('status').innerHTML = `❌ Error: ${error.message}`;
                document.getElementById('status').className = 'status error';
            }
        }

        async function viewReport() {
            const response = await fetch(`${API_URL}/api/report`);
            const report = await response.json();
            document.getElementById('dashboard').innerHTML = `<pre>${JSON.stringify(report, null, 2)}</pre>`;
        }

        // Check backend connection
        fetch(`${API_URL}/health`)
            .then(r => r.json())
            .then(d => {
                document.getElementById('status').innerHTML = `✅ Connected to backend`;
            })
            .catch(() => {
                document.getElementById('status').innerHTML = `⚠️  Backend not available`;
                document.getElementById('status').className = 'status error';
            });
    </script>
</body>
</html>
```

2. Deploy to Netlify as Option A

### Step 2: Deploy Backend Service

Choose one of these platforms:

#### **Heroku (Recommended for Python)**

```bash
# 1. Create Heroku app
heroku create your-app-name

# 2. Add Python buildpack
heroku buildpacks:add heroku/python

# 3. Create Procfile
echo "web: python visualization/dashboard.py" > Procfile

# 4. Deploy
git push heroku main
```

#### **Railway (Modern Alternative)**

```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login
railway login

# 3. Deploy
railway up
```

#### **Render**

1. Go to [render.com](https://render.com)
2. Connect GitHub repo
3. Create Web Service
4. Build: `pip install -r requirements.txt`
5. Start: `python visualization/dashboard.py`

#### **PythonAnywhere**

1. Sign up at [pythonanywhere.com](https://pythonanywhere.com)
2. Upload project
3. Configure Flask app in Web tab
4. Enable Web App

### Step 3: Update Frontend API URL

In `src/index.html`, change:
```javascript
const API_URL = 'https://your-backend-service.herokuapp.com';
```

### Step 4: Add CORS Headers to Flask

In `visualization/dashboard.py`, add:

```python
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for Netlify frontend
```

Install: `pip install flask-cors`

### Step 5: Create API Endpoints

Add to `visualization/dashboard.py`:

```python
@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    # Run analysis
    results = run_analysis()
    return jsonify(results)

@app.route('/api/report', methods=['GET'])
def api_report():
    # Return latest report
    with open('data/batch_results/forensic_report.json') as f:
        return jsonify(json.load(f))

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'KANDARI'})
```

### Result

- Frontend on Netlify: `https://your-site.netlify.app`
- Backend on Heroku/Railway: `https://your-backend.herokuapp.com`
- Real-time API integration
- Scalable architecture

---

## Option C: Full Stack Alternatives

For complete Python deployment without hybrid setup:

### **Railway** (Recommended)
- Native Python support
- Database included
- Simple deployment: `railway up`
- Cost: $5/month credits + pay-as-you-go

### **Render**
- Free tier available
- Easy Flask deployment
- GitHub integration
- URL: render.com

### **Fly.io**
- Global deployment
- GPU support (for ML)
- CLI-based: `flyctl launch`
- Cost: $0.003/hour per CPU core

### **DigitalOcean App Platform**
- Container-based
- Simple UI
- Cost: $5-12/month
- URL: digitalocean.com/products/app-platform

---

## Deployment Checklist

### Pre-Deployment

- [ ] Test locally: `python demo_prototype.py`
- [ ] Generate all output files
- [ ] Review `netlify.toml` configuration
- [ ] Check environment variables
- [ ] Verify `.gitignore` excludes sensitive files
- [ ] Remove VIT/personal information (✅ already done)

### Deployment

- [ ] Initialize git repo
- [ ] Create Netlify account
- [ ] Connect GitHub/GitLab repository
- [ ] Configure build command
- [ ] Set publish directory
- [ ] Deploy to Netlify
- [ ] Test deployed site
- [ ] Configure custom domain (optional)
- [ ] Enable HTTPS (automatic on Netlify)

### Post-Deployment

- [ ] Verify API connectivity
- [ ] Test all dashboard features
- [ ] Check performance metrics
- [ ] Monitor logs and errors
- [ ] Set up auto-deployments
- [ ] Configure alerts

---

## Environment Variables

For Netlify deployment, set these in **Site Settings → Build & Deploy → Environment**:

```
DEBUG=false
FLASK_ENV=production
TOR_DB_PATH=data/tor_relays.db
CONFIDENCE_THRESHOLD=0.75
API_SECRET=your_secret_key
```

---

## Monitoring & Logs

### View Netlify Logs

```bash
# Install Netlify CLI
npm install -g netlify-cli

# View logs
netlify logs
```

### Enable Analytics

1. Go to Netlify dashboard
2. Site settings → Analytics
3. Enable Netlify Analytics ($9/month)

### Monitor Backend

For Heroku:
```bash
heroku logs --tail
```

For Railway:
```bash
railway logs
```

---

## Common Issues & Solutions

### Issue: Build Fails with Python Dependencies

**Error:** `pip: command not found`

**Solution:**
```toml
# In netlify.toml
[build]
  command = "pip install -r requirements.txt && python demo_prototype.py"
```

### Issue: Large ML Models Fail to Deploy

**Error:** `Deployment timeout` or `artifact too large`

**Solution:**
1. Move models to cloud storage (AWS S3, Google Cloud)
2. Download on startup:
```python
import boto3
s3 = boto3.client('s3')
s3.download_file('bucket', 'model.pth', 'ml_models/model.pth')
```

### Issue: API Calls Fail (CORS Error)

**Error:** `Access-Control-Allow-Origin` missing

**Solution:** Add CORS to Flask backend:
```python
from flask_cors import CORS
CORS(app, origins=["https://your-netlify-site.netlify.app"])
```

### Issue: Database Not Found

**Solution:** Use SQLite in-memory or cloud DB:
```python
# Use in-memory (for demo)
import sqlite3
conn = sqlite3.connect(':memory:')

# Or cloud (production)
import psycopg2  # PostgreSQL
conn = psycopg2.connect(os.getenv('DATABASE_URL'))
```

---

## Performance Optimization

### Reduce Build Time

```toml
[build]
  # Skip analysis during build, use pre-generated data
  command = "cp -r data/batch_results public/"
  publish = "public"
  functions = "netlify/functions"
```

### Cache Dependencies

```bash
# Create .netlify/cache
netlify env:set NODE_CACHE=true
```

### Use CDN

Netlify automatically uses CloudFlare CDN. No additional setup needed.

---

## Custom Domain

1. **Buy domain** (GoDaddy, Namecheap, etc.)
2. **In Netlify:**
   - Site settings → Domain management
   - Add custom domain
   - Update DNS records (follow Netlify's instructions)
3. **SSL Certificate** (automatic via Let's Encrypt)

---

## Rollback & Versioning

### View Deployment History

```bash
netlify list:sites
netlify open:admin
```

### Rollback to Previous Deployment

1. Go to Netlify dashboard
2. Deployments tab
3. Click "Preview" on earlier version
4. Click "Publish deploy"

---

## Cost Analysis

### Option A (Static Only)
- Netlify Free: $0/month
- Bandwidth: 100 GB/month
- Build minutes: 300/month

### Option B (Hybrid)
- Netlify Free: $0/month
- Backend (Heroku): $7/month (Eco) or $50/month (Standard)
- **Total: $7-50/month**

### Option C (Full Stack Alternative)
- Railway: $5/month credits
- Render: $7+/month
- DigitalOcean: $5-12/month
- **Total: $5-12/month**

---

## Next Steps

1. **Choose deployment option:** A (fastest), B (hybrid), or C (alternatives)
2. **Prepare code:** Follow steps for your option
3. **Create Netlify account:** [netlify.com](https://netlify.com)
4. **Deploy:** Follow deployment checklist
5. **Test:** Verify all features work
6. **Configure:** Add domain, SSL, monitoring
7. **Share:** Announce your live service!

---

## Support Resources

- **Netlify Docs:** https://docs.netlify.com
- **Netlify CLI:** https://cli.netlify.com
- **Flask Deployment:** https://flask.palletsprojects.com/en/stable/deployment/
- **CORS Guide:** https://enable-cors.org

---

**Recommended:** Start with **Option A** (static deployment) for quick demo, then upgrade to **Option B** for production if needed.

---

**Last Updated:** December 2025
