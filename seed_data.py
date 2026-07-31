"""
Seeds the bot's configured MongoDB collection (MONGO_DB_NAME /
MONGO_COLLECTION_NAME) with Bharathikannan Ilanchezhiyan's profile, so the
Telegram bot can answer questions about his experience, skills, and
projects.

Safe to re-run: existing documents inserted by this script (identified by
their "type" field) are replaced on every run.

To seed different content for another deployment, replace the data below
with your own — the bot itself needs no code changes.

Usage:
    python seed_data.py
"""
from database import collection

PROFILE = {
    "type": "profile",
    "name": "Bharathikannan Ilanchezhiyan",
    "title": "Software Engineer",
    "subtitle": "Full-Stack .NET, Angular, Azure Cloud & AI",
    "location": "Singapore",
    "tagline": (
        "10+ years designing, building, and shipping robust software — from "
        "C#/.NET REST APIs to Angular front-ends, Azure cloud infrastructure, "
        "and GenAI/agentic AI systems like this chat assistant."
    ),
    "contact": {
        "email": "i.bharathikannan@gmail.com",
        "phone": "+65 9716 6797",
    },
}

EDUCATION = [
    {
        "type": "education",
        "id": "bachelors-anna-university",
        "degree": "Bachelor of Computer Science & Engineering",
        "institution": "Anna University",
        "location": "Chennai, India",
        "description": (
            "Foundation in computer science, data structures, algorithms, and "
            "software engineering that launched a 10+ year engineering career."
        ),
    },
    {
        "type": "education",
        "id": "gradip-nus",
        "degree": "Graduate Diploma in System Analysis",
        "institution": "National University of Singapore (NUS)",
        "location": "Singapore",
        "description": (
            "Advanced systems analysis and design coursework, bridging hands-on "
            "engineering experience with formal systems thinking."
        ),
    },
    {
        "type": "education",
        "id": "masters-ai-nus",
        "degree": "Master of Science in Artificial Intelligence Systems",
        "institution": "National University of Singapore (NUS)",
        "location": "Singapore",
        "description": (
            "Graduate study in AI systems — machine learning, deep learning, NLP, "
            "computer vision, generative AI, and agentic AI architectures, building "
            "on a full-stack engineering foundation."
        ),
    },
]

