"""
Structured technical skill dictionary, synonym mappings, domain descriptions,
and role-responsibility taxonomy for SKILLORA's NLP & TF-IDF engine.
"""

SKILL_CATALOG = {
    # Frontend
    "React": {
        "category": "Frontend",
        "aliases": ["react", "reactjs", "react.js", "next.js", "nextjs"],
        "context": "frontend user interface spa web app dashboard components react",
    },
    "JavaScript": {
        "category": "Frontend",
        "aliases": ["javascript", "js", "es6", "ecmascript"],
        "context": "browser scripting frontend web logic interactive client",
    },
    "TypeScript": {
        "category": "Frontend",
        "aliases": ["typescript", "ts"],
        "context": "typed javascript scalable frontend web application",
    },
    "HTML": {
        "category": "Frontend",
        "aliases": ["html", "html5", "markup"],
        "context": "web page structure semantic frontend browser",
    },
    "CSS": {
        "category": "Frontend",
        "aliases": ["css", "css3", "scss", "sass"],
        "context": "styling responsive layout web design frontend",
    },
    "Tailwind CSS": {
        "category": "Frontend",
        "aliases": ["tailwind", "tailwindcss", "tailwind css"],
        "context": "utility css modern ui styling responsive dashboard",
    },
    "Vue.js": {
        "category": "Frontend",
        "aliases": ["vue", "vuejs", "vue.js", "nuxt"],
        "context": "frontend spa progressive web framework",
    },
    # Backend
    "Python": {
        "category": "Backend",
        "aliases": ["python", "python3", "py"],
        "context": "backend server api machine learning data scripting automation",
    },
    "FastAPI": {
        "category": "Backend",
        "aliases": ["fastapi", "fast api"],
        "context": "python rest api async microservice backend web server",
    },
    "Django": {
        "category": "Backend",
        "aliases": ["django", "drf", "django rest"],
        "context": "python fullstack web backend orm admin portal",
    },
    "Flask": {
        "category": "Backend",
        "aliases": ["flask"],
        "context": "lightweight python web api server microservice",
    },
    "Node.js": {
        "category": "Backend",
        "aliases": ["node", "nodejs", "node.js", "express", "expressjs"],
        "context": "javascript server runtime rest api websocket backend",
    },
    "Java": {
        "category": "Backend",
        "aliases": ["java", "spring", "spring boot", "springboot"],
        "context": "enterprise backend microservice jvm api server",
    },
    "REST APIs": {
        "category": "Backend",
        "aliases": ["rest", "rest api", "rest apis", "restful", "api", "endpoints"],
        "context": "http json integration client server backend communication",
    },
    "GraphQL": {
        "category": "Backend",
        "aliases": ["graphql", "apollo"],
        "context": "typed query api schema backend data fetching",
    },
    # AI / Machine Learning
    "Machine Learning": {
        "category": "AI/ML",
        "aliases": ["machine learning", "ml", "predictive model", "prediction", "classification", "regression", "recommendation"],
        "context": "ai prediction classification risk scoring intelligent matching diagnosis forecast",
    },
    "Scikit-learn": {
        "category": "AI/ML",
        "aliases": ["scikit-learn", "sklearn", "scikit learn"],
        "context": "classification regression clustering tfidf cosine similarity machine learning",
    },
    "Pandas": {
        "category": "AI/ML",
        "aliases": ["pandas", "dataframe"],
        "context": "tabular data preprocessing cleaning csv analytics feature engineering",
    },
    "NumPy": {
        "category": "AI/ML",
        "aliases": ["numpy", "numerical"],
        "context": "linear algebra matrix vector calculation scientific computing",
    },
    "Deep Learning": {
        "category": "AI/ML",
        "aliases": ["deep learning", "neural network", "cnn", "rnn", "transformer"],
        "context": "neural network image classification speech vision ai",
    },
    "PyTorch": {
        "category": "AI/ML",
        "aliases": ["pytorch", "torch"],
        "context": "deep learning neural model training computer vision nlp",
    },
    "TensorFlow": {
        "category": "AI/ML",
        "aliases": ["tensorflow", "keras"],
        "context": "deep learning neural network inference model deployment",
    },
    "NLP": {
        "category": "AI/ML",
        "aliases": ["nlp", "natural language processing", "text analysis", "sentiment", "chatbot", "llm", "rag"],
        "context": "text extraction chatbot summarization document parsing language model",
    },
    "Computer Vision": {
        "category": "AI/ML",
        "aliases": ["computer vision", "opencv", "image processing", "object detection", "ocr"],
        "context": "camera image recognition detection scanning attendance medical scan",
    },
    # Data & Databases
    "SQL": {
        "category": "Database",
        "aliases": ["sql", "postgresql", "postgres", "mysql", "sqlite", "rdbms"],
        "context": "relational database structured storage queries joins persistence",
    },
    "Database Design": {
        "category": "Database",
        "aliases": ["database", "database design", "schema", "orm", "sqlalchemy", "data modeling"],
        "context": "tables schema relationships normalization persistence storage backend",
    },
    "MongoDB": {
        "category": "Database",
        "aliases": ["mongodb", "mongo", "nosql"],
        "context": "document store nosql json database flexible schema",
    },
    "Data Visualization": {
        "category": "Data",
        "aliases": ["data visualization", "charts", "recharts", "plotly", "tableau", "power bi", "dashboard analytics"],
        "context": "graphs metrics reporting insights analytics dashboard visualization",
    },
    "Data Analysis": {
        "category": "Data",
        "aliases": ["data analysis", "eda", "analytics", "statistics", "excel"],
        "context": "statistical insights trends metrics reporting exploration",
    },
    # UI/UX & Design
    "UI/UX": {
        "category": "Design",
        "aliases": ["ui/ux", "ui ux", "user experience", "user interface", "ux", "usability"],
        "context": "user flow wireframes accessibility interface human centered design",
    },
    "Figma": {
        "category": "Design",
        "aliases": ["figma", "prototyping", "wireframing", "mockup"],
        "context": "interactive prototype design system visual layout components",
    },
    # Cloud & DevOps
    "Docker": {
        "category": "Cloud/DevOps",
        "aliases": ["docker", "container", "containers", "containerization"],
        "context": "deployment reproducible packaging microservice cloud hosting",
    },
    "AWS": {
        "category": "Cloud/DevOps",
        "aliases": ["aws", "amazon web services", "ec2", "s3", "lambda"],
        "context": "cloud infrastructure scalable hosting storage serverless",
    },
    "CI/CD": {
        "category": "Cloud/DevOps",
        "aliases": ["ci/cd", "github actions", "devops", "deployment", "pipeline"],
        "context": "automated testing build release production cloud deployment",
    },
    "Git": {
        "category": "Cloud/DevOps",
        "aliases": ["git", "github", "version control"],
        "context": "collaboration branching code review repository",
    },
    # Mobile & IoT & Security
    "React Native": {
        "category": "Mobile",
        "aliases": ["react native", "expo", "mobile app"],
        "context": "cross platform ios android smartphone campus app",
    },
    "Flutter": {
        "category": "Mobile",
        "aliases": ["flutter", "dart"],
        "context": "mobile ios android cross platform ui app",
    },
    "IoT": {
        "category": "Hardware/IoT",
        "aliases": ["iot", "internet of things", "arduino", "raspberry pi", "esp32", "sensor", "sensors", "mqtt"],
        "context": "smart campus hardware telemetry sensors energy monitoring embedded",
    },
    "Cybersecurity": {
        "category": "Security",
        "aliases": ["security", "cybersecurity", "authentication", "jwt", "oauth", "encryption", "rbac"],
        "context": "privacy secure login access control vulnerability protection",
    },
}

