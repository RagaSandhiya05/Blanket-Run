# 🧣 Blanket Run — Community Blanket Distribution Platform

\<p align="center">
&#x20; \<strong>Connecting donations, volunteers, and shelters to bring warmth to communities.\</strong>
\</p>

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.12-blue?logo=python\&logoColor=white)" alt="Python 3.12" />
&#x20; \<img src="[https://img.shields.io/badge/AWS-SAM-orange?logo=amazonaws&logoColor=white](https://img.shields.io/badge/AWS-SAM-orange?logo=amazonaws\&logoColor=white)" alt="AWS SAM" />
&#x20; \<img src="[https://img.shields.io/badge/Amazon-DynamoDB-4053D6?logo=amazondynamodb&logoColor=white](https://img.shields.io/badge/Amazon-DynamoDB-4053D6?logo=amazondynamodb\&logoColor=white)" alt="DynamoDB" />
&#x20; \<img src="[https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JavaScript-E34F26?logo=html5&logoColor=white](https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JavaScript-E34F26?logo=html5\&logoColor=white)" alt="Frontend" />
&#x20; \<img src="[https://img.shields.io/badge/Status-Locally%20Tested-success](https://img.shields.io/badge/Status-Locally%20Tested-success)" alt="Locally Tested" />
\</p>

---

## 📌 Overview

**Blanket Run** is a volunteer coordination and resource distribution platform designed to simplify the distribution of donated blankets and winter clothing to shelters and communities in need.

During colder months, donated resources need to reach the right people at the right time. However, coordinating donations, collection points, volunteers, and shelter requirements through disconnected communication channels can make the process difficult to manage.

Blanket Run addresses this challenge through a centralized dashboard that allows coordinators to monitor available donation bundles, manage shelter requirements, and track volunteer claims.

The platform brings the essential stages of community distribution into one organized workflow.

## 💡 Why Blanket Run?

Community donation drives often involve multiple participants:

- Donors contribute blankets and winter clothing.
- Volunteers collect and distribute donated items.
- Collection points organize available resources.
- Shelters communicate their requirements.
- Coordinators monitor distribution progress.

Without a centralized system, information can become fragmented, duplicate claims may occur, and resources may not reach the locations that need them.

Blanket Run aims to make this process more transparent, organized, and efficient through a simple digital coordination platform.

## ✨ Key Features

### 1. Donation Bundle Management

- View available donation bundles.
- Explore collection points and item categories.
- Track bundle quantities and availability.
- Filter bundles based on relevant information.

### 2. Volunteer Claim Management

- Allow volunteers to claim available bundles.
- Record volunteer details and pickup information.
- Update bundle availability after a successful claim.
- Prevent duplicate claims through backend validation and conditional database operations.

### 3. Shelter Request Management

- Create shelter requests for required winter supplies.
- View submitted shelter requirements.
- Organize requests by shelter and item category.
- Monitor the demand for blankets and winter clothing.

### 4. Impact and Activity Dashboard

- Display key distribution statistics.
- Track available and claimed bundles.
- Present recent volunteer activity.
- Provide a centralized overview of distribution operations.

### 5. Responsive User Interface

- Modern dark navy and teal visual theme.
- Dashboard cards and glassmorphism-inspired panels.
- Sidebar-based navigation.
- Responsive layouts for desktop and mobile screens.
- Clear visual indicators for important information and actions.

### 6. Backend Validation and Reliability

- Validate incoming API requests.
- Handle missing or invalid input.
- Return meaningful HTTP status codes.
- Handle unsuccessful and duplicate claim attempts.
- Protect against concurrent claims of the same bundle.

---

## 🏗️ Architecture and Design Approach

Blanket Run follows a serverless-oriented architecture using AWS services, with local development and testing supported through Docker, DynamoDB Local, and AWS SAM CLI.

### System Architecture

```mermaid
flowchart TD
    A["Volunteer / Coordinator"] --> B["Frontend Dashboard"]
    B --> C["HTML, CSS and JavaScript"]
    C --> D["API Gateway HTTP API"]
    D --> E["AWS Lambda Functions"]
    E --> F["DynamoDB"]
    F --> G["Bundles Table"]
    F --> H["Claims Table"]
    F --> I["Shelter Requests Table"]

    J["DynamoDB Local"] -. "Local Development" .-> F
    K["AWS SAM CLI"] -. "Local API Runtime" .-> E
```

### Architecture Components

