
import streamlit as st

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    layout="wide",
    page_title="Plans AI | About",
    page_icon="📊"
)

# ============================================================
# PAGE STYLING
# ============================================================

st.markdown("""
<style>

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.pai-header {
    background: linear-gradient(
        120deg, #142B46 0%, #234C70 100%
    );
    padding: 36px;
    border-radius: 16px;
    margin-bottom: 24px;
    color: white;
}

.pai-header h1 {
    color: white !important;
    font-size: 38px;
    font-weight: 700;
    margin: 0 0 12px 0;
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
    color: #C7D9EB;
    font-size: 12px;
    margin-top: 20px;
}

.feature-card {
    border: 1px solid rgba(128,128,128,0.25);
    border-radius: 12px;
    padding: 24px;
    min-height: 185px;
    margin-bottom: 14px;
}

.feature-card h3 {
    font-size: 19px;
    margin-top: 8px;
    margin-bottom: 10px;
}

.feature-card p {
    font-size: 14px;
    line-height: 1.7;
    opacity: 0.85;
}

.feature-icon {
    font-size: 28px;
    margin-bottom: 8px;
}

.section-label {
    color: #64748B;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

[data-testid="stExpander"] {
    border-radius: 10px;
    margin-bottom: 10px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def feature_card(icon, title, description):

    st.markdown(
        f"""
        <div class="feature-card">
            <div class="feature-icon">{icon}</div>
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_label(text):

    st.markdown(
        f'<div class="section-label">{text}</div>',
        unsafe_allow_html=True
    )


# ============================================================
# APPLICATION HEADER
# ============================================================

st.markdown("""
<div class="pai-header">

    <div class="pai-eyebrow">
        STRATEGIC PLANNING & FINANCIAL INTELLIGENCE
    </div>

    <h1>Plans AI (PAI)</h1>

    <div class="pai-description">
        Transforming financial information and institutional
        knowledge into actionable strategic insights.
        <br><br>
        An integrated platform for RIE financial monitoring,
        strategic planning and AI-assisted knowledge retrieval.
    </div>

    <div class="pai-version">
        Version 6.0 · About the Platform
    </div>

</div>
""", unsafe_allow_html=True)


# ============================================================
# PAGE NAVIGATION
# ============================================================

tab1, tab2, tab3 = st.tabs([
    "Overview",
    "Getting Started",
    "FAQs"
])


# ============================================================
# TAB 1 — OVERVIEW
# ============================================================

with tab1:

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

    By making Research, Innovation and Enterprise (RIE)
    financial information more accessible and comparable,
    PAI enables users to focus on analysis, interpretation
    and strategic decision-making.
    """)

    st.divider()

    # --------------------------------------------------------
    # CORE APPLICATION MODULES
    # --------------------------------------------------------

    section_label("Application modules")

    st.header("One Platform. Four Capabilities.")

    col1, col2 = st.columns(2)

    with col1:

        feature_card(
            "📊",
            "RIE Financial Dashboard",
            """
            Monitor RIE financial performance,
            explore historical trends, compare
            funding tranches and understand
            White Space allocations.
            """
        )

        feature_card(
            "📚",
            "Document Repository",
            """
            Organise and manage supporting
            documents to improve accessibility
            to institutional knowledge.
            """
        )

    with col2:

        feature_card(
            "🧠",
            "AI Search",
            """
            Retrieve relevant information and
            synthesise insights from financial
            workbooks and supporting documents.
            """
        )

        feature_card(
            "🗄️",
            "RIE Financial Database",
            """
            Maintain structured financial records
            and update the dashboard through
            validated periodic financial submissions.
            """
        )

    st.divider()

    # --------------------------------------------------------
    # PROJECT OBJECTIVES
    # --------------------------------------------------------

    section_label("Strategic objectives")

    st.header("What PAI Aims to Achieve")

    objectives = [

        (
            "01",
            "Centralise financial intelligence",
            """
            Establish an accessible repository
            of historical and current RIE
            financial information.
            """
        ),

        (
            "02",
            "Strengthen financial oversight",
            """
            Improve visibility over financial
            positions, funding utilisation and
            White Space allocation.
            """
        ),

        (
            "03",
            "Enable strategic comparisons",
            """
            Facilitate meaningful comparisons
            across RIE tranches, reporting
            periods and funding domains.
            """
        ),

        (
            "04",
            "Improve knowledge accessibility",
            """
            Make institutional information
            easier to retrieve, understand
            and synthesise.
            """
        ),

        (
            "05",
            "Improve operational efficiency",
            """
            Reduce repetitive manual work
            associated with financial collation,
            information retrieval and reporting.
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

        with st.container(border=True):

            left, right = st.columns([1, 12])

            with left:
                st.subheader(number)

            with right:
                st.markdown(f"**{title}**")
                st.write(description)

    st.divider()

    # --------------------------------------------------------
    # TARGET USERS
    # --------------------------------------------------------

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
            Designed for users who require a
            concise overview of financial
            performance and strategic trends.

            - Key financial indicators.
            - High-level financial trends.
            - Cross-tranche comparisons.
            - White Space allocation insights.
            """)

    with col2:

        with st.container(border=True):

            st.subheader("Analyst View")

            st.caption(
                "Detailed financial and planning analysis"
            )

            st.markdown("""
            Designed for planning officers and
            users who require more detailed
            analytical information.

            - Detailed financial breakdowns.
            - DH and FI-level records.
            - Data quality information.
            - Financial data exports.
            """)

    st.caption("""
    Both workspaces use the same underlying
    financial data and calculation methodology.
    """)


# ============================================================
# TAB 2 — GETTING STARTED
# ============================================================

with tab2:

    section_label("Interactive user guide")

    st.header("How to Use Plans AI")

    st.markdown("""
    Select the task you wish to perform to view
    the corresponding workflow.
    """)

    workflows = {

        "Monitor RIE financial performance": [

            (
                "Open the RIE Dashboard",
                "Navigate to the financial dashboard."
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
                "Select the relevant indicators "
                "and historical reporting periods."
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
                "Navigate to the comparison workspace."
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
                "Navigate to the relevant dashboard "
                "section."
            ),

            (
                "Select the RIE tranche",
                "Choose the tranche to analyse."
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
                "or confirm replacement."
            ),

            (
                "Review the updated dashboard",
                "Return to the dashboard to access "
                "the newly uploaded financial records."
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

    task = st.selectbox(
        "What would you like to do?",
        options=list(workflows.keys()),
        key="about_workflow_selector"
    )

    st.divider()

    st.subheader(task)

    steps = workflows[task]

    st.caption(
        f"{len(steps)} steps"
    )

    for index, (title, description) in enumerate(
        steps,
        start=1
    ):

        with st.container(border=True):

            left, right = st.columns([1, 12])

            with left:
                st.subheader(f"{index:02d}")

            with right:

                st.markdown(f"**{title}**")

                st.write(description)

    st.divider()

    st.info("""
    For detailed explanations of financial definitions,
    calculation formulas, data processing and analytical
    limitations, refer to the **Methodology** page.
    """)


# ============================================================
# TAB 3 — FREQUENTLY ASKED QUESTIONS
# ============================================================

with tab3:

    section_label("Help and support")

    st.header("Frequently Asked Questions")

    faqs = [

        (
            "Do I need to modify the Python code "
            "when uploading new financial data?",

            """
            No. Supported financial workbooks can be
            uploaded directly through the RIE Financial
            Database.

            Unrecognised workbook formats may require
            manual mapping or further parser development.
            """
        ),

        (
            "Can I compare RIE2025 with RIE2030?",

            """
            Yes. Use the cross-tranche benchmarking
            workspace to compare equivalent reporting
            stages or custom reporting periods.
            """
        ),

        (
            "Can I analyse individual DHs over time?",

            """
            Yes. Both Financial Trends and White Space
            Trends support individual and multiple
            DH selections, subject to data availability.
            """
        ),

        (
            "What is the difference between "
            "Executive and Analyst View?",

            """
            Executive View provides a streamlined
            management overview.

            Analyst View provides access to detailed
            financial breakdowns, underlying records
            and available data exports.
            """
        ),

        (
            "Does uploading a PDF or Word document "
            "change the financial dashboard?",

            """
            No. Supporting documents and structured
            financial records are maintained in
            separate repositories.
            """
        ),

        (
            "Can I replace an existing financial submission?",

            """
            Yes. Upload the replacement workbook,
            select the corresponding reporting stage
            and confirm the replacement after reviewing
            the extracted records.
            """
        ),

        (
            "Why are some financial figures displayed as N/A?",

            """
            The relevant financial information may
            be unavailable or insufficient for the
            requested calculation.

            Refer to the Methodology page for the
            treatment of missing and partial data.
            """
        ),

        (
            "Can I download charts for management presentations?",

            """
            Yes. Use the available Plotly chart
            toolbar to export chart images.

            Financial tables may also be downloaded
            using the available CSV export controls.
            """
        ),

        (
            "Are AI-generated answers authoritative?",

            """
            No. AI-generated answers are intended
            to support information retrieval and
            analysis.

            Important findings should be verified
            against official source records.
            """
        ),

        (
            "Where can I find financial definitions "
            "and calculation formulas?",

            """
            Refer to the Methodology page for
            financial definitions, calculation methods,
            White Space accounting, data processing,
            validation and analytical limitations.
            """
        )

    ]

    faq_search = st.text_input(
        "Search frequently asked questions",
        placeholder="Search by keyword...",
        key="about_faq_search"
    )

    search_term = faq_search.strip().lower()

    filtered_faqs = [

        (question, answer)

        for question, answer in faqs

        if not search_term

        or search_term in question.lower()

        or search_term in answer.lower()

    ]

    st.caption(
        f"{len(filtered_faqs)} of {len(faqs)} questions"
    )

    if not filtered_faqs:

        st.info(
            "No matching questions found. "
            "Try another keyword."
        )

    else:

        for question, answer in filtered_faqs:

            with st.expander(question):

                st.markdown(answer)


# ============================================================
# METHODOLOGY REFERENCE
# ============================================================

st.divider()

with st.container(border=True):

    st.subheader("📖 Understanding the Methodology")

    st.markdown("""
    The **Methodology** page is the dedicated reference
    for understanding how PAI processes financial
    information and generates analytical outputs.

    It covers financial definitions, calculation
    methods, White Space accounting, cross-tranche
    benchmarking, data processing, AI retrieval,
    validation and data governance.
    """)

    st.caption(
        "Access the Methodology page through "
        "the application navigation."
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    padding:24px;
    opacity:0.75;
    font-size:13px;
    line-height:1.8;
">

    <strong>Plans AI (PAI)</strong>

    <br>

    Strategic Planning & Financial Intelligence

    <br>

    Version 6.0

    <br><br>

    Financial Intelligence · Knowledge Retrieval ·
    Evidence-Informed Decision Support

</div>
""", unsafe_allow_html=True)
