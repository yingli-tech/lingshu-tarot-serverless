# Lingshu Tarot Serverless Application

Lingshu is a cloud-based tarot divination system built with AWS serverless architecture.  
It supports tarot card drawing, AI-generated interpretation, reading retrieval, and tag-based search through a lightweight web interface.

## Overview

This project implements a full workflow of a tarot reading system:

- Users submit a question
- The system draws tarot cards (auto or manual)
- AI generates interpretation using LLM
- Results are stored in a relational database
- Users can retrieve or search past readings

The backend is fully deployed on AWS, while the frontend is a Streamlit-based web application that interacts with cloud APIs.

## Architecture

This system follows a **serverless multi-tier architecture**:

- **Frontend (Presentation Layer)**
  - Streamlit web application (Python)

- **Backend (Logic Layer)**
  - AWS API Gateway (REST endpoints)
  - AWS Lambda (Python functions)

- **Data Layer**
  - Amazon RDS (MySQL)
  - Amazon S3 (tarot card images)

- **AI Layer**
  - OpenAI API (tag generation + interpretation)

### Flow

User → Streamlit UI → API Gateway → Lambda → RDS / S3 / OpenAI → Response

Serverless architecture removes the need to manage servers and allows automatic scaling and high availability

## Features

- Tarot card drawing (auto or manual)
- Single-card and three-card spreads
- AI-generated tarot interpretation
- Retrieve reading by ID
- Tag-based search of past readings
- Tarot card images loaded from S3
- Interactive web UI built with Streamlit

## Project Structure

```text
.
├── ui.py                  # Streamlit frontend (web interface)
├── divination.py           # Lambda: create new reading
├── reading.py              # Lambda: get reading by ID
├── search.py               # Lambda: search readings by tag
├── divination.sql          # Database initialization
├── database-schema.pdf     # Database design
├── requirements.txt        # Frontend dependencies
└── README.md
```

## API Endpoints

| Endpoint        | Method | Description                |
| --------------- | ------ | -------------------------- |
| `/divination`   | POST   | Create a new tarot reading |
| `/reading/{id}` | GET    | Retrieve a reading         |
| `/search`       | GET    | Search readings by tag     |

## Database Design

The system uses a normalized relational schema including:
- user_tarot
- readings
- cards
- reading_cards
- tags
- reading_tags

Supports:
- One-to-many (user → readings)
- Many-to-many (readings ↔ tags)

## Running the Frontend

1. Install dependencies
pip install -r requirements.txt
2. Run Streamlit app
streamlit run ui.py

## Notes
Backend APIs are already deployed on AWS
This repository runs the frontend client only
Environment variables are managed within AWS Lambda (not required locally)

## Tech Stack
Languages: Python, SQL
Frontend: Streamlit
Backend: AWS Lambda, API Gateway
Database: Amazon RDS (MySQL)
Storage: Amazon S3
AI: OpenAI API

## Future Improvements
Replace Streamlit with React frontend
Add authentication (Cognito)
Improve tag accuracy with better prompt engineering
Add analytics dashboard for user queries

## Summary

This project demonstrates:
- Serverless backend design
- REST API development
- Database schema design (3NF)
- LLM integration
- Lightweight web UI development