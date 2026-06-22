# Resume Screening & Job Portal
## Production-Ready FastAPI + Frontend Application

A complete, modern web application for resume screening and job matching using AI-powered skill analysis.

---

## 🚀 Features

### For Candidates
- 📝 Browse and search job listings
- ✅ Apply for jobs with skill matching
- 📊 View application scoring and results
- 📈 Track all applications in personal dashboard
- 🔐 Secure JWT authentication

### For Recruiters  
- 📋 Create and manage job postings
- 👥 View all applicants with skill matching scores
- 🎯 Automated resume screening
- 📊 Analytics dashboard with top candidates
- 🔐 Role-based access control

### Technical Features
- ⚡ FastAPI backend with async support
- 🔐 JWT authentication and refresh tokens
- 🎨 Bootstrap 5 responsive frontend
- 💾 In-memory database (easily swappable)
- 📱 Mobile-friendly UI
- 🚀 Production-ready deployment config

---

## 📋 Prerequisites

- Python 3.11+
- pip (Python package manager)
- Virtual environment (recommended)

---

## 🔧 Local Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd FastAPI-JWT-Authentication
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv fastapienv
fastapienv\Scripts\activate

# macOS/Linux
python3 -m venv fastapienv
source fastapienv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
```bash
# Copy example env file
cp .env.example .env

# Edit .env with your settings
# Change JWT_SECRET_KEY and JWT_REFRESH_SECRET_KEY to secure random strings
```

**Generate secure keys (in Python):**
```python
import secrets
print(secrets.token_urlsafe(32))
```

### 5. Run the Application
```bash
# Run with Uvicorn
uvicorn app.app:app --reload --host 0.0.0.0 --port 8000

# Or directly
python -m uvicorn app.app:app --reload
```

### 6. Access the Application
- **Home**: http://localhost:8000/
- **Login**: http://localhost:8000/login-page
- **Sign Up**: http://localhost:8000/signup-page
- **API Docs**: http://localhost:8000/docs
- **Dashboard**: http://localhost:8000/dashboard (after login)

---

## 📊 Project Structure

```
FastAPI-JWT-Authentication/
├── app/
│   ├── __init__.py
│   ├── app.py                 # Main FastAPI application
│   ├── database.py            # In-memory database
│   ├── deps.py                # Dependencies & security
│   ├── schemas.py             # Pydantic models
│   ├── utils.py               # Utility functions
│   ├── templates/             # HTML templates
│   │   ├── layout.html        # Base template
│   │   ├── index.html         # Home page
│   │   ├── signup.html        # Signup form
│   │   ├── login.html         # Login form
│   │   ├── dashboard.html     # User dashboard
│   │   ├── create_job.html    # Job creation (recruiter)
│   │   ├── jobs.html          # Jobs listing
│   │   ├── apply.html         # Job application
│   │   └── result.html        # Application results
│   └── static/                # Static files
│       ├── style.css          # Custom CSS
│       ├── app.js             # Frontend JavaScript
│       └── images/            # Images folder
├── .env                       # Environment variables (local)
├── .env.example               # Example env file
├── requirements.txt           # Python dependencies
├── render.yaml                # Render.com deployment config
└── README.md                  # This file
```

---

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/signup` - Register new user
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh access token
- `POST /api/auth/logout` - Logout user

### Jobs (Recruiter)
- `POST /api/jobs` - Create job
- `GET /api/jobs` - List all jobs
- `GET /api/jobs/{job_id}` - Get job details
- `PUT /api/jobs/{job_id}` - Update job
- `DELETE /api/jobs/{job_id}` - Delete job

### Applications (Candidate)
- `POST /api/applications` - Submit application
- `GET /api/applications` - List user's applications
- `GET /api/applications/{app_id}` - Get application details

### Resume Screening
- `POST /api/screen-resume` - Screen resume and calculate score
- `GET /api/screen-resume/{app_id}` - Get screening results

### Dashboard
- `GET /api/candidate/dashboard` - Candidate dashboard data
- `GET /api/recruiter/dashboard` - Recruiter dashboard data

---

## 🎨 Page Routes

- `GET /` - Home page
- `GET /signup-page` - Signup page
- `GET /login-page` - Login page
- `GET /dashboard` - User dashboard (protected)
- `GET /create-job` - Create job form (recruiter only)
- `GET /jobs-page` - Jobs listing
- `GET /apply-page` - Job application form (candidate only)
- `GET /result-page` - Application results

---

## 🔐 Authentication Flow

### User Registration
1. User clicks "Sign Up"
2. Selects role (Candidate or Recruiter)
3. Submits form to `/api/auth/signup`
4. System creates user account with hashed password
5. User redirected to login page

### User Login
1. User enters email and password
2. Form submitted to `/api/auth/login`
3. System validates credentials
4. JWT tokens generated and stored in localStorage
5. User redirected to dashboard

### Route Protection
- Protected routes check for valid JWT token
- Invalid/expired tokens redirect to login
- Role-based routes verify user role

---

## 🎯 Resume Screening Logic

### Skill Matching Algorithm
```
matched_skills = candidate_skills ∩ required_skills
score = (len(matched_skills) / len(required_skills)) * 100

