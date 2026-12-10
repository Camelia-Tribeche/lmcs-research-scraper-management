# LMCS Research Analytics

A web-based platform developed as part of an academic team project at the **École Nationale Supérieure d'Informatique (ESI), Algeria**, to centralise, manage and analyse scientific publications associated with the LMCS research laboratory.

The platform aims to simplify the management of researchers' publications by automating data collection from academic sources and providing tools to organise, update and explore bibliographic information.

## Key Features

- **Researcher and publication management:** Create, retrieve, update and delete researcher and publication records.
- **Automated data collection:** Retrieve bibliographic information from multiple academic sources.
- **Data processing:** Clean, merge and deduplicate collected publication records.
- **Search and filtering:** Find and organise publications using relevant criteria.
- **Data synchronisation:** Trigger manual synchronisation and schedule automatic updates.
- **Publication documents:** Upload and manage PDF files associated with publications.
- **Data export:** Export publication data to Excel.
- **Authentication and access control:** Secure API access using JWT authentication.

## Data Sources

The project integrates bibliographic information from several sources, including:

- Google Scholar
- DBLP
- SCImago
- CORE
- DGRSDT
- Qualis

## Technology Stack

| Area | Technologies |
|---|---|
| Programming language | Python |
| Backend framework | Django, Django REST Framework |
| Database | MySQL |
| Data collection | BeautifulSoup, Selenium, Requests |
| Background tasks | Celery, Redis |
| Authentication | JWT |
| Data processing and export | Pandas, Excel |
| Development tools | Git, GitHub, Postman |

## Backend Overview

The backend is built with Django and Django REST Framework, providing REST APIs for managing researchers and scientific publications.

It includes:
- CRUD operations for publication records.
- API endpoints for searching and filtering publications.
- JWT-based authentication.
- PDF document upload and management.
- Publication synchronisation through a dedicated API endpoint.
- Background task scheduling for automated data updates.
- Excel export functionality.

### Publication Synchronisation

The platform provides an endpoint to trigger publication synchronisation:

`POST /api/publications/synchronize/`

This functionality supports the collection and updating of publication data from the integrated sources.

## Project Context

This project was developed collaboratively as part of our computer science studies at ESI.

The team worked on the design and implementation of a platform combining backend development, data collection, database management and scientific publication analysis.