SKILLS = [
    {
        "type": "skill",
        "id": "csharp",
        "name": "C#",
        "category": "Backend",
        "description": (
            "10+ years writing C# across every role, most recently at Tata Consulting "
            "Services designing REST APIs and backend modules."
        ),
    },
    {
        "type": "skill",
        "id": "dotnet",
        "name": ".NET Core",
        "category": "Backend",
        "description": (
            "Architected and developed web portals, REST API services, and batch jobs "
            "in .NET Core / .NET Framework at TCS, Samsung SDS, NCS, and on the IRAS "
            "Budget Project via Avanade/Accenture."
        ),
    },
    {
        "type": "skill",
        "id": "entity-framework",
        "name": "Entity Framework",
        "category": "Backend",
        "description": (
            "Used Entity Framework at TCS to build backend modules with clean "
            "integration to Angular/TypeScript front-ends."
        ),
    },
    {
        "type": "skill",
        "id": "python",
        "name": "Python",
        "category": "Backend",
        "description": (
            "Wrote production Python at Samsung SDS, plus completed IBM's Python for "
            "Data Science, AI & Development and Databases and SQL for Data Science "
            "coursework."
        ),
    },
    {
        "type": "skill",
        "id": "angular",
        "name": "Angular",
        "category": "Frontend",
        "description": (
            "Hands-on Angular front-end development at Samsung SDS and TCS, building "
            "web portal UIs that integrate with C#/.NET REST APIs."
        ),
    },
    {
        "type": "skill",
        "id": "typescript",
        "name": "TypeScript",
        "category": "Frontend",
        "description": "TypeScript, JavaScript, and jQuery across Angular front-end projects.",
    },
    {
        "type": "skill",
        "id": "sql-server",
        "name": "SQL Server",
        "category": "Database",
        "description": (
            "Architected and optimized SQL Server (and MySQL, DB2) schemas at TCS, "
            "enhancing data integrity and query performance; MS-SQL used across most roles."
        ),
    },
    {
        "type": "skill",
        "id": "azure",
        "name": "Microsoft Azure",
        "category": "Cloud",
        "description": (
            "Configured Azure cloud services and built serverless, event-driven "
            "solutions with Azure Function Apps at TCS; cloud hosting experience at "
            "Samsung SDS too."
        ),
    },
    {
        "type": "skill",
        "id": "azure-devops",
        "name": "Azure DevOps",
        "category": "DevOps",
        "description": (
            "Built and maintained CI/CD pipelines with Azure DevOps and GitHub Actions "
            "at TCS and Samsung SDS, reducing deployment time and manual errors."
        ),
    },
    {
        "type": "skill",
        "id": "git",
        "name": "Git",
        "category": "DevOps",
        "description": "Git, GitHub, GitLab, and TFS for version control across every role since 2015.",
    },
    {
        "type": "skill",
        "id": "scikit-learn",
        "name": "scikit-learn",
        "category": "AI & Machine Learning",
        "description": (
            "Classical ML — regression, classification, clustering, and pipeline "
            "design — as part of NUS's Master's in AI Systems coursework and projects."
        ),
    },
    {
        "type": "skill",
        "id": "tensorflow",
        "name": "TensorFlow",
        "category": "AI & Machine Learning",
        "description": "Building and training deep learning models with TensorFlow for the Master's in AI Systems program.",
    },
    {
        "type": "skill",
        "id": "keras",
        "name": "Keras",
        "category": "AI & Machine Learning",
        "description": "Rapid neural network prototyping with Keras on top of TensorFlow.",
    },
    {
        "type": "skill",
        "id": "pytorch",
        "name": "PyTorch",
        "category": "AI & Machine Learning",
        "description": "Deep learning model development and experimentation with PyTorch.",
    },
    {
        "type": "skill",
        "id": "nlp",
        "name": "NLP",
        "category": "AI & Machine Learning",
        "description": "Natural language processing — text classification, embeddings, and language model fine-tuning.",
    },
    {
        "type": "skill",
        "id": "computer-vision",
        "name": "Computer Vision",
        "category": "AI & Machine Learning",
        "description": "Image classification, object detection, and vision model pipelines.",
    },
    {
        "type": "skill",
        "id": "genai",
        "name": "Generative AI",
        "category": "AI & Machine Learning",
        "description": "Designing applications on top of large language models — this very chat assistant is one example.",
    },
    {
        "type": "skill",
        "id": "agentic-ai",
        "name": "Agentic AI",
        "category": "AI & Machine Learning",
        "description": "Building autonomous, tool-using AI agents, powering this bot's own backend.",
    },
    {
        "type": "skill",
        "id": "langchain",
        "name": "LangChain",
        "category": "AI & Machine Learning",
        "description": "Composing LLM-powered chains and retrieval pipelines with LangChain.",
    },
    {
        "type": "skill",
        "id": "langgraph",
        "name": "LangGraph",
        "category": "AI & Machine Learning",
        "description": "Building stateful, multi-step agent workflows as graphs with LangGraph.",
    },
    {
        "type": "skill",
        "id": "fastapi",
        "name": "FastAPI",
        "category": "Backend",
        "description": (
            "Building AI/ML-powered backend APIs — FastAPI, MongoDB, and "
            "Groq-hosted LLMs serving chat assistants like this one."
        ),
    },
]

SERVICES = [
    {
        "type": "service",
        "title": "Web & API Development",
        "description": "Designing and building robust web portals and REST APIs with C#, .NET Core, and Angular.",
    },
    {
        "type": "service",
        "title": "Cloud & DevOps",
        "description": "Architecting Azure cloud solutions and CI/CD pipelines with Azure DevOps and GitHub Actions.",
    },
    {
        "type": "service",
        "title": "Database Design",
        "description": "Designing and optimizing SQL Server, MySQL, and DB2 schemas for performance and integrity.",
    },
    {
        "type": "service",
        "title": "GenAI & Agentic AI Apps",
        "description": (
            "Designing and building LLM-powered applications — chat assistants, RAG "
            "pipelines, and autonomous tool-using agents with LangChain, LangGraph, "
            "and Pydantic AI."
        ),
    },
    {
        "type": "service",
        "title": "Machine Learning",
        "description": (
            "Building predictive models and end-to-end ML pipelines with "
            "scikit-learn — regression, classification, clustering, and feature "
            "engineering."
        ),
    },
    {
        "type": "service",
        "title": "Deep Learning",
        "description": (
            "Designing and training neural networks with TensorFlow, Keras, and "
            "PyTorch, from prototyping to production-ready models."
        ),
    },
    {
        "type": "service",
        "title": "Computer Vision",
        "description": (
            "Image classification, object detection, and vision model pipelines "
            "for real-world visual data."
        ),
    },
    {
        "type": "service",
        "title": "Natural Language Processing",
        "description": (
            "Text classification, embeddings, and language model fine-tuning for "
            "extracting meaning and structure from unstructured text."
        ),
    },
]

