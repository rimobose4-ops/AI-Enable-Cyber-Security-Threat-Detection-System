# Project Diagrams (Architecture, DFD, ERD, UML)
These diagrams are written in **Mermaid** so they render directly in VS Code Markdown preview and many documentation tools.

---

## 1) Project Architecture (Three-Tier)

```mermaid
flowchart TB
  subgraph PL[Presentation Layer (UI)]
    UI[Web UI (HTML + Bootstrap)
Login/Register, Dashboard,
Training, Detection, Alerts, Reports]
  end

  subgraph AL[Application Layer (Flask Backend + ML)]
    FLASK[Flask Backend
Routes + Auth + Business Logic]
    ML[ML Engine
Preprocess + Train + Detect]
  end

  subgraph DL[Data Layer (Database + Datasets)]
    DB[(SQLite Database)
Users, Alerts, Model Runs]
    DS[(Datasets)
NSL-KDD CSVs / Uploaded CSVs]
    MF[(Model Files)
.joblib bundles]
    RF[(Reports)
alerts.csv / alerts.pdf]
  end

  UI --> FLASK
  FLASK --> ML

  FLASK --> DB
  ML --> MF
  ML <--> DS
  FLASK --> RF
```

---

## 2) Structure Chart (Modules)

```mermaid
flowchart TB
  ROOT[AI Enabled Cyber Security Threat Detection System]

  ROOT --> UI[User Interface Module]
  ROOT --> PRE[Data Preprocessing Module]
  ROOT --> DET[AI Detection Engine]
  ROOT --> AM[Alert Management Module]
  ROOT --> DBM[Database Module]

  UI --> UI1[Login/Register]
  UI --> UI2[Dashboard]
  UI --> UI3[Threat Results]
  UI --> UI4[Logs & Reports]
  UI --> UI5[Admin Dashboard]

  PRE --> PRE1[Data Cleaning]
  PRE --> PRE2[Encoding (One-Hot)]
  PRE --> PRE3[Missing Value Handling]

  DET --> DET1[Model Training]
  DET --> DET2[Anomaly Scoring]
  DET --> DET3[Risk Level Assignment]

  AM --> AM1[Create Alert]
  AM --> AM2[Store Alert]
  AM --> AM3[Export CSV/PDF]

  DBM --> DB1[Users Table]
  DBM --> DB2[Alerts Table]
  DBM --> DB3[Model Runs Table]
```

---

## 3) Data Flow Diagram (DFD)

### 3.1 DFD (Level-0 / Context)

```mermaid
flowchart LR
  U[User/Admin] -->|Upload CSV, Request Train/Detect| S((Threat Detection System))
  S -->|Alerts, Results, Reports| U
  S -->|Store/Fetch| DB[(SQLite DB)]
  S -->|Read| DS[(Datasets/Uploads)]
  S -->|Save/Load| MF[(Model Files)]
```

### 3.2 DFD (Level-1)

```mermaid
flowchart TB
  U[User/Admin]

  P1((1. Upload Dataset))
  P2((2. Preprocess Data))
  P3((3. Train / Load Model))
  P4((4. Detect Threats))
  P5((5. Generate Alerts))
  P6((6. Store Logs & Reports))

  DS[(CSV Dataset / Uploads)]
  DB[(SQLite DB)]
  MF[(Saved Model Files)]
  RF[(Reports: CSV/PDF)]

  U --> P1 --> DS
  DS --> P2 --> P3
  P3 <--> MF
  P3 --> P4 --> P5 --> DB
  P5 --> U
  DB --> P6 --> RF --> U
```

---

## 4) Entity Relationship Diagram (ERD)

### 4.1 Academic ERD (as per your submission entities)

```mermaid
erDiagram
  USER ||--o{ REPORT : "generates"
  NETWORK_LOG ||--o{ DETECTED_THREAT : "produces"
  USER ||--o{ NETWORK_LOG : "uploads"

  USER {
    int id
    string username
    string role
  }

  NETWORK_LOG {
    int id
    string dataset_name
    datetime uploaded_at
  }

  DETECTED_THREAT {
    int id
    string risk
    string threat_type
    datetime detected_at
  }

  REPORT {
    int id
    string type
    datetime generated_at
  }
```

### 4.2 Implemented ERD (matches the actual database tables in this project)

```mermaid
erDiagram
  USER ||--o{ ALERT : "creates"
  USER ||--o{ MODEL_RUN : "triggers"

  USER {
    int id
    string username
    string email
    string role
    string password_hash
    datetime created_at
  }

  ALERT {
    int id
    datetime created_at
    string source_ip
    string risk
    string threat_type
    string dataset_name
    string details
    int created_by_user_id
  }

  MODEL_RUN {
    int id
    datetime created_at
    string algorithm
    string status
    string dataset_name
    string model_path
    text metrics_json
    int created_by_user_id
  }
```

---

## 5) UML Diagrams

### 5.1 Use Case Diagram (Admin / Analyst)

```mermaid
flowchart LR
  A[Admin]:::actor
  S[Security Analyst]:::actor

  UC1((Login/Register))
  UC2((Train Model))
  UC3((Upload Dataset))
  UC4((Run Detection))
  UC5((View Alerts))
  UC6((Export Reports))
  UC7((Admin Dashboard))

  A --> UC1
  A --> UC2
  A --> UC3
  A --> UC4
  A --> UC5
  A --> UC6
  A --> UC7

  S --> UC1
  S --> UC2
  S --> UC3
  S --> UC4
  S --> UC5
  S --> UC6

  classDef actor fill:#111,stroke:#00ff9a,color:#fff;
```

### 5.2 Class Diagram (Conceptual)

```mermaid
classDiagram
  class User {
    +int id
    +string username
    +string role
    +login()
    +logout()
  }

  class Dataset {
    +string name
    +string path
    +load()
  }

  class Preprocessor {
    +fit_transform(df)
    +transform(df)
  }

  class MLModel {
    +string algorithm
    +train(X)
    +predict(X)
    +score(X)
  }

  class Threat {
    +datetime timestamp
    +string risk
    +string threat_type
    +float anomaly_score
  }

  class Report {
    +string format
    +generate()
  }

  User "1" --> "many" Dataset : uploads
  Dataset --> Preprocessor
  Preprocessor --> MLModel
  MLModel --> Threat : generates
  User --> Report : generates
  Report --> Threat
```

### 5.3 Sequence Diagram (Data Upload → Detection → Alert)

```mermaid
sequenceDiagram
  actor User
  participant UI as Web UI
  participant API as Flask Backend
  participant ML as ML Engine
  participant DB as SQLite DB

  User->>UI: Upload CSV + click Detect
  UI->>API: POST /detect (dataset)
  API->>ML: Load model + preprocess(dataset)
  ML-->>API: Scores + risks + threat types
  API->>DB: Insert Alert records
  DB-->>API: OK
  API-->>UI: Render results + show alert count
  UI-->>User: Display threats on dashboard
```
