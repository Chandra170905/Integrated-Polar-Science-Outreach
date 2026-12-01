# Integrated Polar Science Outreach, Knowledge Repository and Media Dissemination Portal

An authoritative, enterprise-grade, responsive digital platform for Arctic and Antarctic research, scientific publications, cryospheric monitoring, multimedia dissemination, and international STEM educational outreach.

Built with **Python**, **Django 6**, **HTML5/CSS3/JavaScript**, **Bootstrap 5**, **Bootstrap Icons**, **AOS animations**, and **Chart.js**.

---

## 🚀 Key Portal Features

### 1. Public Digital Platform
- **Hero Section**: Antarctic and Arctic visuals with particle telemetry feeds, headline *"Discover the Science of Our Polar World"*, and quick action triggers.
- **Knowledge Hub**: 10 Core Polar Disciplines (Antarctic Research, Arctic Research, Climate Modeling, Glaciology, Polar Biodiversity, Oceanography, Atmospheric Science, Subglacial Hydrology, Paleoclimatology, and Environmental Monitoring).
- **Centralized Research Repository**:
  - Filterable by title, keyword, author, category, and year.
  - Sorting by newest, most viewed, and most downloaded.
  - Dynamic **ReportLab PDF generator fallback** ensuring paper downloads always deliver high-resolution formatted scientific papers.
  - Interactive Citation Generator with **BibTeX** and **APA 7th Edition** one-click copy buttons.
  - Real-time download logging and view counter increments.
- **Media Gallery**: High-resolution expedition photography, documentary video embeds, and scientific infographics with fullscreen modal lightbox viewer.
- **Articles & News**: In-depth scientific articles, climate alerts, expedition dispatches, reading times, and social sharing links.
- **Outreach & STEM Education**: Curriculum guides, classroom activity sheets, downloadable materials, and **interactive graded polar science quizzes** with instant scoring and detailed scientific fact breakdowns.
- **Conferences & Webinars**: Event schedules, keynote speaker details, and functional registration with automated ticket code generation (`POLAR-XXXX`).
- **Contact Inquiries**: Categorized communication forms routed by department (General, Collaboration, Media, Education, Tech Support) stored in the database.
- **Sitewide Dispatches**: Live announcement alerts with customizable styles (Info, Advisory, Milestone, Critical).

---

### 2. User Portal (`/portal/dashboard/`)
Dedicated workspace for authenticated scholars, educators, students, and general enthusiasts:
1. **Dashboard Overview**: Welcome message, recent bookmarks, registered event passes, recent downloads, and recommendations.
2. **My Profile**: Update persona, bio, affiliation, department, country, and ORCID iD.
3. **Saved Research & Bookmarks**: Manage paper and article bookmarks with one-click remove.
4. **Download History**: Cache of all downloaded publications with timestamp and re-download links.
5. **Event Registrations**: Active event passes with ticket codes and direct broadcast links.
6. **Learning & Quiz Progress**: History of quiz attempts, percentage scores, and certification badges.
7. **Notifications**: Portal alerts and system notices.
8. **Account Security**: Change password.

---

### 3. Dedicated Admin Mission Control (`/admin-portal/`)
Custom, modern administrative interface strictly restricted to staff and superusers:
1. **Admin Mission Control Overview**:
   - 8 Real-time KPI Counters (Total Users, Research Papers, Articles, Media, Education, Events, Attendees, Contact Messages).
   - **Chart.js Interactive Visualizations**:
     - User Persona distribution (Student, Researcher, Educator, General).
     - Research papers by scientific discipline.
     - Delegate participation by event.
   - Real-time Administrative Audit Trail.
2. **User Management**: Search, filter by role, activate/deactivate accounts, promote to staff, and delete accounts.
3. **Research Management**: Upload papers (with PDF file, DOI, authors, abstract, keywords, featured toggle), edit metadata, and delete publications.
4. **Articles & News Management**: Compose, edit, and publish scientific news and field reports.
5. **Events & Attendee Management**: Schedule symposia and view full delegate lists with unique ticket codes.
6. **Contact Inbox**: Mark messages as read/unread, direct email replies, and delete inquiries.
7. **Announcements & Portal Settings**: Manage sitewide alert banners and update platform metadata.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.13+, Django 6.1, Django ORM, Custom User Model (`accounts.User`).
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5.3, Bootstrap Icons 1.11, AOS.js, Chart.js 4.4.
- **Database**: SQLite (Development) / PostgreSQL-ready architecture.
- **Document Generation**: ReportLab 5.1 (dynamic scientific PDF generation).
- **Authentication**: Django session authentication, role-based access decorators, CSRF protection.

---

## 🔑 Default Credentials

The database has been seeded with realistic accounts:

| Role | Username | Password | Email | Access |
|------|----------|----------|-------|--------|
| **Superuser Staff** | `admin` | `admin123` | `admin@polarscience.org` | `/admin-portal/` & `/django-admin/` |
| **Researcher** | `dr_elena` | `polar123` | `elena.larsen@bas.ac.uk` | `/portal/dashboard/` |
| **Educator** | `prof_evans` | `polar123` | `m.evans@uit.no` | `/portal/dashboard/` |
| **Student** | `sarah_polar` | `polar123` | `sarah.chen@student.polar.org` | `/portal/dashboard/` |

---

## 💻 Commands to Run the Application

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Database Migrations
```bash
python manage.py migrate
```

### 3. Seed Database (Optional - Pre-populated with realistic research data)
```bash
python seed_data.py
```

### 4. Run Automated Test Suite
```bash
python manage.py test core
```

### 5. Launch the Development Server
```bash
python manage.py runserver
```

Open your browser and visit the **single main portal link**:
👉 **`http://127.0.0.1:8000/`**

---

## 🧭 Unified Entry & Top-Right Access Controls

From the main page (`http://127.0.0.1:8000/`), access everything directly from the **top right corner** of the navigation bar:

1. **Sign In (Top Right)**:
   - Click **Scholar / User Login** to sign in as a student, researcher, or educator (redirects directly to `/portal/dashboard/`).
   - Click **Administrator Login** for staff & mission control team members (redirects directly to `/admin-portal/`).
   - On the login screen, seamlessly toggle between **Scholar / User** and **Administrator** tabs at any time.

2. **Register (Top Right)**:
   - Click **Scholar Register** to create a personal research/student/educator account.
   - Click **Admin Register** to register an administrator account (requires the internal security clearance key `POLAR-ADMIN-2026`).
   - On the registration screen, seamlessly toggle between **Scholar / User Register** and **Administrator Register** tabs at any time.

3. **Role-Based Navigation**:
   - Once logged in, the top right dynamically displays your user badge, avatar, direct links to your dashboard, and a secure Logout button.