PROJECTS = [
    {
        "type": "project",
        "name": "AI-Powered Portfolio & Chat Assistant",
        "description": (
            "An Angular front-end talking to a FastAPI + MongoDB backend, with a "
            "Groq-hosted LLM (via Pydantic AI) answering visitor questions live, "
            "grounded in real resume data."
        ),
        "technologies": ["Angular", "FastAPI", "MongoDB", "Groq", "Pydantic AI", "Three.js"],
        "link": "#",
    },
    {
        "type": "project",
        "name": "Student Exam Performance Indicator",
        "description": (
            "An end-to-end ML web app predicting a student's math exam score from "
            "demographic and academic inputs. FastAPI backend serving a scikit-learn "
            "regression pipeline, Angular front-end, packaged as a single multi-stage "
            "Docker image and deployed to Azure via GitHub Actions CI/CD."
        ),
        "technologies": ["FastAPI", "Angular", "scikit-learn", "Docker", "Azure", "GitHub Actions"],
        "link": "https://student-performance-prediction-ml-docker-gkbseec6fhhtddbe.japaneast-01.azurewebsites.net/",
    },
    {
        "type": "project",
        "name": "Loan Approval ML System — Two-Stage Predictor",
        "description": (
            "An end-to-end two-stage ML pipeline for loan approval: a scikit-learn "
            "RandomForest classifier decides approve/reject, then a second "
            "RandomForest regressor estimates the loan amount for approved "
            "applicants. Streamlit front-end, containerized with Docker, built and "
            "pushed to Azure Container Registry via GitHub Actions, and deployed to "
            "Azure App Service for Containers."
        ),
        "technologies": ["Python", "scikit-learn", "Streamlit", "Docker", "Azure", "Azure Container Registry", "GitHub Actions"],
        "link": "https://loanapprovaldetection-fddrhfcqfffsf3gc.japaneast-01.azurewebsites.net/",
    },
    {
        "type": "project",
        "name": "OncoScan AI — Brain & Breast Cancer Detection",
        "description": (
            "A computer vision system for brain and breast cancer detection from "
            "medical imaging, powered by a custom trigonometric-kernel CNN "
            "(TrigConv2D) built in TensorFlow/Keras, with Grad-CAM visualizations "
            "for explainability. FastAPI backend serves both the inference API and "
            "an HTML/JS frontend; the model is hosted on Hugging Face Hub and "
            "pulled at runtime. Containerized with Docker, pushed to Azure "
            "Container Registry via GitHub Actions, and deployed to Azure App "
            "Service for Containers."
        ),
        "technologies": ["Python", "TensorFlow", "Keras", "OpenCV", "FastAPI", "Docker", "Azure", "Azure Container Registry", "GitHub Actions"],
        "link": "https://brain-breast-cancer-detection-cv-ekhwcshmdvd9e4ev.japaneast-01.azurewebsites.net/",
    },
]


def seed():
    for existing_type in ("profile", "education", "skill", "service", "project"):
        collection.delete_many({"type": existing_type})

    collection.insert_one(PROFILE)
    collection.insert_many(EDUCATION)
    collection.insert_many(SKILLS)
    collection.insert_many(SERVICES)
    collection.insert_many(PROJECTS)

    print(
        f"Seeded 1 profile, {len(EDUCATION)} education entries, {len(SKILLS)} skills, "
        f"{len(SERVICES)} services, {len(PROJECTS)} projects into "
        f"{collection.full_name}."
    )


if __name__ == "__main__":
    seed()
