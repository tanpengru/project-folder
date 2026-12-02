"""Plans AI About Us page."""
import streamlit as st


def render():
    st.header('About Plans AI')
    st.subheader('Turning Data into Insights. Turning Insights into Strategy.')
    st.markdown('Plans AI (PAI) is an integrated strategic planning, budget intelligence and knowledge management platform designed to support evidence-informed decision-making across Singapore’s Research, Innovation and Enterprise (RIE) ecosystem. It brings fragmented budget submissions, historical records and institutional knowledge into a unified analytical environment.')
    a, b = st.columns(2)
    with a:
        st.markdown('### Our vision\nA more connected, data-driven and forward-looking approach to strategic planning and budget stewardship.')
    with b:
        st.markdown('### Our mission\nTransform fragmented information into structured, reliable and actionable insights to support informed decisions and long-term planning.')
    st.subheader('Core capabilities')
    capabilities = [
        ('Budget Intelligence', 'Monitor allocations, FI approvals, commitments, cashflow and White Space through dashboards and historical trends.'),
        ('FI Master Database', 'Maintain a consistent register of published FIs with source traceability and verification.'),
        ('Strategic Benchmarking', 'Compare reporting periods, DHs and RIE tranches to support strategic reviews.'),
        ('White Space Monitoring', 'Track reported allocations, central reserves, top-ups and reconciliation.'),
        ('Data Quality and Governance', 'Identify exceptions and support human verification and review records.'),
        ('AI Knowledge Retrieval', 'Search institutional documents and budget records to support evidence-informed analysis.'),
    ]
    for i in range(0, len(capabilities), 2):
        for col, (title, description) in zip(st.columns(2), capabilities[i:i+2]):
            with col:
                with st.container(border=True):
                    st.markdown('**' + title + '**')
                    st.write(description)
    st.subheader('Our guiding principles')
    st.markdown('''- **Accuracy:** Ground insights in reliable and verified information.
- **Accountability:** Maintain traceability of sources and verification decisions.
- **Transparency:** Communicate missing information, discrepancies and limitations.
- **Consistency:** Apply budget definitions consistently.
- **Efficiency:** Reduce repetitive administrative work.
- **Human oversight:** Augment, rather than replace, professional judgement.
- **Responsible innovation:** Respect information security, data governance and institutional requirements.''')
    st.subheader('Our commitment')
    st.write('PAI aims to strengthen strategic planning, budget monitoring and institutional knowledge management through responsible analytics, automation and artificial intelligence.')
    st.divider()
    st.markdown('**One Platform. Connected Intelligence. Better Decisions.**')
    st.caption('Internal decision-support tool. Outputs do not constitute official budget statements, funding approvals or policy positions.')


    st.subheader("Budget benchmarking and database management")
    st.write('Historical DH benchmarking, consolidated budget analysis and editable database exports support strategic reviews and accountable updates.')

render()