| Component   | Responsibility                                       |
| ----------- | ---------------------------------------------------- |
| Frontend    | Displays the dashboard and handles user interactions |
| API Gateway | Defines HTTP endpoints for application operations    |
| AWS Lambda  | Executes backend business logic                      |
| DynamoDB    | Stores bundles, claims, and shelter requests         |
| AWS SAM CLI | Builds and runs the serverless application locally   |
| Docker      | Runs the local DynamoDB environment                  |

### Backend Design

The backend is organized around independent Lambda handlers, with each handler responsible for a specific operation.

This separation makes the application easier to maintain, test, and extend.

The main operations include:

- Retrieving donation bundles.
- Claiming a bundle.
- Creating shelter requests.
- Listing shelter requests.
- Retrieving claim activity.

A key reliability consideration is preventing two volunteers from successfully claiming the same bundle. The claim workflow uses conditional database operations so that competing requests cannot both claim an already-claimed bundle.

---

## 🛠️ Technology Stack

### Frontend

- **HTML5** — Application structure.
- **CSS3** — Styling, responsive layouts, and dashboard presentation.
- **JavaScript** — Dynamic content, API communication, and interactive functionality.

### Backend

- **Python 3.12** — Backend implementation.
- **AWS Lambda** — Serverless application logic.
- **Amazon API Gateway HTTP API** — REST-style API access.
- **Boto3** — Python SDK for DynamoDB interaction.

### Database

- **Amazon DynamoDB** — NoSQL data storage.
- **DynamoDB Local** — Local database development and testing.

### Development and Testing Tools

- **AWS SAM CLI** — Serverless application build and local API execution.
- **Docker** — Local database container.
- **AWS CLI** — AWS command-line tooling.
- **Visual Studio Code** — Development environment.
- **PowerShell** — Local development commands.
- **Git and GitHub** — Version control and source management.

---

## 📂 Project Structure

```text
blanket-run/
│
├── backend/
│   ├── db.py
│   ├── get_bundles.py
│   ├── claim_bundle.py
│   ├── create_shelter_request.py
│   ├── list_shelter_requests.py
│   ├── list_claims.py
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   ├── login.html
│   ├── login.css
│   ├── login.js
│   └── assets/
│
├── seed/
│   └── [Database seed files]
│
├── tests/
│   └── [Backend and integration tests]
│
├── env.local.json
├── template.yaml
├── README.md
└── .gitignore
```

> Generated directories such as `.venv/` and `.aws-sam/` are local development artifacts and should not be committed to the repository.

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following tools before running the application:

- Python 3.12
- Docker Desktop
- AWS SAM CLI
- AWS CLI
- Git
- A code editor such as Visual Studio Code

### 1. Clone the Repository

```bash
git clone https://github.com/RagaSandhiya05/blanket-run.git
```

Navigate into the project directory:

```bash
cd blanket-run
```

### 2. Create and Activate a Python Virtual Environment

On Windows PowerShell:

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Start DynamoDB Local

Ensure Docker Desktop is running.

If the existing local DynamoDB container is not running, start it:

```powershell
docker start blanket-run-dynamodb
```

For a first-time setup, create a DynamoDB Local container using the official image:

```powershell
docker run -d `
  --name blanket-run-dynamodb `
  -p 8000:8000 `
  amazon/dynamodb-local `
  -jar DynamoDBLocal.jar -sharedDb
```

Verify the container:

```powershell
docker ps
```

### 4. Configure Local Environment Variables

The project uses `env.local.json` to provide environment variables to the local SAM runtime.

Configure the local DynamoDB endpoint as:

```text
http://host.docker.internal:8000
```

Ensure the configured table names match the tables defined in the SAM template:

- `BlanketRun-Bundles`
- `BlanketRun-Claims`
- `BlanketRun-ShelterRequests`

Keep local configuration files and credentials out of public repositories.

### 5. Build the Backend

Validate the SAM template:

```powershell
sam validate --lint
```

Build the application:

```powershell
sam build
```

### 6. Start the Local API

Run the local API:

```powershell
sam local start-api --env-vars .\env.local.json --port 3000
```

The backend API will be available at:

```text
http://127.0.0.1:3000
```

### 7. Launch the Frontend

Open the frontend `index.html` through a local development server or browser setup configured for the application.

Ensure the frontend API base URL points to:

```javascript
http://127.0.0.1:3000
```

The dashboard can now communicate with the local backend.

---

## 🔌 API Reference

The application exposes the following HTTP endpoints through AWS SAM.

