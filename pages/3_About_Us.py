
import streamlit as st
from html import escape

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    layout="wide",
    page_title="Plans AI | About",
    page_icon="📊"
)

APP_VERSION = "6.0"

# ============================================================
# PROFESSIONAL PAGE STYLING
# ============================================================

st.html("""
<style>

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Application header */

.pai-header {
    background: linear-gradient(
        120deg,
        #142B46 0%,
        #234C70 100%
    );
    padding: 36px;
    border-radius: 16px;
    margin-bottom: 24px;
    color: white;
}

.pai-header h1 {
    color: #FFFFFF !important;
    font-size: 38px;
    font-weight: 700;
    margin: 0 0 12px 0;
    padding: 0;
}

.pai-eyebrow {
    color: #C7D9EB;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1.5px;
    margin-bottom: 16px;
}

.pai-description {
    color: #E5EDF5;
    font-size: 16px;
    line-height: 1.8;
    max-width: 850px;
}

.pai-version {
    display: inline-block;
    color: #C7D9EB;
    background: rgba(255,255,255,0.10);
    border: 1px solid rgba(255,255,255,0.18);
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 12px;
    margin-top: 20px;
}

/* Feature cards */

.feature-card {
    border: 1px solid rgba(128,128,128,0.25);
    border-radius: 12px;
    padding: 24px;
    min-height: 190px;
    margin-bottom: 14px;
    transition: border-color 0.2s ease,
                box-shadow 0.2s ease,
                transform 0.2s ease;
}

.feature-card:hover {
    border-color: #5B8DB8;
    box-shadow: 0 4px 16px rgba(0,0,0,0.07);
    transform: translateY(-2px);
}

.feature-card h3 {
    font-size: 19px;
    font-weight: 600;
    margin-top: 8px;
    margin-bottom: 10px;
    padding: 0;
}

.feature-card p {
    font-size: 14px;
    line-height: 1.7;
    opacity: 0.85;
    margin-bottom: 0;
}

.feature-icon {
    font-size: 28px;
    margin-bottom: 8px;
}

/* Section labels */

.section-label {
    color: #64748B;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    margin-top: 8px;
    margin-bottom: 8px;
}

/* Objective cards */

.objective-card {
    display: flex;
    align-items: flex-start;
    gap: 18px;
    border: 1px solid rgba(128,128,128,0.20);
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 10px;
}

.objective-number {
    color: #5B8DB8;
    font-size: 24px;
    font-weight: 700;
    min-width: 38px;
}

.objective-title {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 5px;
}

.objective-description {
    font-size: 14px;
    line-height: 1.6;
    opacity: 0.85;
}

/* Workflow steps */

.workflow-step {
    display: flex;
    align-items: flex-start;
    gap: 18px;
    border: 1px solid rgba(128,128,128,0.20);
    border-radius: 12px;
    padding: 18px 20px;
    margin-bottom: 10px;
}

.step-number {
    background: #234C70;
    color: #FFFFFF;
    border-radius: 50%;
    width: 36px;
    height: 36px;
    min-width: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    font-weight: 600;
}

.step-title {
    font-size: 16px;
    font-weight: 600;
    margin-bottom: 5px;
}

.step-description {
    font-size: 14px;
    line-height: 1.6;
    opacity: 0.85;
}

/* Streamlit tabs */

.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    border-bottom: 1px solid rgba(128,128,128,0.20);
}

.stTabs [data-baseweb="tab"] {
    padding: 12px 20px;
    font-weight: 500;
}

/* Expanders */

[data-testid="stExpander"] {
    border-radius: 10px;
    margin-bottom: 10px;
}

/* Footer */

.pai-footer {
    text-align: center;
    padding: 24px;
    opacity: 0.75;
    font-size: 13px;
    line-height: 1.8;
}

/* Responsive layout */

@media (max-width: 768px) {

    .pai-header {
        padding: 24px;
    }

    .pai-header h1 {
        font-size: 30px;
    }

    .pai-description {
        font-size: 14px;
    }

    .feature-card {
        min-height: auto;
        padding: 18px;
    }

    .stTabs [data-baseweb="tab"] {
        padding: 10px 12px;
    }

}

</style>
""")


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def section_label(text):
    """Display a consistent section label."""

    st.html(f"""
    <div class="section-label">
        {escape(str(text))}
    </div>
    """)


