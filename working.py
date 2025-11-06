import streamlit as st
import openai
from fpdf import FPDF
import os
import requests

# --- Page Configuration ---
st.set_page_config(page_title="Project Generator Suite", page_icon="🧩", layout="wide")

# --- Custom CSS for Professional Look ---
st.markdown(
    """
    <style>
    /* --- General Page Styling --- */
    .stApp {
        background: linear-gradient(to right, #f0f4f8, #e6e9f0); /* Soft gradient background */
        font-family: 'Inter', sans-serif;
    }

    /* --- Title --- */
    h1 {
        color: #1e3a8a; /* Deep blue color */
        text-align: center;
        font-weight: 700;
    }

    /* --- Tab Styling --- */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        margin-bottom: 24px;
        border: 1px solid #d1d5db;
    }

    .stTabs [data-baseweb="tab"] {
        height: 48px;
        background-color: transparent;
        border-radius: 8px;
        color: #4b5563; /* Gray text color */
        font-weight: 500;
        transition: background-color 0.3s, color 0.3s;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background-color: #f3f4f6;
        color: #1e3a8a;
    }

    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background-color: #1e3a8a; /* Deep blue for selected tab */
        color: #ffffff;
        font-weight: 600;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }

    /* --- Input Widgets --- */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > div {
        background-color: #ffffff;
        border-radius: 10px;
        border: 1px solid #d1d5db;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.03) inset;
        transition: border-color 0.3s, box-shadow 0.3s;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div > div:focus-within {
        border-color: #1e3a8a;
        box-shadow: 0 0 0 3px rgba(30, 58, 138, 0.1);
    }

    /* --- Button Styling --- */
    .stButton > button {
        background-color: #1e3a8a;
        color: #ffffff;
        font-weight: 600;
        border-radius: 10px;
        padding: 12px 24px;
        border: none;
        transition: background-color 0.3s, transform 0.2s;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    }

    .stButton > button:hover {
        background-color: #172a63; /* Darker blue on hover */
        transform: translateY(-2px);
    }

    .stButton > button:active {
        background-color: #172a63;
        transform: translateY(0);
    }
    
    /* --- Download Button --- */
    .stDownloadButton > button {
        background-color: #059669; /* Green for download */
        color: #ffffff;
        font-weight: 600;
        border-radius: 10px;
        padding: 12px 24px;
        border: none;
        transition: background-color 0.3s, transform 0.2s;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    }
    
    .stDownloadButton > button:hover {
        background-color: #047857;
        transform: translateY(-2px);
    }

    /* --- Headers within Tabs --- */
    h2, h3 {
        color: #1e3a8a;
        border-bottom: 2px solid #e0e0e0;
        padding-bottom: 8px;
    }

    /* --- Code Block --- */
    .stCodeBlock {
        border-radius: 10px;
        border: 1px solid #d1d5db;
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.05);
    }
    </style>
""",
    unsafe_allow_html=True,
)


# --- App Title ---
st.title("🧠 Project Document & Design Generator Suite")

# --- Create Tabs ---
(
    frd_tab,
    uiux_tab,
    db_tab,
    usecase_tab,
    usermanual_tab,
    testcase_tab,
    quality_tab,
    traceability_tab,
) = st.tabs(
    [
        "📄 FRD Generator",
        "🎨 UI/UX Generator",
        "🗄️ DB Schema Generator",
        "⚙️ UseCase Generator",
        "📘 Usermanual Generator",
        "🧪 TestCase Generator",
        "✨ Code Quality Generator",
        "🔗 Traceability Matrix",
    ]
)

# --- Helper Functions ---


import requests
from fpdf import FPDF
import os

def create_pdf(content, filename="FRD.pdf"):
    pdf = FPDF()
    pdf.add_page()

    # Path for font
    font_path = os.path.join(os.getcwd(), "NotoSans-Regular.ttf")

    # ✅ Direct TTF download (not WOFF2, no decompressing)
    font_url = "https://raw.githubusercontent.com/googlefonts/noto-fonts/main/hinted/ttf/NotoSans/NotoSans-Regular.ttf"

    if not os.path.exists(font_path):
        print("Downloading NotoSans-Regular.ttf ...")
        r = requests.get(font_url)
        if r.status_code == 200:
            with open(font_path, "wb") as f:
                f.write(r.content)
        else:
            raise Exception("Failed to download NotoSans-Regular.ttf")

    # ✅ Use Unicode font
    pdf.add_font("NotoSans", "", font_path, uni=True)
    pdf.set_font("NotoSans", size=12)
    pdf.set_auto_page_break(auto=True, margin=15)

    # ✅ Ensure text is decoded
    if isinstance(content, bytes):
        content = content.decode("utf-8", errors="replace")

    pdf.multi_cell(0, 10, txt=content)
    pdf.output(filename)
    return filename