| Method | Endpoint                    | Description                       |
| ------ | --------------------------- | --------------------------------- |
| GET    | `/bundles`                  | Retrieve donation bundles         |
| POST   | `/bundles/{bundleId}/claim` | Claim an available bundle         |
| GET    | `/shelter-requests`         | Retrieve shelter requests         |
| POST   | `/shelter-requests`         | Create a shelter request          |
| GET    | `/claims`                   | Retrieve volunteer claim activity |

### Example 1: Retrieve Donation Bundles

```bash
curl http://127.0.0.1:3000/bundles
```

### Example 2: Retrieve Shelter Requests

```bash
curl http://127.0.0.1:3000/shelter-requests
```

### Example 3: Retrieve Claims

```bash
curl http://127.0.0.1:3000/claims
```

### Example 4: Create a Shelter Request

```bash
curl -X POST http://127.0.0.1:3000/shelter-requests \
  -H "Content-Type: application/json" \
  -d '{
    "shelterName": "Green Valley Shelter",
    "itemType": "Blankets",
    "quantityNeeded": 35
  }'
```

### Example 5: Claim a Donation Bundle

```bash
curl -X POST http://127.0.0.1:3000/bundles/BUNDLE-002/claim \
  -H "Content-Type: application/json" \
  -d '{
    "volunteerName": "Volunteer Example",
    "pickupTime": "2026-12-20 10:00 AM"
  }'
```

The API validates requests and returns appropriate responses based on whether the operation succeeds, the requested resource exists, or the request conflicts with the current bundle status.

*Note: The example request bodies illustrate the application workflow. Use the exact required fields and formats implemented by the corresponding backend handlers.*

---

## 🧪 Testing and Validation

Testing focuses on both individual backend operations and the complete application workflow.

The following scenarios have been exercised during local development:

- Retrieving all available bundles.
- Filtering bundle results.
- Retrieving shelter requests.
- Creating new shelter requests.
- Successfully claiming an available bundle.
- Rejecting duplicate claims.
- Handling nonexistent bundle identifiers.
- Validating invalid or incomplete requests.
- Handling concurrent claim attempts.
- Verifying frontend-to-backend API communication.

### Concurrent Claim Validation

One important scenario involves two volunteers attempting to claim the same bundle simultaneously.

The expected behavior is:

1. Both requests attempt to claim the same bundle.
2. The database conditional operation allows only one successful claim.
3. The competing request receives a conflict response.
4. The bundle is not assigned to multiple volunteers.

This helps maintain data consistency during concurrent operations.

---

## ⚠️ Known Limitations

Blanket Run is currently developed and validated in a local environment.

The following limitations should be considered:

- The current setup uses local DynamoDB rather than a deployed production database.
- The API runs through AWS SAM Local during development.
- The application does not currently implement production-grade authentication or role-based access control.
- Real-world donor, volunteer, and shelter integrations are not included.
- Notifications and automated distribution alerts are not implemented.
- Operational monitoring and production deployment configuration remain future work.

The existing demo sign-in interface should not be treated as secure user authentication.

---

## 🚀 Future Improvements

Blanket Run can be extended into a more comprehensive community resource coordination platform.

Potential improvements include:

- **Secure Authentication:** Integrate Amazon Cognito and role-based access for coordinators and volunteers.
- **Real-Time Updates:** Introduce live dashboard updates when bundles are claimed or shelter requests are submitted.
- **Smart Resource Matching:** Match available donation bundles with shelter requirements based on item type, quantity, and location.
- **Notification System:** Send automated notifications for new requests, successful claims, and pickup updates.
- **Location-Based Coordination:** Add maps and distance-based collection point discovery.
- **Analytics Dashboard:** Provide insights into distribution performance, resource availability, and community impact.
- **Cloud Deployment:** Deploy the application using AWS services with appropriate access controls and monitoring.

---

## 🌍 Project Impact

Blanket Run demonstrates how technology can support community-driven initiatives by improving coordination between donors, volunteers, and shelters.

By bringing donation tracking, volunteer claims, and shelter requirements into one platform, the application aims to reduce coordination overhead and make winter-resource distribution more organized.

**The goal is simple: make every donation count and help warmth reach the people who need it.**

---

## 👩‍💻 Developer

**Raga Sandhiya R.**

Computer Science and Engineering | AI & Full-Stack Development

GitHub: [@RagaSandhiya05](https://github.com/RagaSandhiya05)

Project Repository: [Blanket Run](https://github.com/RagaSandhiya05/blanket-run)

---

\<p align="center">   \<strong>Built with purpose. Powered by technology. Driven by community. ❤️\</strong> \</p>

---

<p align="center">
  **This project was developed as part of [WeMakeDevs AWS Winter](https://www.wemakedevs.org/aws/winter).**
</p>