def feature_card(icon, title, description):
    """Display an application feature card."""

    st.html(f"""
    <div class="feature-card">

        <div class="feature-icon">
            {escape(str(icon))}
        </div>

        <h3>{escape(str(title))}</h3>

        <p>{escape(str(description))}</p>

    </div>
    """)


def objective_card(number, title, description):
    """Display a strategic objective."""

    st.html(f"""
    <div class="objective-card">

        <div class="objective-number">
            {escape(str(number))}
        </div>

        <div>

            <div class="objective-title">
                {escape(str(title))}
            </div>

            <div class="objective-description">
                {escape(str(description))}
            </div>

        </div>

    </div>
    """)


def workflow_step(number, title, description):
    """Display an individual user guide step."""

    st.html(f"""
    <div class="workflow-step">

        <div class="step-number">
            {number:02d}
        </div>

        <div>

            <div class="step-title">
                {escape(str(title))}
            </div>

            <div class="step-description">
                {escape(str(description))}
            </div>

        </div>

    </div>
    """)


# ============================================================
# APPLICATION HEADER
# ============================================================

st.html(f"""
<div class="pai-header">

    <div class="pai-eyebrow">
        STRATEGIC PLANNING &amp; FINANCIAL INTELLIGENCE
    </div>

    <h1>Plans AI (PAI)</h1>

    <div class="pai-description">

        Transforming financial information and institutional
        knowledge into actionable strategic insights.

        <br><br>

        An integrated platform for Research, Innovation
        and Enterprise (RIE) financial monitoring,
        strategic planning and AI-assisted knowledge retrieval.

    </div>

    <div class="pai-version">
        Version {APP_VERSION} · About the Platform
    </div>

</div>
""")


# ============================================================
# PAGE NAVIGATION
# ============================================================

tab_overview, tab_guide, tab_faq = st.tabs([

    "Overview",
    "Getting Started",
    "FAQs"

])


# ============================================================
# TAB 1 — OVERVIEW
# ============================================================