# --- OpenAI Call Functions ---


def generate_frd_with_openai(project_name, description, api_key):
    prompt = (
        f"Create a comprehensive Functional Requirement Document (FRD) for the project: '{project_name}'.\n"
        f"Project Description: {description}\n\n"
        "The FRD should include at least the following sections:\n"
        "1. Introduction (Purpose, Scope, Overview)\n"
        "2. Overall Description (Product Perspective, User Classes, Operating Environment)\n"
        "3. Functional Requirements (List requirements with unique IDs, descriptions, inputs, outputs, and validation criteria)\n"
        "4. Non-Functional Requirements (e.g., Performance, Security, Usability, Scalability)\n"
        "5. Assumptions and Dependencies\n"
        "6. Glossary\n\n"
        "Provide a detailed and professional document."
    )
    openai.api_key = api_key
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a senior business analyst specializing in software documentation.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"OpenAI API Error: {e}"


def generate_uiux_with_openai(app_type, features, api_key):
    prompt = f"As an expert UI/UX designer, generate a detailed, structured, and hierarchical design outline for a **{app_type}**. The design must incorporate the following key features or pages: {features}. \n\nStructure the response with headings for 'User Flow', 'Key Screens/Pages', and 'Design Elements', using bullet points for clarity. Do not include markdown code block delimiters."
    openai.api_key = api_key
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert UI/UX designer who provides structured design documents.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"OpenAI API Error: {e}"


def generate_db_schema_with_openai(entities, api_key):
    prompt = f"As an expert database architect, generate a complete and optimized SQL database schema (using PostgreSQL dialect) for the following entities and their relationships: {entities}. \n\n**Output ONLY the SQL CREATE TABLE statements and do NOT include any explanatory text or markdown delimiters like ```sql. Each table must have a primary key (e.g., id SERIAL PRIMARY KEY or a UUID) and appropriate foreign keys to link entities.**"
    openai.api_key = api_key
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a database architect who generates clean SQL CREATE TABLE statements. You must only output SQL code.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"OpenAI API Error: {e}"


def generate_use_case_with_openai(module_name, functionality, api_key):
    prompt = (
        f"Generate a formal use case document for the module: **{module_name}**.\n"
        f"Functionality Description: {functionality}\n\n"
        "Structure the document with the following sections:\n"
        "- **Use Case ID:** (e.g., UC-001)\n"
        "- **Use Case Name:** (Based on the module name)\n"
        "- **Actor(s):** (e.g., User, Admin, System)\n"
        "- **Description:** (A brief overview)\n"
        "- **Preconditions:** (What must be true before the use case starts)\n"
        "- **Main Flow (Basic Path):** (Step-by-step user actions and system responses for the 'happy path')\n"
        "- **Alternative Flows:** (e.g., A-1: User enters invalid email)\n"
        "- **Exception Flows:** (e.g., E-1: System database is down)\n"
        "- **Postconditions:** (What is true after the use case successfully completes)\n"
        "- **Non-Functional Requirements:** (e.g., Response time < 2s)"
    )
    openai.api_key = api_key
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a systems analyst who writes detailed use case documentation.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"OpenAI API Error: {e}"


def generate_user_manual_with_openai(product_name, instructions, api_key):
    prompt = f"Generate a complete user manual for the product/software: **{product_name}**. The key features/instructions are: {instructions}. \n\nStructure the manual with the following sections: **Introduction**, **Getting Started**, **Key Features/Functions** (detailed step-by-step instructions), and **Troubleshooting/FAQ**. Use clear, user-friendly language and numbered steps where appropriate. Ensure the output is clean text suitable for a document."
    openai.api_key = api_key
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a technical writer who creates clear, easy-to-follow user manuals.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"OpenAI API Error: {e}"


