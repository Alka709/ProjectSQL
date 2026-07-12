# ProjectSQL

**ProjectSQL** is an LLM-powered SQL Agent that enables users to interact with SQL databases using natural language. Instead of writing SQL queries manually, users simply ask questions in plain English. The agent generates SQL using Google Gemini, safely executes the query on the connected database, automatically repairs failed queries when possible, and returns a natural language response.

The agent is database-agnostic and works with any SQLAlchemy-compatible database by simply providing the database connection URL.

---

## Features

- Connect to any SQLAlchemy-compatible database at runtime
- Natural language to SQL generation using Google Gemini
- Automatic database schema discovery
- Read-only SQL validation
- SQL execution using SQLAlchemy
- Automatic SQL repair and retry on execution failures
- Multi-turn conversation support using conversation memory
- Natural language response generation
- Modular and extensible architecture

---

## Tech Stack

- **Language:** Python
- **LLM:** Google Gemini
- **Database Connectivity:** SQLAlchemy
- **Supported Databases:** PostgreSQL, MySQL, SQLite (and other SQLAlchemy-supported databases)
- **Frameworks/Libraries:**
  - LangChain
  - SQLAlchemy
  - psycopg
  - pymysql
  - python-dotenv

---

## Architecture

```
                User
                  │
                  ▼
          Natural Language Question
                  │
                  ▼
             SQL Generator
          (Google Gemini)
                  │
                  ▼
            SQL Validator
                  │
                  ▼
            SQL Executor
                  │
                  ▼
               Database
                  │
                  ▼
          Query Results
                  │
                  ▼
         Answer Generator
          (Google Gemini)
                  │
                  ▼
         Natural Language Answer
```

If a generated SQL query fails:

```
Generate SQL
      │
      ▼
Execute SQL
      │
      ▼
Execution Error
      │
      ▼
SQL Repair (Gemini)
      │
      ▼
Retry Execution
      │
      ▼
Return Answer
```

---

## Project Structure

```
PROJECTSQL/
│
├── agent/
│   ├── llm.py
│   ├── prompts.py
│   ├── sql_generator.py
│   ├── sql_validator.py
│   ├── sql_executor.py
│   ├── answer_generator.py
│   ├── memory.py
│   └── sql_agent.py
│
├── database/
│   ├── connection.py
│   ├── exceptions.py
│   ├── manager.py
│   ├── metadata.py
│   ├── schema.py
│   ├── service.py
│   └── validator.py
│
├── app.py
├── requirements.txt
└── README.md
```

---

## Workflow

1. User connects a SQL database using a SQLAlchemy connection URL.
2. The agent validates the connection.
3. The database schema is automatically discovered.
4. User asks a question in natural language.
5. Gemini generates an SQL query.
6. The SQL validator ensures only read-only queries are executed.
7. SQLAlchemy executes the query.
8. If execution fails, Gemini repairs the SQL and retries.
9. Query results are passed back to Gemini.
10. Gemini generates a human-readable response.

---



## Conversation Memory

ProjectSQL maintains conversation history to support follow-up questions.

The agent uses previous interactions as context while generating SQL for follow-up questions.

---

## SQL Safety

The agent only allows read-only queries.

Allowed:

- SELECT
- WITH
- EXPLAIN

Blocked:

- INSERT
- UPDATE
- DELETE
- DROP
- ALTER
- TRUNCATE
- CREATE

---

## Supported Databases

ProjectSQL is designed to work with SQLAlchemy-compatible databases.

Examples:

- PostgreSQL
- MySQL
- SQLite
- Microsoft SQL Server
- Oracle

*(Support depends on the appropriate SQLAlchemy driver being installed.)*

---

## Installation

Clone the repository

```bash
git clone https://github.com/<your-username>/ProjectSQL.git
cd ProjectSQL
```

Create a virtual environment

```bash
python -m venv .venv
```

Activate it

**Windows**

```bash
.venv\Scripts\activate
```

**Linux/macOS**

```bash
source .venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Create a `.env` file

```env
GOOGLE_API_KEY=YOUR_GOOGLE_API_KEY
```

Run the project

```bash
python app.py
```

---

## Example Database URL

### PostgreSQL (Supabase)

```
postgresql+psycopg://username:password@host:5432/database
```

### MySQL

```
mysql+pymysql://username:password@host:3306/database
```

### SQLite

```
sqlite:///database.db
```

---

## Future Improvements

- FastAPI backend
- Web-based user interface
- Session-based conversation memory
- Role-based database access control
- Visualization support (charts and graphs)
- Persistent conversation history
- Docker deployment
- Unit and integration tests

---

## Author

**Alka Santhosh**