ROLE_DEFINITIONS = {
    "Machine Learning Developer": {
        "trigger_skills": ["Machine Learning", "Scikit-learn", "Pandas", "NumPy", "Deep Learning", "PyTorch", "TensorFlow", "NLP", "Computer Vision"],
        "core_skills": ["Python", "Scikit-learn", "Pandas"],
        "responsibilities": [
            "Design data preprocessing, feature extraction, and training/evaluation pipelines.",
            "Implement explainable ML/NLP scoring or predictive models in Python.",
            "Validate model accuracy, handle edge cases, and expose inference helpers to the API layer.",
        ],
    },
    "Frontend Developer": {
        "trigger_skills": ["React", "JavaScript", "TypeScript", "HTML", "CSS", "Tailwind CSS", "Vue.js", "Data Visualization"],
        "core_skills": ["React", "JavaScript", "HTML", "CSS"],
        "responsibilities": [
            "Build responsive, accessible user interfaces and reusable component architecture.",
            "Integrate frontend views with backend REST APIs and handle loading/error states.",
            "Implement interactive data visualizations and intuitive user workflows.",
        ],
    },
    "Backend Developer": {
        "trigger_skills": ["Python", "FastAPI", "Django", "Flask", "Node.js", "Java", "REST APIs", "GraphQL", "Cybersecurity"],
        "core_skills": ["Python", "FastAPI", "REST APIs"],
        "responsibilities": [
            "Architect modular REST APIs with strict schema validation and error handling.",
            "Implement authentication, authorization, and business logic orchestration.",
            "Connect AI/ML processing modules and database persistence cleanly.",
        ],
    },
    "Database Developer": {
        "trigger_skills": ["SQL", "Database Design", "MongoDB"],
        "core_skills": ["SQL", "Database Design"],
        "responsibilities": [
            "Model normalized relational tables, foreign keys, constraints, and indexes.",
            "Write efficient queries, migrations, and seed scripts for reliable persistence.",
            "Ensure data integrity and safe query handling across modules.",
        ],
    },
    "UI/UX Designer": {
        "trigger_skills": ["UI/UX", "Figma"],
        "core_skills": ["UI/UX", "Figma"],
        "responsibilities": [
            "Design user journeys, wireframes, and cohesive dark/light visual design systems.",
            "Conduct usability checks to minimize friction across student and team workflows.",
            "Provide interactive prototypes and component specifications to frontend engineers.",
        ],
    },
    "Data Analyst": {
        "trigger_skills": ["Data Analysis", "Data Visualization", "Pandas", "SQL"],
        "core_skills": ["Data Analysis", "Pandas", "Data Visualization"],
        "responsibilities": [
            "Clean and explore domain datasets to uncover actionable trends and KPIs.",
            "Define metrics and design dashboard chart specifications for decision-makers.",
        ],
    },
    "Mobile App Developer": {
        "trigger_skills": ["React Native", "Flutter"],
        "core_skills": ["React Native", "REST APIs"],
        "responsibilities": [
            "Develop cross-platform iOS/Android screens with offline-resilient API syncing.",
            "Implement push notifications and mobile-first campus interactions.",
        ],
    },
    "Cloud & DevOps Engineer": {
        "trigger_skills": ["Docker", "AWS", "CI/CD", "Git"],
        "core_skills": ["Docker", "CI/CD", "Git"],
        "responsibilities": [
            "Containerize frontend and backend services and configure environment variables.",
            "Set up automated testing pipelines, CORS policies, and public cloud deployment.",
        ],
    },
    "IoT Systems Engineer": {
        "trigger_skills": ["IoT"],
        "core_skills": ["IoT", "Python", "REST APIs"],
        "responsibilities": [
            "Interface microcontrollers and sensors with telemetry ingestion endpoints.",
            "Ensure reliable edge-to-cloud packet transmission and alert thresholds.",
        ],
    },
}