def generate_test_cases_with_openai(module, user_story, scope, api_key):
    prompt = (
        f"As a QA Engineer, create a detailed test case matrix for the following module:\n"
        f"**Module/Feature:** {module}\n"
        f"**User Story/Functionality:** {user_story}\n"
        f"**Testing Scope/Focus:** {scope}\n\n"
        "Generate a Markdown table with the following columns:\n"
        "| Test Case ID | Test Type | Test Scenario | Test Steps | Expected Result |\n"
        "|---|---|---|---|---|\n"
        "Include a mix of **Functional**, **Negative**, and **Usability** (if applicable) test cases. "
        "Ensure Test Case IDs are unique (e.g., TC-001, TC-002)."
    )
    openai.api_key = api_key
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a meticulous QA Engineer who creates comprehensive test case matrices in Markdown format.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"OpenAI API Error: {e}"


def generate_code_quality_with_openai(language, framework, standards, api_key):
    prompt = (
        f"As a principal software architect, generate a 'Code Quality Report and Best Practices' document for a project using **{language}** and the **{framework}** framework.\n"
        f"The team's specific focus areas are: **{standards}**.\n\n"
        "Structure the report with the following sections:\n"
        "1.  **Introduction:** (Purpose of the document)\n"
        "2.  **General Best Practices:** (e.g., DRY, KISS, SOLID)\n"
        f"3.  **{language}-Specific Guidelines:** (e.g., Naming conventions, error handling, {standards})\n"
        f"4.  **{framework}-Specific Guidelines:** (e.g., Project structure, state management, component design)\n"
        "5.  **Security Best Practices:** (Common vulnerabilities to avoid)\n"
        "6.  **Recommended Linters & Tools:** (List specific tools for this stack)\n"
        "7.  **Conclusion**"
    )
    openai.api_key = api_key
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a principal software architect who defines clear, actionable coding standards.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"OpenAI API Error: {e}"


def generate_traceability_with_openai(requirements, api_key):
    prompt = (
        f"As a project manager, create a Requirements Traceability Matrix (RTM) based on the following list of requirements:\n\n"
        f"{requirements}\n\n"
        "Generate a Markdown table with the following columns. Assign a unique Requirement ID (e.g., REQ-001) to each requirement. "
        "Fill in the other columns with plausible placeholder IDs or descriptions.\n\n"
        "| Req ID | Requirement Description | Design Spec ID | Test Case ID(s) | Code Module |\n"
        "|---|---|---|---|---|\n"
        "Ensure all provided requirements are included in the table."
    )
    openai.api_key = api_key
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a project manager who creates detailed Requirements Traceability Matrices (RTM) in Markdown format.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"OpenAI API Error: {e}"


# --- FRD Generator Tab ---
with frd_tab:
    st.header("📄 Functional Requirement Document (FRD) Generator")
    st.write("Generate FRD automatically from your uploaded source code.")

    project_name = st.text_input("Enter Project Name:", key="frd_project_name")

    input_type = st.radio(
        "Select Input Type:",
        ["Project Description", "Code Snippet"],
        horizontal=True,
        key="frd_input_type",
    )

    openai_api_key = st.text_input(
        "Enter your OpenAI API Key:", type="password", key="frd_api"
    )

    if input_type == "Project Description":
        description = st.text_area(
            "Enter Project Description:",
            placeholder="Describe your project here...",
            key="frd_description",
            height=200,
        )

        if st.button("Generate FRD from Description"):
            if not (project_name and description.strip() and openai_api_key):
                st.warning("⚠️ Please fill all fields and enter your API key.")
            else:
                with st.spinner("Generating FRD from description..."):
                    frd_text = generate_frd_with_openai(
                        project_name, description, openai_api_key
                    )
                    st.success("✅ FRD generated successfully!")
                    st.text_area("Generated FRD", frd_text, height=400)
                    pdf_file = create_pdf(frd_text, filename="FRD.pdf")
                    with open(pdf_file, "rb") as f:
                        st.download_button(
                            "⬇️ Download FRD PDF",
                            f,
                            file_name="FRD.pdf",
                            mime="application/pdf",
                        )
                    os.remove(pdf_file)

    else:
        st.info(
            "💡 Upload your code file below. FRD will be generated automatically using OpenAI."
        )

        uploaded_file = st.file_uploader(
            "📂 Upload your code file",
            type=["py", "js", "java", "ts", "cpp", "txt"],
            key="frd_file_upload",
        )

        if uploaded_file is not None:
            file_content = uploaded_file.read().decode("utf-8")
            st.success(f"✅ File '{uploaded_file.name}' uploaded successfully.")
            st.text_area("📜 Code Preview", file_content, height=300)

            if openai_api_key:
                with st.spinner("Generating FRD from uploaded code..."):
                    frd_text = generate_frd_with_openai(
                        project_name or uploaded_file.name, file_content, openai_api_key
                    )
                    st.success("✅ FRD generated successfully!")
                    st.text_area("Generated FRD", frd_text, height=400)
                    

                    pdf_file = create_pdf(frd_text, filename="FRD.pdf")
                    st.subheader("Download as PDF")
                    with open(pdf_file, "rb") as f:
                        st.download_button(
                            "Download FRD PDF",
                            f,
                            file_name=pdf_file,
                            mime="application/pdf",
                            key="d_btn_frd",
                        )
                    os.remove(pdf_file)
            else:
                st.warning("⚠️ Please enter your OpenAI API key to generate the FRD.")