with tab_overview:

    section_label("About the platform")

    st.header("Purpose and Vision")

    st.markdown("""
    Plans AI (PAI) is designed to support strategic
    planning and organisational decision-making by
    bringing financial intelligence and institutional
    knowledge together within a single application.

    The platform aims to reduce the time spent on
    manual financial collation, repetitive information
    searches and preparation of management insights.

    By making RIE financial information more accessible
    and comparable, PAI enables users to focus on
    analysis, interpretation and strategic decision-making.
    """)

    st.divider()

    # ========================================================
    # CORE APPLICATION MODULES
    # ========================================================

    section_label("Application modules")

    st.header("One Platform. Four Capabilities.")

    col1, col2 = st.columns(2)

    with col1:

        feature_card(
            "📊",
            "RIE Financial Dashboard",
            """
            Monitor RIE financial performance, explore
            historical trends, compare funding tranches
            and understand White Space allocations.
            """
        )

        feature_card(
            "📚",
            "Document Repository",
            """
            Organise and manage supporting documents
            to improve accessibility to institutional
            knowledge and reference materials.
            """
        )

    with col2:

        feature_card(
            "🧠",
            "AI Search",
            """
            Retrieve relevant information and synthesise
            insights from financial workbooks and
            supporting documents.
            """
        )

        feature_card(
            "🗄️",
            "RIE Financial Database",
            """
            Maintain structured financial records and
            update the dashboard through validated
            yearly and half-yearly financial submissions.
            """
        )

    st.divider()

    # ========================================================
    # STRATEGIC OBJECTIVES
    # ========================================================

    section_label("Strategic objectives")

    st.header("What PAI Aims to Achieve")

    objectives = [

        (
            "01",
            "Centralise financial intelligence",
            """
            Establish an accessible repository of
            historical and current RIE financial
            information.
            """
        ),

        (
            "02",
            "Strengthen financial oversight",
            """
            Improve visibility over financial positions,
            funding utilisation and White Space allocation.
            """
        ),

        (
            "03",
            "Enable strategic comparisons",
            """
            Facilitate meaningful comparisons across
            RIE tranches, reporting periods and
            funding domains.
            """
        ),

        (
            "04",
            "Improve knowledge accessibility",
            """
            Make institutional information easier
            to retrieve, understand and synthesise.
            """
        ),

        (
            "05",
            "Improve operational efficiency",
            """
            Reduce repetitive manual work associated
            with financial collation, information
            retrieval and reporting.
            """
        ),

        (
            "06",
            "Support evidence-informed decisions",
            """
            Provide accessible analytical tools
            to support strategic planning and
            management discussions.
            """
        )

    ]

    for number, title, description in objectives:

        objective_card(
            number,
            title,
            description
        )

    st.divider()

    # ========================================================
    # ANALYTICAL WORKSPACES
    # ========================================================

    section_label("Designed for different users")

    st.header("Analytical Workspaces")

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.subheader("Executive View")

            st.caption(
                "Management and strategic oversight"
            )

            st.markdown("""
            Designed for users who require a concise
            overview of financial performance and
            strategic trends.

            **Key features**

            - Financial KPI overview.
            - High-level financial trends.
            - Cross-tranche comparisons.
            - White Space allocation insights.
            - Streamlined visualisations.
            """)

    with col2:

        with st.container(border=True):

            st.subheader("Analyst View")

            st.caption(
                "Detailed financial and planning analysis"
            )

            st.markdown("""
            Designed for planning officers and users
            who require more detailed analytical
            information.

            **Key features**

            - Detailed financial breakdowns.
            - DH and FI-level records.
            - Underlying financial information.
            - Data quality information.
            - Financial data exports.
            """)

    st.caption("""
    Both workspaces use the same underlying financial
    data and calculation methodology.
    """)


# ============================================================
# TAB 2 — GETTING STARTED
# ============================================================

