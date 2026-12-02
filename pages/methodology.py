"""Plans AI methodology page."""
import streamlit as st


def render():
    st.header('Methodology')
    st.caption('Budget definitions · Data quality · Analytical governance')
    st.markdown('Plans AI adopts a structured, database-driven approach to budget monitoring, strategic analysis and knowledge retrieval across RIE tranches.')
    sections = [
        ('1. Data sources and integration', '''Budget submissions are extracted from Excel, standardised, reviewed and reconciled before publication. Dashboards use published database records rather than reading individual workbooks directly. PDF and DOCX documents form a separate knowledge repository. Historical summary-only submissions are supported without inventing FI records.'''),
        ('2. Budget data standardisation', '''Records are organised by RIE tranche, reporting period, Domain or Horizontal (DH), Funding Initiative (FI), funding source and implementing agency (IA). Budget amounts are stored in SGD million and may be displayed in millions or billions. Comparable DH names are harmonised where appropriate.'''),
        ('3. FI Master Database', '''Each FI has a master identifier within its tranche. Exact and similar names are proposed for linking across reporting periods, subject to review. Source workbook, sheet, row and review details support traceability. Changes in allocation, agency or funding source are flagged where applicable.'''),
        ('4. Budget indicators', '''| Indicator | Definition |
|---|---|
| DH allocation | Revised DH budget, including allocated White Space and top-ups, excluding central reserves. |
| FI allocation / approval | Reported FI funding, including verified planned budget proxies where applicable. |
| Commitment | Reported budget commitments. |
| Cashflow | Cumulative actual disbursements. |

Unallocated to FIs = DH allocation − FI allocation. Uncommitted allocation = DH allocation − commitment. Outstanding commitment = commitment − cashflow. Headline utilisation rates use DH allocation as denominator; FI-level utilisation may use FI allocation. Zero or missing denominators do not produce a meaningful rate.'''),
        ('5. Missing and planned budget data', '''An explicitly unreported commitment or cashflow in an existing FI field is treated as zero. An unavailable indicator or invalid value remains unresolved. Missing FI allocations are flagged, not silently converted to zero. Planned allocations may be included as budget provisions subject to verification; they do not establish formal approval. Partial totals are identified where applicable.'''),
        ('6. Funding source classification', '''NR Fund denotes funding identified as National Research Fund. Other funding is provisionally classified as Min Voted, including MTI-voted and MTI-A*STAR. Unclear sources are flagged for verification; confirmed mappings may be retained for future submissions.'''),
        ('7. White Space accounting', '''Allocated White Space and top-ups form part of revised DH budgets and must not be added again to the RIE envelope. The dashboard distinguishes the official envelope, total DH allocation, adjusted WS pool, cumulative WS allocated, central WS remaining and WS allocation rate.

WS allocation rate = cumulative WS allocated / adjusted WS pool × 100%. This is not expenditure utilisation.

Envelope variance = official envelope − total DH allocation − central WS remaining − other confirmed undistributed reserves. WS pool reconciliation compares the reported pool with allocated and remaining WS. Unknown balances remain unknown; no balance is inferred from DH budget growth. The WS Transaction Ledger complements the reported snapshot data.'''),
        ('8. Verification and reconciliation', '''Review covers missing allocations, new or similar FIs, funding sources, agencies, allocation changes, reductions in cumulative amounts, commitments exceeding allocations, cashflow exceeding commitments and differences between FI and DH totals. Individual and bulk verification are supported, with reasons recorded where required. Publication retains source and review records.'''),
        ('9. Historical analysis and benchmarking', '''Compare equivalent reporting stages or selected periods using absolute amounts, percentages of allocation, percentage changes and percentage-point differences. Consider reporting dates, DH structures and completeness. RIE2015, RIE2020, RIE2025, RIE2030 and other tranches may be included where data is available; manual mapping supports historical layouts not automatically recognised.'''),
        ('10. Budget Explorer and Data Quality Review', '''Explore published FI records by tranche, reporting period, DH, funding source, agency and FI. Inspect FI profiles and historical trends. Data Quality Review identifies and exports exceptions across published periods, including missing FI allocations.'''),
        ('11. AI-assisted search', '''Semantic retrieval uses locally generated embeddings across budget records and documents. Optional synthesis sends the question and retrieved passages to the configured OpenAI API only after explicit authorisation. Exact budget queries use structured database calculations rather than retrieved subsets. Verify AI-generated findings against source records before formal use.'''),
        ('12. Governance and limitations', '''Outputs depend on source quality, completeness and user verification. Reported, derived, provisional, missing and partial information should be distinguished. Plans AI supports professional judgement and does not replace official budget records, approval mechanisms or governance processes.'''),
    ]
    for heading, content in sections:
        with st.expander(heading, expanded=True):
            st.markdown(content)


    st.subheader("Budget benchmarking and database management")
    st.write('Historical DH benchmarking uses published comparable DH groups. Partial or missing data suppresses comparisons. Excel edits require review and a reason; FI and DH discrepancies remain flagged. SQLite backups preserve source workbooks.')

render()
