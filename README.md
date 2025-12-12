# URL Shortener Project

## 1. API Test Coverage Table

| API Endpoint / Feature | Implemented & Tested By (ٔNarjesAghahasani) |
|---|---|
| 1. Create Short Link **POST /urls** | **[Narjes Aghahasani]** |
| 2. Redirect to Original URL **GET /u/{code}** | **[Narjes Aghahasani]** |
| 3. Get All Shortened Links **GET /urls** | **[Narjes Aghahasani]** |
| 4. Delete Short Link **DELETE /urls/{code}** | **[Narjes Aghahasani]** |

---

## 2. Code Generation Method

- [x] **1. Random Generation**
- [ ] **2. ID → Base62 Conversion**
- [ ] **3. Hash-based Generation**

**Explanation:**
The **Random Generation** method was chosen for simplicity and reliability in a midterm project. We generate a 6-character short code using the Base62 alphabet (`a-z`, `A-Z`, `0-9`). Uniqueness is strictly enforced using a `UNIQUE INDEX` on the `short_code` column in the PostgreSQL database, and a retry mechanism is implemented in the `UrlService` to handle potential collisions.

---

## 3. Bonus User Story: TTL (Expiration Time) for Shortened Links

**[x] TTL Feature Implemented**

**ENV variable or config key used:**
`LINK_TTL_SECONDS=86400` (Default value, configurable in `.env` file)

**Location of TTL Logic (File + Function):**
Expiration check is performed in: **`app/services/url.py`** (`get_original_url` method) and is triggered via the **`get_redirect`** endpoint in **`app/routers/urls.py`**.

**How TTL cleanup is triggered:**
The physical cleanup of expired records (where `created_at + TTL < now()`) is handled by a background scheduled task.

* **Implementation Model:** **Integrated Scheduler using Python Threading.**
    * This approach allows the cleanup task to run concurrently with the main FastAPI server process.
* **Scheduler Details:** The cleanup logic, originally defined in **`commands/cleanup.py`**, is imported and scheduled to run every **5 minutes** (set in `app/core/scheduler.py`). The scheduler thread is initiated during the FastAPI startup event.
* **Benefit:** Ensures that the cleanup task is always running and automatically starts with the main application, satisfying the requirement for **automated and scheduled functionality**.

---

## 4. Postman Collection (Required)

A **Postman Collection** has been created and includes all four API routes.

### Screenshots (included in GitHub)
For each route, two screenshots have been added: Successful response (2xx/3xx) and Error-handled response (4xx).

**Screenshots are located in:**
The main screenshots are in **`/postman`**. **TTL-related screenshots are located in the sub-directory `/postman/TTL`**.

**Naming Example (Based on Project Naming Convention):**
- `post-urls-201-success.png`
- `post-urls-400-invalid-url.png`
- `get-u-code-302-redirect.png`
- `get-u-code-404-not-found.png`
- `get-urls-200-success.png`
- `get-urls-200-empty-list.png`
- `delete-urls-code-200-success.png`
- `delete-urls-code-404-not-found.png`
- **Bonus TTL Screenshot 1 (Before Expiration):** `TTL/ttl-01-before-expiration-302.png`
- **Bonus TTL Screenshot 2 (After Expiration):** `TTL/ttl-02-after-expiration-404.png`

---

## 5. Startup Guide (Local Development)

The project utilizes Python 3.11+, Poetry for dependency management, and PostgreSQL for the database.

### 5.1 Prerequisites

* Docker (for PostgreSQL)
* Python 3.11+
* Poetry

### 5.2 Setup and Execution

1.  **Install Dependencies:** Navigate to the project root and install the required packages using Poetry:
    ```bash
    poetry install
    ```

2.  **Configure Environment:** Create a `.env` file in the project root and fill in the necessary configuration (DB credentials, TTL):
    ```bash
    cp .env.example .env
    ```

3.  **Start Database (PostgreSQL via Docker):**
    Run the PostgreSQL container with the parameters defined in your `.env` file (adjust user/pass/db name as needed):
    ```bash
    docker run --name url-shortener-db -e POSTGRES_USER=user -e POSTGRES_PASSWORD=pass -e POSTGRES_DB=url_db -p 5432:5432 -d postgres
    ```

4.  **Run Alembic Migrations:** Apply the database schema migrations to create the required tables:
    ```bash
    poetry run alembic upgrade head
    ```

5.  **Start the Server:** Execute the main application file. The server will start on `http://0.0.0.0:8000` and automatically start the TTL scheduler in the background.
    ```bash
    poetry run python main.py
    ```