with tab_guide:

    section_label("Interactive user guide")

    st.header("How to Use Plans AI")

    st.markdown("""
    Select the task you wish to perform to view
    the corresponding step-by-step workflow.
    """)

    # ========================================================
    # USER WORKFLOWS
    # ========================================================

    workflows = {

        "Monitor RIE financial performance": [

            (
                "Open the RIE Dashboard",
                "Navigate to the financial dashboard "
                "using the application navigation."
            ),

            (
                "Select the financial scope",
                "Choose the RIE tranche, reporting "
                "snapshot and relevant DH."
            ),

            (
                "Review financial indicators",
                "Examine the available financial "
                "figures and utilisation rates."
            ),

            (
                "Explore financial trends",
                "Select the relevant indicators, "
                "DHs and historical reporting periods."
            ),

            (
                "Access detailed records",
                "Switch to Analyst View if additional "
                "financial breakdowns are required."
            )

        ],

        "Compare RIE tranches": [

            (
                "Open the benchmarking section",
                "Navigate to the comparison workspace "
                "within the RIE Dashboard."
            ),

            (
                "Select comparison tranches",
                "Choose the base and comparison "
                "RIE tranches."
            ),

            (
                "Select reporting stages",
                "Use equivalent reporting stages "
                "or custom reporting periods."
            ),

            (
                "Choose comparison measures",
                "Select absolute financial amounts "
                "or percentage-based comparisons."
            ),

            (
                "Review comparison results",
                "Examine the charts and financial "
                "variance tables."
            )

        ],

        "Analyse White Space allocations": [

            (
                "Open White Space analytics",
                "Navigate to the White Space section "
                "within the RIE Dashboard."
            ),

            (
                "Select the RIE tranche",
                "Choose the tranche you wish to analyse."
            ),

            (
                "Choose the analytical scope",
                "Select overall White Space trends "
                "or individual DH allocations."
            ),

            (
                "Select the display format",
                "Choose absolute financial amounts "
                "or percentage-based analysis."
            ),

            (
                "Review allocation trends",
                "Examine cumulative allocations, "
                "remaining reserves and DH distribution."
            )

        ],

        "Upload financial data": [

            (
                "Open the RIE Financial Database",
                "Navigate to the financial upload "
                "workspace."
            ),

            (
                "Upload financial workbooks",
                "Select the relevant Excel files "
                "or supported ZIP archive."
            ),

            (
                "Confirm reporting information",
                "Review the tranche, reporting period "
                "and financial currency unit."
            ),

            (
                "Review extracted records",
                "Check the financial preview and "
                "any validation warnings."
            ),

            (
                "Confirm the submission",
                "Save the new financial snapshot "
                "or confirm replacement of an "
                "existing reporting snapshot."
            ),

            (
                "Review the updated dashboard",
                "Return to the RIE Dashboard to "
                "access the newly uploaded records."
            )

        ],

        "Upload supporting documents": [

            (
                "Open the Document Repository",
                "Navigate to the document management "
                "workspace."
            ),

            (
                "Select supporting documents",
                "Upload the relevant PDF or Word file."
            ),

            (
                "Provide document information",
                "Enter the title, description, "
                "keywords and source where applicable."
            ),

            (
                "Confirm the upload",
                "Save the document to the repository."
            ),

            (
                "Retrieve the document",
                "Use AI Search to find relevant "
                "information from the document."
            )

        ],

        "Search institutional knowledge": [

            (
                "Open AI Search",
                "Navigate to the knowledge retrieval "
                "workspace."
            ),

            (
                "Enter a question",
                "Use a natural-language query "
                "describing the information required."
            ),

            (
                "Review retrieved evidence",
                "Examine relevant search results "
                "and source references."
            ),

            (
                "Generate an answer",
                "Use AI-assisted synthesis "
                "where configured."
            ),

            (
                "Verify important findings",
                "Check the response against "
                "the original source records."
            )

        ],

        "Retrieve exact financial figures": [

            (
                "Open AI Search",
                "Navigate to the AI Search workspace."
            ),

            (
                "Access structured financial queries",
                "Use the available financial query "
                "controls for numerical information."
            ),

            (
                "Select the financial scope",
                "Choose the relevant tranche, "
                "reporting period and DH."
            ),

            (
                "Select the required indicator",
                "Choose allocation, approved FI "
                "funding, commitment or cashflow."
            ),

            (
                "Review the financial results",
                "Verify the figures against the "
                "corresponding financial records."
            )

        ],

        "Export financial information": [

            (
                "Open the RIE Dashboard",
                "Navigate to the relevant "
                "analytical section."
            ),

            (
                "Apply financial filters",
                "Select the tranche, reporting "
                "period and relevant DHs."
            ),

            (
                "Select the required output",
                "Locate the relevant chart "
                "or financial table."
            ),

            (
                "Export the information",
                "Use the available CSV download "
                "or Plotly chart export controls."
            )

        ]

    }

    # ========================================================
    # INTERACTIVE WORKFLOW SELECTOR
    # ========================================================

    task = st.selectbox(
        "What would you like to do?",
        options=list(workflows.keys()),
        key="about_workflow_selector"
    )

    selected_steps = workflows[task]

    st.divider()

    col_title, col_count = st.columns([5, 1])

    with col_title:

        st.subheader(task)

    with col_count:

        st.caption(
            f"{len(selected_steps)} steps"
        )

    # ========================================================
    # OPTIONAL INTERACTIVE PROGRESS TRACKER
    # ========================================================

    track_progress = st.toggle(
        "Enable step-by-step progress tracking",
        value=False,
        key="about_track_progress"
    )

    if track_progress:

        completed_steps = []

        for index, (title, description) in enumerate(
            selected_steps,
            start=1
        ):

            workflow_step(
                index,
                title,
                description
            )

            completed = st.checkbox(
                "Mark as completed",
                key=f"about_step_{task}_{index}"
            )

            completed_steps.append(completed)

        completed_count = sum(completed_steps)

        progress = (
            completed_count / len(selected_steps)
        )

        st.progress(
            progress,
            text=(
                f"{completed_count} of "
                f"{len(selected_steps)} steps completed"
            )
        )

        if completed_count == len(selected_steps):

            st.success(
                "All steps completed."
            )

    else:

        for index, (title, description) in enumerate(
            selected_steps,
            start=1
        ):

            workflow_step(
                index,
                title,
                description
            )

    st.divider()

    st.caption("""
    For detailed explanations of financial definitions,
    calculation formulas, data processing and analytical
    limitations, refer to the Methodology page.
    """)