# --- UI/UX Generator Tab ---
with uiux_tab:
    st.header("🎨 UI/UX Generator")
    st.write(
        "Design UI/UX structure and detailed user flow based on your application and features, and download it as a PDF."
    )

    app_type = st.selectbox(
        "Select Application Type:",
        ["Web App", "Mobile App", "Desktop App"],
        key="uiux_app_type",
    )
    features = st.text_area(
        "List Key Features or Pages (e.g., 'User registration, product catalog, shopping cart, checkout process, admin dashboard'):",
        key="uiux_features",
    )
    uiux_openai_api_key = st.text_input(
        "Enter OpenAI API Key:", type="password", key="uiux_openai_key"
    )

    if st.button("Generate UI/UX Layout and PDF", key="btn_uiux_schema"):
        if app_type and features and uiux_openai_api_key:

            with st.spinner("Generating UI/UX design structure with OpenAI..."):
                uiux_content = generate_uiux_with_openai(
                    app_type, features, uiux_openai_api_key
                )

            if not uiux_content.startswith("OpenAI API Error"):
                st.success(
                    f"✅ UI/UX design structure for **{app_type}** generated successfully!"
                )

                st.subheader("Generated UI/UX Design Outline")
                st.text_area("Design Outline", uiux_content, height=400)

                pdf_file = create_pdf(uiux_content, filename="UI_UX_Design.pdf")

                st.subheader("Download as PDF")
                with open(pdf_file, "rb") as f:
                    st.download_button(
                        "Download UI/UX Design PDF",
                        f,
                        file_name=pdf_file,
                        mime="application/pdf",
                        key="d_btn_uiux",
                    )

                os.remove(pdf_file)
            else:
                st.error(uiux_content)  # Display API error
        else:
            st.warning(
                "Please select application type, list key features, and provide your OpenAI API key."
            )

# --- DB Schema Generator Tab ---
with db_tab:
    st.header("🗄️ Database Schema Generator")
    st.write(
        "Automatically create a complete SQL database schema based on entities or requirements. The result will be a downloadable PDF and SQL code."
    )

    db_entities = st.text_area(
        "Describe Entities and Relationships (e.g., 'A system for a library needs tables for Books, Members, and Loans, where a book can be loaned to a member.'):",
        key="db_entities",
    )
    db_openai_api_key = st.text_input(
        "Enter OpenAI API Key:", type="password", key="db_openai_key"
    )

    if st.button("Generate DB Schema and PDF", key="btn_db_schema"):
        if db_entities and db_openai_api_key:

            with st.spinner("Generating database schema with OpenAI..."):
                schema_content = generate_db_schema_with_openai(
                    db_entities, db_openai_api_key
                )

            if not schema_content.startswith("OpenAI API Error"):
                st.success("✅ Database schema generated successfully!")

                st.subheader("Generated SQL Schema")
                st.code(schema_content, language="sql")

                pdf_file = create_pdf(schema_content, filename="DB_Schema.pdf")

                st.subheader("Download as PDF")
                with open(pdf_file, "rb") as f:
                    st.download_button(
                        "Download DB Schema PDF",
                        f,
                        file_name=pdf_file,
                        mime="application/pdf",
                        key="d_btn_db",
                    )

                os.remove(pdf_file)
            else:
                st.error(schema_content)  # Display API error
        else:
            st.warning("Please describe the entities and provide your OpenAI API key.")

