# HashMedical Deployment Guide

## Quick Netlify Deployment

1. **Create Netlify Account**: Go to https://netlify.com and sign up

2. **Deploy via Drag & Drop**:
   - Go to https://app.netlify.com/drop
   - Drag the `hash/dist` folder to the deployment area
   - Your site will be live instantly with a random URL

3. **Custom Domain** (Optional):
   - In Netlify dashboard, go to Site Settings > Domain Management
   - Add custom domain like `hashmedical.netlify.app`

## Alternative: Vercel Deployment

1. **Install Vercel CLI**:
   ```bash
   npm i -g vercel
   ```

2. **Deploy**:
   ```bash
   cd hash
   vercel --prod
   ```

## GitHub Pages Deployment

1. **Push to GitHub**:
   ```bash
   git add .
   git commit -m "Deploy HashMedical"
   git push origin main
   ```

2. **Enable GitHub Pages**:
   - Go to repository Settings > Pages
   - Select source: GitHub Actions
   - Use the build files from `hash/dist`

## Environment Variables

For production, update:
```env
VITE_API_URL=https://your-backend-url.com
```

## Backend Deployment

Deploy Flask backend to:
- **Heroku**: Easy Python deployment
- **Railway**: Modern deployment platform  
- **DigitalOcean**: VPS with more control
- **AWS/GCP**: Enterprise solutions

Your site will be accessible at the provided URL for QR code generation!