# ============================================================
# TAB 3 — FREQUENTLY ASKED QUESTIONS
# ============================================================

with tab_faq:

    section_label("Help and support")

    st.header("Frequently Asked Questions")

    st.markdown("""
    Find answers to common questions about using
    Plans AI.
    """)

    # ========================================================
    # FAQ DATABASE
    # ========================================================

    faqs = [

        {
            "category": "Financial Dashboard",

            "question":
                "Can I compare RIE2025 with RIE2030?",

            "answer": """
                Yes. Use the cross-tranche benchmarking
                workspace to compare equivalent reporting
                stages or custom reporting periods.
            """
        },

        {
            "category": "Financial Dashboard",

            "question":
                "Can I analyse individual DHs over time?",

            "answer": """
                Yes. Both Financial Trends and White Space
                Trends support individual and multiple
                DH selections, subject to data availability.
            """
        },

        {
            "category": "Financial Dashboard",

            "question":
                "What is the difference between "
                "Executive and Analyst View?",

            "answer": """
                Executive View provides a streamlined
                management overview.

                Analyst View provides access to detailed
                financial breakdowns, underlying records
                and available data exports.
            """
        },

        {
            "category": "Financial Dashboard",

            "question":
                "Why are some financial figures "
                "displayed as N/A?",

            "answer": """
                The relevant financial information may
                be unavailable or insufficient for the
                requested calculation.

                Refer to the Methodology page for the
                treatment of missing and partial data.
            """
        },

        {
            "category": "Financial Dashboard",

            "question":
                "Can I download charts for "
                "management presentations?",

            "answer": """
                Yes. Use the available Plotly chart
                toolbar to export chart images.

                Financial tables may also be downloaded
                using the available CSV export controls.
            """
        },

        {
            "category": "Financial Database",

            "question":
                "Do I need to modify the Python code "
                "when uploading new financial data?",

            "answer": """
                No. Supported financial workbooks can be
                uploaded directly through the RIE
                Financial Database.

                Unrecognised workbook formats may
                require manual mapping or further
                parser development.
            """
        },

        {
            "category": "Financial Database",

            "question":
                "Can I replace an existing "
                "financial submission?",

            "answer": """
                Yes. Upload the replacement workbook,
                select the corresponding reporting
                stage and confirm the replacement
                after reviewing the extracted records.
            """
        },

        {
            "category": "Financial Database",

            "question":
                "Can I upload multiple financial "
                "workbooks at the same time?",

            "answer": """
                Yes. The financial database supports
                individual Excel uploads, multiple
                workbook uploads and supported ZIP
                archives.

                Review the extracted financial records
                before confirming each submission.
            """
        },

        {
            "category": "Financial Database",

            "question":
                "Can I upload yearly and "
                "half-yearly financial data?",

            "answer": """
                Yes. Financial submissions can be
                organised by RIE tranche, tranche year
                and half-year reporting stage.
            """
        },

        {
            "category": "Document Repository",

            "question":
                "Does uploading a PDF or Word document "
                "change the financial dashboard?",

            "answer": """
                No. Supporting documents and structured
                financial records are maintained in
                separate repositories.

                Supporting document uploads do not
                modify dashboard financial figures.
            """
        },

        {
            "category": "Document Repository",

            "question":
                "Where should I upload financial "
                "Excel workbooks?",

            "answer": """
                Upload financial Excel workbooks through
                the RIE Financial Database.

                Use the Document Repository for
                supporting PDF and Word documents.
            """
        },

        {
            "category": "AI Search",

            "question":
                "Can AI Search retrieve information "
                "from financial Excel workbooks?",

            "answer": """
                Yes. AI Search can retrieve information
                from supported financial workbooks
                stored in the financial database,
                as well as supporting documents.
            """
        },

        {
            "category": "AI Search",

            "question":
                "Are AI-generated answers authoritative?",

            "answer": """
                No. AI-generated answers are intended
                to support information retrieval
                and analysis.

                Important findings should be verified
                against official source records.
            """
        },

        {
            "category": "AI Search",

            "question":
                "How should I retrieve exact "
                "financial amounts?",

            "answer": """
                Use the structured financial query
                controls or the RIE Dashboard for
                exact numerical information.

                Verify important figures against
                the corresponding source workbook.
            """
        },

        {
            "category": "General",

            "question":
                "Where can I find financial definitions "
                "and calculation formulas?",

            "answer": """
                Refer to the Methodology page for
                financial definitions, calculation
                methods, White Space accounting,
                data processing, validation and
                analytical limitations.
            """
        },

        {
            "category": "General",

            "question":
                "Where can I find information about "
                "data security and governance?",

            "answer": """
                Refer to the Data Governance section
                of the Methodology page for information
                on responsible use, confidentiality
                and analytical limitations.
            """
        }

    ]

    # ========================================================
    # FAQ SEARCH AND CATEGORY FILTER
    # ========================================================

    categories = [

        "All Categories",
        "Financial Dashboard",
        "Financial Database",
        "Document Repository",
        "AI Search",
        "General"

    ]

    search_col, category_col = st.columns([2, 1])

    with search_col:

        faq_search = st.text_input(
            "Search FAQs",
            placeholder=(
                "Search for a question or keyword..."
            ),
            key="about_faq_search"
        )

    with category_col:

        faq_category = st.selectbox(
            "Category",
            options=categories,
            key="about_faq_category"
        )

    search_term = faq_search.strip().lower()

    filtered_faqs = []

    for faq in faqs:

        category_match = (

            faq_category == "All Categories"

            or faq["category"] == faq_category

        )

        searchable_text = (

            faq["question"]
            + " "
            + faq["answer"]
            + " "
            + faq["category"]

        ).lower()

        search_match = (

            not search_term

            or search_term in searchable_text

        )

        if category_match and search_match:

            filtered_faqs.append(faq)

    # ========================================================
    # FAQ RESULTS
    # ========================================================

    st.caption(
        f"Showing {len(filtered_faqs)} "
        f"of {len(faqs)} questions"
    )

    if not filtered_faqs:

        st.info("""
        No matching questions found.

        Try another keyword or select a different
        category.
        """)

    else:

        for faq in filtered_faqs:

            with st.expander(faq["question"]):

                st.caption(faq["category"])

                st.markdown(faq["answer"])


# ============================================================
# METHODOLOGY REFERENCE
# ============================================================

st.divider()

with st.container(border=True):

    col_icon, col_content = st.columns([1, 12])

    with col_icon:

        st.markdown("## 📖")

    with col_content:

        st.subheader("Understanding the Methodology")

        st.markdown("""
        The **Methodology** page is the dedicated
        reference for understanding how Plans AI
        processes financial information and
        generates analytical outputs.

        Refer to it for financial definitions,
        calculation methods, White Space accounting,
        technical architecture, AI retrieval,
        data validation and governance.
        """)

        st.caption(
            "Access the Methodology page through "
            "the application navigation."
        )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.html(f"""
<div class="pai-footer">

    <strong>Plans AI (PAI)</strong>

    <br>

    Strategic Planning &amp; Financial Intelligence

    <br>

    Version {APP_VERSION}

    <br><br>

    Financial Intelligence · Knowledge Retrieval ·
    Evidence-Informed Decision Support

</div>
""")
