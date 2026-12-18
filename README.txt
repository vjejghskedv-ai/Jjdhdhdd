ROLEX HOST WEBSITE UPLOADER

Features
- Admin password login
- Upload ZIP website or single HTML file
- Creates a ROLEX-branded URL: /site/<site-name>/
- Lists uploaded sites in the panel
- ZIP path traversal protection
- Does NOT run uploaded Python scripts or provide an unrestricted server terminal

Run locally (Termux / PC)
1. Install Python.
2. In this folder run:
   pip install -r requirements.txt
   python app.py
3. Open http://127.0.0.1:5000

Default local credentials (CHANGE THESE):
ROLEX_ADMIN_PASSWORD=change-this-password
ROLEX_SECRET=change-this-secret-before-deploy

Railway deployment
1. Upload this folder to a GitHub repository or deploy the project folder.
2. Railway detects requirements.txt and Procfile.
3. In Railway Variables set:
   ROLEX_ADMIN_PASSWORD = a strong password you choose
   ROLEX_SECRET = a long random secret
4. Generate a Railway domain.
5. Open the domain, log in, upload a ZIP containing index.html.
6. The panel shows your public ROLEX website link.

Important
- Uploaded ZIP must contain index.html at its root, or inside one top-level folder.
- For persistent uploads on Railway, attach a Volume and mount it at the path used for hosted_sites,
  or use external object storage. Without persistent storage, files may disappear on redeploy/restart.
- This is a static website uploader. It intentionally does not execute uploaded Python files.