# --- UseCase Generator Tab ---
with usecase_tab:
    st.header("⚙️ Use Case Generator")
    st.write(
        "Generate structured use case documentation for your application feature and download it as a PDF."
    )

    module_name = st.text_input(
        "Enter Module or Feature Name (e.g., 'User Registration'):", key="uc_module"
    )
    functionality = st.text_area(
        "Describe Functionality (e.g., 'Allows new users to create an account by providing name, email, and a password.'):",
        key="uc_functionality",
    )
    uc_openai_api_key = st.text_input(
        "Enter OpenAI API Key:", type="password", key="uc_openai_key"
    )

    if st.button("Generate Use Case and PDF", key="btn_usecase"):
        if module_name and functionality and uc_openai_api_key:

            with st.spinner(f"Generating use case for {module_name} with OpenAI..."):
                use_case_content = generate_use_case_with_openai(
                    module_name, functionality, uc_openai_api_key
                )

            if not use_case_content.startswith("OpenAI API Error"):
                st.success(f"✅ Use case for **{module_name}** generated successfully!")

                st.subheader("Generated Use Case Document")
                st.text_area("Use Case Document", use_case_content, height=400)

                pdf_filename = f"{module_name.replace(' ', '_')}_UseCase.pdf"
                pdf_file = create_pdf(use_case_content, filename=pdf_filename)

                st.subheader("Download as PDF")
                with open(pdf_file, "rb") as f:
                    st.download_button(
                        "Download Use Case PDF",
                        f,
                        file_name=pdf_file,
                        mime="application/pdf",
                        key="d_btn_uc",
                    )

                os.remove(pdf_file)
            else:
                st.error(use_case_content)  # Display API error
        else:
            st.warning("Please complete all fields and provide your OpenAI API key.")

# --- User Manual Generator Tab ---
with usermanual_tab:
    st.header("📘 User Manual Generator")
    st.write(
        "Generate a comprehensive user manual for your product or software and download it as a PDF."
    )

    product_name = st.text_input(
        "Enter Product Name (e.g., 'AuraChat Pro v2.0'):", key="um_product"
    )
    instructions = st.text_area(
        "Provide Key Features or Instructions (e.g., 'How to log in, how to create a new project, how to share documents, steps to reset password'):",
        key="um_instructions",
    )
    um_openai_api_key = st.text_input(
        "Enter OpenAI API Key:", type="password", key="um_openai_key"
    )

    if st.button("Generate User Manual and PDF", key="btn_usermanual"):
        if product_name and instructions and um_openai_api_key:

            with st.spinner(
                f"Generating user manual for {product_name} with OpenAI..."
            ):
                manual_content = generate_user_manual_with_openai(
                    product_name, instructions, um_openai_api_key
                )

            if not manual_content.startswith("OpenAI API Error"):
                st.success(
                    f"✅ User Manual for **{product_name}** generated successfully!"
                )

                st.subheader("Generated User Manual Content")
                st.text_area("User Manual Document", manual_content, height=400)

                pdf_filename = f"{product_name.replace(' ', '_')}_UserManual.pdf"
                pdf_file = create_pdf(manual_content, filename=pdf_filename)

                st.subheader("Download as PDF")
                with open(pdf_file, "rb") as f:
                    st.download_button(
                        "Download User Manual PDF",
                        f,
                        file_name=pdf_file,
                        mime="application/pdf",
                        key="d_btn_um",
                    )

                os.remove(pdf_file)
            else:
                st.error(manual_content)  # Display API error
        else:
            st.warning(
                "Please enter the product name, instructions, and provide your OpenAI API key."
            )

# --- Test Case Generator (NEW IMPLEMENTATION) ---
with testcase_tab:
    st.header("🧪 Test Case Generator")
    st.write(
        "Generate detailed functional and negative test cases in a structured matrix format."
    )

    test_module = st.text_input(
        "Enter Module/Feature Name (e.g., 'Payment Gateway Integration'):",
        key="tc_module",
    )
    test_user_story = st.text_area(
        "Describe User Story/Functionality (e.g., 'As a user, I can pay for my cart using a credit card.'):",
        key="tc_user_story",
        height=100,
    )
    test_scope = st.text_area(
        "Specify Testing Scope/Focus (e.g., 'Validation of card number, successful transaction, error handling for expired cards.'):",
        key="tc_scope",
        height=100,
    )
    testcase_openai_api_key = st.text_input(
        "Enter OpenAI API Key:", type="password", key="tc_openai_key"
    )

    if st.button("Generate Test Cases and PDF", key="btn_testcase"):
        if test_module and test_user_story and test_scope and testcase_openai_api_key:

            with st.spinner(f"Generating test cases for {test_module} with OpenAI..."):
                test_case_content = generate_test_cases_with_openai(
                    test_module, test_user_story, test_scope, testcase_openai_api_key
                )

            if not test_case_content.startswith("OpenAI API Error"):
                st.success(
                    f"✅ Test Cases for **{test_module}** generated successfully!"
                )

                st.subheader("Generated Test Case Matrix")
                st.markdown(test_case_content)

                pdf_filename = f"{test_module.replace(' ', '_')}_TestCases.pdf"
                # Note: PDF creation for markdown tables is basic
                pdf_file = create_pdf(test_case_content, filename=pdf_filename)

                st.subheader("Download as PDF")
                with open(pdf_file, "rb") as f:
                    st.download_button(
                        "Download Test Cases PDF",
                        f,
                        file_name=pdf_file,
                        mime="application/pdf",
                        key="d_btn_tc",
                    )

                os.remove(pdf_file)
            else:
                st.error(test_case_content)  # Display API error
        else:
            st.warning("Please complete all fields and provide your OpenAI API key.")

