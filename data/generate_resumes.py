from fpdf import FPDF
import os

# Create a folder for the resumes
os.makedirs("resumes/test_resumes", exist_ok=True)

resumes = [
    # --- HIGH MATCHES (Senior Python/FastAPI) ---
    {
        "name": "John_Doe_Senior_Python.pdf",
        "content": "JOHN DOE - Senior Backend Engineer\nEmail: john.doe@email.com\n\nSKILLS: Python, FastAPI, PostgreSQL, Redis, Docker, Kubernetes, AWS.\nEXPERIENCE:\n- Built high-performance microservices using FastAPI and Python.\n- Optimized SQL queries reducing latency by 40%.\n- Led a team of 5 developers in a cloud-native environment."
    },
    {
        "name": "Sarah_Jenkins_Backend_Expert.pdf",
        "content": "SARAH JENKINS - Python Developer\nEmail: s.jenkins@email.com\n\nSKILLS: Python, Django, FastAPI, MongoDB, Docker, CI/CD.\nEXPERIENCE:\n- 6 years of experience in Backend development.\n- Architected scalable APIs for a fintech startup.\n- Strong knowledge of asynchronous programming in Python (asyncio)."
    },
    {
        "name": "Michael_Vance_Systems_Architect.pdf",
        "content": "MICHAEL VANCE - Software Architect\nEmail: vance@email.com\n\nSKILLS: Python, FastAPI, Go, PostgreSQL, AWS, Terraform.\nEXPERIENCE:\n- Designed distributed systems using Python and FastAPI.\n- Migrated legacy monolith to Python-based microservices.\n- Expert in cloud infrastructure and database optimization."
    },

    # --- MID MATCHES (Junior/Mid or related fields) ---
    {
        "name": "Anna_Smith_Junior_Dev.pdf",
        "content": "ANNA SMITH - Junior Developer\nEmail: anna.s@email.com\n\nSKILLS: Python, Flask, HTML, CSS, JavaScript, SQLite.\nEXPERIENCE:\n- Recent bootcamp graduate.\n- Built a personal blog using Flask and Python.\n- Basic understanding of REST APIs and Git."
    },
    {
        "name": "Robert_Brown_Data_Analyst.pdf",
        "content": "ROBERT BROWN - Data Analyst\nEmail: r.brown@email.com\n\nSKILLS: Python, Pandas, NumPy, SQL, Tableau.\nEXPERIENCE:\n- Analyzed large datasets using Python scripts.\n- Automated reporting tasks, saving 10 hours per week.\n- Looking to transition into Backend Engineering."
    },
    {
        "name": "Kevin_Lee_DevOps_Engineer.pdf",
        "content": "KEVIN LEE - DevOps Engineer\nEmail: k.lee@email.com\n\nSKILLS: Python (Scripting), Bash, Linux, Jenkins, Docker.\nEXPERIENCE:\n- Focused on automation and infrastructure.\n- Uses Python for writing automation scripts and internal tools.\n- Familiar with FastAPI but limited production experience."
    },

    # --- LOW/NO MATCHES (Wrong profiles) ---
    {
        "name": "Linda_Green_UIUX_Designer.pdf",
        "content": "LINDA GREEN - Senior UI/UX Designer\nEmail: linda.creative@email.com\n\nSKILLS: Figma, Adobe XD, Sketch, User Research, Prototyping.\nEXPERIENCE:\n- Designed mobile apps for e-commerce.\n- Focused on user-centric design and aesthetics.\n- NO EXPERIENCE WITH PYTHON OR BACKEND."
    },
    {
        "name": "Thomas_White_Sales_Manager.pdf",
        "content": "THOMAS WHITE - Sales Manager\nEmail: t.white@email.com\n\nSKILLS: B2B Sales, CRM, Negotiation, Public Speaking.\nEXPERIENCE:\n- Increased revenue by 25% in the first year.\n- Managed a portfolio of 50+ corporate clients.\n- Expert in closing deals and team leadership."
    },
    {
        "name": "Emily_Davis_HR_Specialist.pdf",
        "content": "EMILY DAVIS - HR & Recruitment\nEmail: e.davis@email.com\n\nSKILLS: Sourcing, Interviewing, Employee Relations, Payroll.\nEXPERIENCE:\n- Managed end-to-end recruitment for tech companies.\n- Improved employee retention rates by 15%.\n- Knowledge of labor laws and HR best practices."
    },
    {
        "name": "James_Wilson_Barista.pdf",
        "content": "JAMES WILSON - Barista & Customer Service\nEmail: j.wilson@email.com\n\nSKILLS: Customer Service, Latte Art, Cash Handling, Inventory.\nEXPERIENCE:\n- Provided high-quality service in a fast-paced cafe.\n- Won 'Employee of the Month' twice.\n- Skilled in multi-tasking and communication."
    }
]

def generate_pdfs():
    for res in resumes:
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        # Add content
        lines = res["content"].split('\n')
        for line in lines:
            pdf.cell(200, 10, txt=line, ln=True)

        file_path = os.path.join("resumes/test_resumes", res["name"])
        pdf.output(file_path)
        print(f"Generated: {file_path}")

if __name__ == "__main__":
    generate_pdfs()
    print("\n--- DONE! All 10 resumes are in the 'test_resumes' folder. ---")