Score Categories:
- 80-100%: Excellent Match ✅
- 60-79%:  Good Match ℹ️
- 40-59%:  Partial Match ⚠️
- <40%:    Needs Review ❌
```

### Example
```
Job requires: [Python, FastAPI, Docker, PostgreSQL]
Candidate has: [Python, FastAPI, Git, Docker]

Matched: [Python, FastAPI, Docker] = 3/4 = 75%
Status: Good Match
```

---

## 🚀 Deployment

### Deploy on Render.com

1. **Connect Repository**
   - Push code to GitHub
   - Go to render.com and connect your repo

2. **Configure Environment**
   ```yaml
   services:
     - type: web
       name: resume-job-portal
       runtime: python311
       buildCommand: pip install -r requirements.txt
       startCommand: uvicorn app.app:app --host 0.0.0.0 --port $PORT
       envVars:
         - JWT_SECRET_KEY: <your-secret-key>
         - JWT_REFRESH_SECRET_KEY: <your-refresh-key>
   ```

3. **Set Environment Variables**
   - Go to Service Settings
   - Add JWT_SECRET_KEY
   - Add JWT_REFRESH_SECRET_KEY
   - Keep other values default

4. **Deploy**
   - Click "Create Web Service"
   - Wait for build and deployment
   - Access at `https://your-app-name.onrender.com`

### Deploy on Heroku

1. **Install Heroku CLI**
   ```bash
   curl https://cli-assets.heroku.com/install.sh | sh
   ```

2. **Create Heroku App**
   ```bash
   heroku login
   heroku create your-app-name
   ```

3. **Set Environment Variables**
   ```bash
   heroku config:set JWT_SECRET_KEY=your-secret-key
   heroku config:set JWT_REFRESH_SECRET_KEY=your-refresh-key
   ```

4. **Deploy**
   ```bash
   git push heroku main
   ```

---

## 📝 Usage Examples

### 1. Create Test Account
```
Role: Recruiter
Email: recruiter@example.com
Password: password123
```

### 2. Create a Job
1. Login as recruiter
2. Go to Dashboard → Create Job
3. Fill in: Title, Company, Description, Required Skills
4. Click "Create Job"

### 3. Apply for Job (as Candidate)
1. Login as candidate
2. Go to Browse Jobs
3. Find job and click "View & Apply"
4. Enter your skills (comma-separated)
5. Submit application
6. View scoring results

### 4. Review Applications (as Recruiter)
1. Login as recruiter
2. Go to Dashboard
3. View "Top Candidates" sorted by score
4. Contact top matches

---

## 🐛 Troubleshooting

### Issue: "TemplateNotFound"
**Solution**: Ensure templates folder exists at `app/templates/` with all HTML files

### Issue: "Static files not loading"
**Solution**: Verify `app/static/` folder exists with `style.css` and `app.js`

### Issue: JWT authentication failing
**Solution**: 
- Check JWT_SECRET_KEY in `.env` is set
- Ensure token is sent in Authorization header: `Bearer <token>`
- Token may have expired, try refreshing

### Issue: "Method Not Allowed" errors
**Solution**: Verify API endpoint method (GET, POST, PUT, DELETE) is correct

### Issue: Application crashes on startup
**Solution**: 
- Run `pip install -r requirements.txt` again
- Check Python version is 3.11+
- Review terminal error messages

---

## 🔒 Security Considerations

### For Production
1. **Change Secret Keys**
   ```python
   # Generate secure keys
   import secrets
   print(secrets.token_urlsafe(32))
   ```

2. **Enable HTTPS**
   - Use SSL certificates
   - Set secure flag on cookies

3. **Rate Limiting**
   - Add slowapi or similar
   - Limit requests per IP

4. **Database**
   - Replace in-memory storage with PostgreSQL
   - Enable encryption at rest

5. **Input Validation**
   - Validate all user inputs
   - Sanitize file uploads

6. **CORS**
   - Configure CORS properly
   - Restrict to allowed origins

---

## 📚 API Documentation

### Interactive Docs
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

All endpoints are documented with request/response examples.

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

---

## 📄 License

This project is open source and available under the MIT License.

---

## 📞 Support

For issues and questions:
1. Check GitHub Issues
2. Review this README
3. Check API documentation at `/docs`

---

## 🎓 Learning Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Bootstrap 5 Docs](https://getbootstrap.com/docs/5.0/)
- [JWT Authentication](https://jwt.io/)
- [Pydantic Validation](https://docs.pydantic.dev/)

---

## ✅ Checklist for Production

- [ ] Change JWT secret keys
- [ ] Configure database (PostgreSQL/MongoDB)
- [ ] Enable HTTPS/SSL
- [ ] Set up logging
- [ ] Configure CORS
- [ ] Add rate limiting
- [ ] Set up monitoring
- [ ] Enable backups
- [ ] Document API
- [ ] Test all features
- [ ] Performance optimization
- [ ] Security audit

---

## 🙏 Acknowledgments

Built with:
- **FastAPI** - Modern Python web framework
- **Bootstrap 5** - Frontend framework
- **JWT** - Secure authentication
- **Pydantic** - Data validation

---

**Happy Coding! 🚀**
