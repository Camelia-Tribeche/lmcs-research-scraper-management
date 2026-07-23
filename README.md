# LMCS Research Analytics

A web-based platform developed for the LMCS (Laboratory of Methods for System Design) at ESI to automate the collection, management, and analysis of researchers' scientific publications.

The application eliminates the need to manually inspect every researcher's online profiles by automatically gathering publication data from multiple academic sources, organizing it into a centralized database, and generating bibliometric analyses and statistical reports.

---

## Features

- Automatic collection of researchers' publications
- Multi-source academic data aggregation
- Bibliometric analysis
- Research productivity statistics
- Publication quality analysis
- Research collaboration analysis
- Thematic classification of publications
- Centralized researcher database
- Report generation
- Search and filtering interface
- User authentication and administration

---

## Data Sources

The platform collects information from several academic databases, including:

- Google Scholar
- DBLP
- SCImago Journal Rank (SJR)
- H-index related sources
- Additional public academic repositories

---

## Tech Stack

### Backend

- Django
- Python

### Frontend

- HTML5
- CSS3
- JavaScript

### Database

- SQLite (or PostgreSQL/MySQL depending on your deployment)

---

## Web Scraping Technologies

The data collection pipeline uses several scraping and automation tools:

- BeautifulSoup
- Selenium
- Requests
- lxml
- Regular Expressions
- JSON APIs (when available)

The scraper automatically extracts:

- Publications
- Authors
- Publication years
- Journals
- Conferences
- Citation counts
- H-index information
- Research areas
- Publication types

---

## Main Functionalities

### Researcher Management

- Add researchers
- Edit researcher profiles
- Search researchers
- Manage laboratory members

### Publication Management

- Automatic publication retrieval
- Duplicate detection
- Publication categorization
- Publication history

### Bibliometric Analysis

- Publication count
- Citation analysis
- H-index monitoring
- Publication trends
- Research productivity

### Analytics Dashboard

- Global laboratory statistics
- Publication evolution over time
- Research domain distribution
- Collaboration network insights

---

## Project Structure

```
LMCS-Research-Analytics
│
├── backend/
│   ├── Django
│   └── APIs
│
├── frontend/
│   ├── HTML
│   ├── CSS
│   └── JavaScript
│
├── scraper/
│   ├── Google Scholar
│   ├── DBLP
│   ├── SCImago
│   └── Data Processing
│
├── database/
│
└── documentation/
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/yourusername/lmcs-research-analytics.git
```

Create a virtual environment

```bash
python -m venv venv
```

Activate it

Windows

```bash
venv\Scripts\activate
```

Linux/macOS

```bash
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run migrations

```bash
python manage.py migrate
```

Start the server

```bash
python manage.py runserver
```

---

## Objectives

The project aims to:

- Automate scientific publication collection
- Reduce manual data gathering
- Centralize research information
- Support bibliometric analysis
- Monitor laboratory productivity
- Generate decision-support statistics
- Improve reporting efficiency

---

## Team

Developed as a multidisciplinary academic project at the
École Nationale Supérieure d'Informatique (ESI), Algeria.
