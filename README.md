SmartFit AI Fitness & Diet Planner
===================================

Modern Flask web app that blends computer vision and machine-learning models to deliver personalized body analysis, diet plans, and workout suggestions. The UI follows a Spotify-inspired theme with animated transitions, live image previews, and PDF exports.

Project Highlights
------------------
- Flask backend with session-based auth (signup/login/logout)
- Image upload pipeline with OpenCV face checks + CNN inference
- Diet/workout generation powered by saved ML models
- Rich front-end: BMI calculator, alerts, animated cards, PDF download
- Data persisted in `users.xlsx`, including generated plan history

Prerequisites
-------------
- Windows/macOS/Linux with Python 3.10+
- Recommended: virtual environment (venv or conda)
- Git (optional) to clone the repo

Model Assets (download first)
-----------------------------
The trained models are stored outside Git to keep the repo lightweight:

| File | Destination |
| --- | --- |
| `diet_cnn_model.h5` | `diet/models/diet_cnn_model.h5` |
| `duration_model.pkl` | `diet/models/duration_model.pkl` |
| `calorie_model.pkl` | `diet/models/calorie_model.pkl` |
| `body_analysis_cnn.h5` | `diet/models/body_analysis_cnn.h5` |

1. Download them from https://drive.google.com/drive/folders/1liSrbTF1MihrGWETiFSJpdWP6QC0w6Eq?usp=drive_link here
2. Place/extract every file under `diet/models/` using the exact filenames above.
3. Confirm the files exist before starting the Flask server; otherwise model loading will fail.

Project Setup
-------------
1. **Clone or copy the project**
   ```bash
   git clone <repo-url>
   cd "smartfit project/diet"
   ```
2. **Create & activate a virtual env (recommended)**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # macOS/Linux
   ```
3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   > If `requirements.txt` is missing, install directly:
   > `pip install flask flask-cors pandas numpy opencv-python tensorflow scikit-learn reportlab`.

Running the App Locally
-----------------------
1. **Ensure models are present** under `diet/models/` (download per section above).
2. **Start the server**
   ```bash
   cd "smartfit project/diet"
   python app.py
   ```
3. **Open the app** in your browser: [http://localhost:5000/](http://localhost:5000/)
4. **Workflow**
   - Sign up with a new username/password/email
   - Log in (session persisted in Flask)
   - Use the dashboard to calculate BMI, upload images, and generate plans
   - Download your plan as PDF or log out via the top-right menu

Environment & Secrets
---------------------
- The Flask session secret comes from the `FLASK_SECRET_KEY` environment variable. Set it before running:
  ```bash
  set FLASK_SECRET_KEY=your-long-random-string   # Windows PowerShell
  export FLASK_SECRET_KEY=your-long-random-string # macOS/Linux
  ```
- If the variable is missing, the app falls back to a dev-only placeholder; always override it before deploying or sharing.
- Keep credentials and API keys out of source control. Use env vars or a `.env` file (which is ignored by Git).

Managing Users
--------------
- User data lives in `users.xlsx`.
- To reset all accounts, stop the server and delete/rename `users.xlsx`.
- If signup returns *“Username already exists”*, choose a new username.

Preview Images / Screenshots
----------------------------
1. Capture screenshots of the UI (dashboard, signup, login, etc.).
2. Save them inside `diet/static/img/` (e.g., `diet/static/img/dashboard.png`).
3. Embed them in this README using Markdown:
   ```markdown
   ![Dashboard Preview](diet/static/img/dashboard.png)
   ```
4. Add a short caption describing what each screenshot shows.

Troubleshooting
---------------
- **401 on `/login`**: Ensure you sign up first; deleting `users.xlsx` can help reset.
- **Image upload errors**: Check console logs; ensure the image clearly shows a person and is under 16 MB.
- **ModuleNotFoundError**: Re-run `pip install` inside your virtual environment.
- **Port already in use**: Close other Flask instances or run `python app.py --port 5001`.

Source Control Tips
-------------------
- `.gitignore` excludes `diet/users.xlsx`, `diet/uploads/`, `.env`, and virtual env folders so sensitive/user-generated data stays local.
- Before pushing to GitHub, verify no secrets are hard-coded (`app.config['SECRET_KEY']` now reads from `FLASK_SECRET_KEY`).
- If you add new files containing credentials or private data, add them to `.gitignore` immediately.

Project Structure (key files)
-----------------------------
- `app.py` – Flask app, routes, model loading, PDF export
- `templates/` – `index.html` (dashboard), `signup.html`, `auth.html`
- `static/js/script.js` – client-side logic: auth, forms, uploads, alerts
- `static/css/style.css` – base styles (custom theme mainly in templates)
- `static/img/` – background art & optional screenshots
- `models/` – pre-trained ML/CNN assets

Next Steps
----------
- Replace placeholder screenshots in this README.
- Customize theme colors or typography inside the template `<style>` tags.
- Deploy to a platform like Render, Railway, or AWS with production settings.

Happy building! Let me know if you need deployment help or extra automation scripts.

<img width="1920" height="1080" alt="Screenshot (10)" src="https://github.com/user-attachments/assets/cf94c30d-ef7d-45c6-a10c-4b2175c24a0a" />
<img width="1920" height="1080" alt="Screenshot (9)" src="https://github.com/user-attachments/assets/24fb8bf5-4374-491a-aa04-a25af5f8a7dc" />
<img width="1920" height="1080" alt="Screenshot (8)" src="https://github.com/user-attachments/assets/0d1e96a7-8fd8-4830-a1e2-e02701005c5e" />
<img width="1920" height="1080" alt="Screenshot (7)" src="https://github.com/user-attachments/assets/2a978764-1ee5-4b76-9964-641d3d549688" />
<img width="1920" height="1080" alt="Screenshot (6)" src="https://github.com/user-attachments/assets/0b008007-f395-4e62-b439-991f025e9a3a" />
<img width="1920" height="1080" alt="Screenshot (5)" src="https://github.com/user-attachments/assets/dd2453fa-5b2e-4c72-8c3b-f809b672aea0" />
<img width="1920" height="1080" alt="Screenshot (4)" src="https://github.com/user-attachments/assets/13151d4a-0b1c-4f04-9230-f057dbc3fe41" />
<img width="1920" height="1080" alt="Screenshot (3)" src="https://github.com/user-attachments/assets/a4c8e38c-a57c-41af-adb1-160c203b6150" />
<img width="1920" height="1080" alt="Screenshot (2)" src="https://github.com/user-attachments/assets/394855d3-c872-488e-9446-e2319b9a7053" />
<img width="1920" height="1080" alt="Screenshot (1)" src="https://github.com/user-attachments/assets/6246de5c-8874-4d43-bbcf-905ebb33ddd0" />