# --- Code Quality Generator ---
with quality_tab:
    st.header("✨ Code Quality Generator")
    st.write(
        "Generate a detailed Code Quality Report and best practices guidelines for your project."
    )

    language = st.selectbox(
        "Select Programming Language:",
        ["Python", "Java", "JavaScript", "C#", "Go", "Other"],
        key="quality_lang",
    )
    framework = st.text_input(
        "Enter Framework/Technology (e.g., Django, React, Spring Boot):",
        key="quality_framework",
    )
    standards = st.text_area(
        "Specify Coding Standards/Focus Areas (e.g., PEP 8, Security, High Performance):",
        key="quality_standards",
    )
    quality_openai_api_key = st.text_input(
        "Enter OpenAI API Key:", type="password", key="quality_openai_key"
    )

    if st.button("Generate Code Quality Report and PDF", key="btn_quality"):
        if language and framework and standards and quality_openai_api_key:
            with st.spinner("Generating Code Quality Report with OpenAI..."):
                report_content = generate_code_quality_with_openai(
                    language, framework, standards, quality_openai_api_key
                )

            if not report_content.startswith("OpenAI API Error"):
                st.success(
                    f"✅ Code Quality Report for **{language}/{framework}** generated successfully!"
                )
                st.subheader("Generated Report")
                st.text_area("Code Quality Report", report_content, height=400)

                pdf_filename = f"{language.replace(' ', '_')}_CodeQualityReport.pdf"
                pdf_file = create_pdf(report_content, filename=pdf_filename)

                st.subheader("Download as PDF")
                with open(pdf_file, "rb") as f:
                    st.download_button(
                        "Download Quality Report PDF",
                        f,
                        file_name=pdf_file,
                        mime="application/pdf",
                        key="d_btn_qual",
                    )

                os.remove(pdf_file)
            else:
                st.error(report_content)
        else:
            st.warning("Please complete all fields and provide your OpenAI API key.")

# --- Traceability Matrix Generator ---
with traceability_tab:
    st.header("🔗 Traceability Matrix Generator")
    st.write(
        "Generate a Requirements Traceability Matrix (RTM) based on your project requirements."
    )

    requirements = st.text_area(
        "List Project Requirements or User Stories (One per line or a numbered list):",
        key="trace_requirements",
        height=200,
    )
    trace_openai_api_key = st.text_input(
        "Enter OpenAI API Key:", type="password", key="trace_openai_key"
    )

    if st.button("Generate Traceability Matrix and PDF", key="btn_traceability"):
        if requirements and trace_openai_api_key:
            with st.spinner("Generating Traceability Matrix with OpenAI..."):
                trace_content = generate_traceability_with_openai(
                    requirements, trace_openai_api_key
                )

            if not trace_content.startswith("OpenAI API Error"):
                st.success(
                    "✅ Requirements Traceability Matrix (RTM) generated successfully!"
                )
                st.subheader("Generated Matrix (Markdown Table)")
                st.markdown(trace_content)  # Use st.markdown to render the table

                pdf_filename = "RTM_Traceability_Matrix.pdf"
                pdf_file = create_pdf(trace_content, filename=pdf_filename)

                st.subheader("Download as PDF")
                with open(pdf_file, "rb") as f:
                    st.download_button(
                        "Download RTM PDF",
                        f,
                        file_name=pdf_file,
                        mime="application/pdf",
                        key="d_btn_trace",
                    )

                os.remove(pdf_file)
            else:
                st.error(trace_content)
        else:
            st.warning("Please list the requirements and provide your OpenAI API key.")
