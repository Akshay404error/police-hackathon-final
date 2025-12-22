# OPTION A: Netlify Static Deployment - Step by Step

✅ **Status:** Ready for deployment!

## What's Prepared

- ✅ `public/` directory created with all dashboard files
- ✅ `index.html` ready (dashboard.html)
- ✅ `forensic_report.html` included
- ✅ All JSON and CSV data files copied
- ✅ `netlify.toml` configuration created
- ✅ Security headers configured

## Deployment Steps

### Step 1: Initialize Git Repository

```bash
cd c:\Users\DHANARAJ\Downloads\TorTrace-AI-main\TorTrace-AI-main

# Initialize git
git init

# Add all files
git add .

# Initial commit
git commit -m "KANDARI Tor Attribution System - Netlify Static Deploy"
```

### Step 2: Create GitHub Repository

1. Go to [github.com/new](https://github.com/new)
2. Create repository: `TorTrace-AI`
3. Choose **Public** (for easy sharing)
4. Click **Create repository**

### Step 3: Push to GitHub

```bash
# Add remote
git remote add origin https://github.com/YOUR_USERNAME/TorTrace-AI.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

**Replace `YOUR_USERNAME` with your actual GitHub username**

### Step 4: Deploy on Netlify

**Option A: Via Web Interface (Easiest)**

1. Go to [netlify.com](https://netlify.com)
2. Sign up/Login with GitHub
3. Click **"Add new site"** → **"Import an existing project"**
4. Select **GitHub** and authorize
5. Choose repository: **TorTrace-AI**
6. Build settings:
   - **Branch to deploy:** `main`
   - **Build command:** (leave empty - Netlify reads netlify.toml)
   - **Publish directory:** `public`
7. Click **"Deploy"**

**Option B: Via Netlify CLI**

```bash
# Install Netlify CLI
npm install -g netlify-cli

# Login
netlify login

# Deploy
cd c:\Users\DHANARAJ\Downloads\TorTrace-AI-main\TorTrace-AI-main
netlify deploy --prod
```

## What Gets Deployed

```
public/
├── index.html (Dashboard)
├── forensic_report.html (Forensic Report)
├── *.json (Analysis data)
├── *.csv (Results & metrics)
└── [all dashboard assets]
```

## Access Your Site

After deployment, you'll get a URL like:
```
https://your-site-12345.netlify.app
```

Or configure a custom domain:
1. In Netlify dashboard → Site settings → Domain management
2. Add custom domain
3. Update DNS records

## What Works

- ✅ Dashboard loads automatically
- ✅ Forensic reports viewable
- ✅ JSON/CSV data accessible
- ✅ Auto-deploy on git push
- ✅ HTTPS enabled (automatic)
- ✅ Security headers configured

## Next Steps (Optional)

### Auto-Deploy Updates

1. Run `python demo_prototype.py` locally
2. Copy results to `public/`
3. `git add . && git commit -m "Update results" && git push`
4. Netlify auto-deploys!

### Add Custom Domain

1. Buy domain (GoDaddy, Namecheap, etc.)
2. In Netlify: Site settings → Domain management → Add domain
3. Update DNS records (follow Netlify's instructions)
4. Wait 24-48 hours for propagation

### Monitor Deployments

1. Go to Netlify dashboard
2. Click your site
3. View **Deployments** tab for history
4. Click **Preview** on any deployment to view
5. Click **Publish deploy** to activate

### Rollback to Previous Version

1. Deployments tab
2. Find earlier version
3. Click "Publish deploy"

## File Structure

```
TorTrace-AI/
├── public/
│   ├── index.html (Main dashboard)
│   ├── forensic_report.html
│   ├── *.json
│   └── *.csv
├── netlify.toml (Build config)
├── .gitignore
├── README.md
└── [source files]
```

## Troubleshooting

### Build Failed

**Error:** `Build command failed`

**Solution:**
- Check netlify.toml syntax
- Ensure `public/` directory exists
- Verify all files copied correctly

### Site Shows 404

**Error:** `Page not found`

**Solution:**
- Make sure `index.html` exists in `public/`
- Check netlify.toml redirects section

### Custom Domain Not Working

**Error:** `DNS lookup failed`

**Solution:**
1. Wait 24-48 hours for DNS propagation
2. Verify DNS records in domain registrar
3. Use Netlify's DNS (faster, 1 hour)

### Large Files Slow to Load

**Solution:**
- Move large CSV files to CDN
- Or use gzip compression (automatic in Netlify)

## Security Features Enabled

✅ HTTPS (automatic via Let's Encrypt)
✅ DDoS protection (CloudFlare CDN)
✅ Security headers configured
✅ X-Frame-Options: SAMEORIGIN
✅ X-Content-Type-Options: nosniff
✅ Referrer-Policy: strict-origin-when-cross-origin

## Performance

- **Build time:** <1 minute
- **Deploy time:** <2 minutes
- **Page load:** <1 second
- **Bandwidth:** 100 GB/month (free)
- **Build minutes:** 300/month (free)

## Cost

**FREE TIER:**
- Unlimited deployments
- 100 GB bandwidth/month
- 300 build minutes/month
- HTTPS included
- CDN included

**Pro Plan (Optional):**
- $19/month
- Unlimited bandwidth
- 1,000 build minutes/month
- Priority support

## Monitoring & Analytics

### Enable Netlify Analytics (Optional)

1. Site settings → Analytics
2. Click "Enable Netlify Analytics"
3. Cost: $9/month for detailed stats

### View Logs

```bash
netlify logs
```

## Share Your Site

Once deployed, share the link:

```
🔍 KANDARI Tor Attribution Dashboard
Check out the live analysis: https://your-site.netlify.app
```

## Summary

| Step | Time | Status |
|------|------|--------|
| Prepare files | Done | ✅ |
| Create git repo | 2 min | Ready |
| Push to GitHub | 2 min | Ready |
| Deploy on Netlify | 5 min | Ready |
| **Total** | **9 min** | **Ready to go!** |

## Quick Commands

```bash
# Navigate to project
cd c:\Users\DHANARAJ\Downloads\TorTrace-AI-main\TorTrace-AI-main

# Setup git
git init
git add .
git commit -m "Initial KANDARI deployment"

# Add GitHub remote
git remote add origin https://github.com/YOUR_USERNAME/TorTrace-AI.git
git push -u origin main

# Or deploy with Netlify CLI
npm install -g netlify-cli
netlify login
netlify deploy --prod
```

---

**Ready? Start with Step 1 above! 🚀**

Last Updated: December 22, 2025