PROJECT_ARCHETYPES = [
    {
        "domain": "Healthcare & Clinical AI",
        "text": "healthcare patient hospital diagnosis symptom medical triage clinical prediction health records",
        "implied_skills": ["Python", "Machine Learning", "Scikit-learn", "Pandas", "FastAPI", "React", "SQL", "Database Design"],
        "modules": ["Patient Intake & Risk Assessment", "ML Prediction Engine", "Clinician Analytics Dashboard", "Secure Records Persistence"],
    },
    {
        "domain": "Campus Sustainability & Smart IoT",
        "text": "campus energy water waste sustainability smart building sensor iot monitoring environment hostel electricity",
        "implied_skills": ["IoT", "Python", "FastAPI", "React", "Data Visualization", "SQL", "Database Design"],
        "modules": ["Sensor Telemetry Ingestion", "Anomaly & Usage Forecasting", "Campus Sustainability Dashboard", "Alert & Action Workflow"],
    },
    {
        "domain": "EdTech & Student Collaboration",
        "text": "student learning campus hackathon study collaboration peer mentoring quiz course timetable grades",
        "implied_skills": ["React", "Tailwind CSS", "Python", "FastAPI", "REST APIs", "SQL", "UI/UX", "NLP"],
        "modules": ["Student Profiles & Authentication", "Intelligent Matching & Discovery", "Collaboration Requests", "Project Workspace & Tracking"],
    },
    {
        "domain": "FinTech & Campus Expense Analytics",
        "text": "finance budget expense payment fraud detection transaction splitwise wallet billing analytics",
        "implied_skills": ["Python", "FastAPI", "React", "SQL", "Database Design", "Machine Learning", "Data Visualization", "Cybersecurity"],
        "modules": ["Transaction Ledger & Auth", "Anomaly/Spending Analyzer", "Interactive Budget Charts", "Automated Settlement Engine"],
    },
    {
        "domain": "Civic / Safety & Vision AI",
        "text": "safety emergency sos detection vision camera cctv attendance traffic alert report civic grievance",
        "implied_skills": ["Python", "Computer Vision", "Deep Learning", "FastAPI", "React", "SQL", "REST APIs"],
        "modules": ["Media Capture & Inference Pipeline", "Incident Triage API", "Live Alert Dashboard", "Audit Log Database"],
    },
]
