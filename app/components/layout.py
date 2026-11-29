
"""Shared WardLume application layout."""

import os
import streamlit as st



NAVIGATION = (('Home.py', 'Home'), ('pages/01_Resilience_Scorecard.py', 'Resilience Scorecard'), ('pages/02_Recovery_Drivers.py', 'Recovery Drivers'), ('pages/03_Stress_Test.py', 'Stress Test'), ('pages/04_Waste_and_Supply_Lens.py', 'Waste & Supply Lens'), ('pages/05_Resource_Simulator.py', 'Resource Simulator'), ('pages/06_Recommendations.py', 'Recommendations'), ('pages/07_Challenge_Evidence.py', 'Challenge Evidence'))


def mobile_navigation():
    with st.container(key="wardlume_mobile_menu"):
        with st.expander("☰ Menu", expanded=False):
            for path, label in NAVIGATION:
                st.page_link(path, label=label)


def data_disclosure():
    if os.getenv("WARDLUME_MOCK") == "1":
        st.info(
            "Synthetic demonstration data. "
            "Illustrative software testing only."
        )
    else:
        st.info(
            "Synthetic challenge dataset (2018-2024). "
            "Healthcare performance and workforce values "
            "are simulated, not observed national outcomes."
        )


def mobile_disclosure():
    with st.container(key="wardlume_mobile_disclosure"):
        if os.getenv("WARDLUME_MOCK") == "1":
            st.info(
                "Synthetic demonstration data. "
                "Software testing only."
            )
        else:
            st.info(
                "Synthetic challenge data · 2018–2024. "
                "Simulated performance and workforce values; "
                "not observed national outcomes."
            )


def setup_page(title: str):
    st.set_page_config(
        page_title=f"{title} | WardLume",
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F4F7FB;
            color: #10263B;
        }

        [data-testid="stSidebar"] {
            background-color: #10263B;
        }

        [data-testid="stSidebar"] * {
            color: #E2E8F0 !important;
        }

        [data-testid="stSidebar"] a:hover {
            background-color: #164E63;
            border-radius: 8px;
        }

        .block-container {
            max-width: 1500px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        [data-testid="stMetric"] {
            background-color: white;
            border: 1px solid #DFE7EF;
            border-radius: 12px;
            padding: 20px;
        }

        [data-testid="stMetricValue"] {
            color: #0F766E;
        }

        .wardlume-hero {
            background: linear-gradient(
                120deg, #10263B, #0F766E
            );
            color: white;
            padding: 36px;
            border-radius: 16px;
            margin-bottom: 24px;
        }

        .wardlume-hero h1 {
            color: white;
            margin: 0;
            font-size: 2.5rem;
        }

        .wardlume-hero p {
            color: #D5F5F0;
            margin-top: 10px;
        }

        .wardlume-footer {
            color: #64748B;
            font-size: 0.8rem;
            padding-top: 20px;
        }

        .wardlume-demo-sidebar {
            background-color: #164E63;
            color: #CCFBF1 !important;
            border: 1px solid #2DD4BF;
            border-radius: 8px;
            padding: 12px;
            margin-bottom: 12px;
            font-size: 0.85rem;
            font-weight: 600;
        }

        .wardlume-demo-banner {
            background-color: #FFF7ED;
            color: #92400E;
            border: 1px solid #FCD34D;
            border-left: 4px solid #D97706;
            border-radius: 8px;
            padding: 12px 16px;
            margin-bottom: 20px;
            font-size: 0.85rem;
            font-weight: 500;
        }

        /* WardLume responsive mobile layout */
        @media screen and (max-width: 767px) {

            .block-container {
                padding-left: 1rem !important;
                padding-right: 1rem !important;
                padding-top: 3.5rem !important;
                padding-bottom: 2rem !important;
            }

            .wardlume-hero {
                padding: 20px !important;
                border-radius: 12px;
                margin-bottom: 12px;
            }

            .wardlume-hero h1 {
                font-size: 1.9rem !important;
                line-height: 1.2;
                padding: 0 !important;
                margin: 0 0 12px !important;
            }

            .wardlume-hero p {
                font-size: 0.95rem !important;
                line-height: 1.5;
                margin: 8px 0 !important;
            }

            [data-testid="stAlert"] p {
                font-size: 0.85rem !important;
                line-height: 1.45;
            }

            [data-testid="stMetric"] {
                padding: 12px !important;
                border-radius: 10px;
                min-width: 0;
            }

            [data-testid="stMetricValue"] {
                font-size: 1.6rem !important;
            }

            [data-testid="stMetricLabel"] p {
                font-size: 0.78rem !important;
                white-space: normal !important;
                overflow-wrap: anywhere;
            }

            .st-key-wardlume_scope_grid
            [data-testid="stHorizontalBlock"],
            .st-key-wardlume_summary_grid
            [data-testid="stHorizontalBlock"] {
                display: grid !important;
                grid-template-columns:
                    repeat(2, minmax(0, 1fr));
                gap: 10px !important;
            }

            .st-key-wardlume_scope_grid
            [data-testid="stColumn"],
            .st-key-wardlume_summary_grid
            [data-testid="stColumn"] {
                width: 100% !important;
                min-width: 0 !important;
                flex: none !important;
            }

            .st-key-wardlume_modules
            [data-testid="stVerticalBlockBorderWrapper"] {
                padding: 12px !important;
            }

            .st-key-wardlume_modules h3 {
                font-size: 1.05rem !important;
            }

            .st-key-wardlume_modules p {
                font-size: 0.85rem !important;
                line-height: 1.5;
            }

            [data-testid="stDataFrame"],
            [data-testid="stVegaLiteChart"],
            [data-testid="stPlotlyChart"] {
                max-width: 100% !important;
            }

            .wardlume-footer {
                font-size: 0.75rem;
                line-height: 1.5;
            }
        }


        /* WardLume Mobile UI v2 */

        .st-key-wardlume_mobile_menu,
        .st-key-wardlume_mobile_modules,
        .st-key-wardlume_mobile_disclosure,
        .st-key-wardlume_mobile_scope {
            display: none !important;
        }

        @media screen and (max-width: 767px) {

            .stApp {
                background: #F0F5FA;
            }

            .block-container {
                padding: 3.5rem 1rem 2rem !important;
            }

            .st-key-wardlume_mobile_menu,
            .st-key-wardlume_mobile_modules,
            .st-key-wardlume_mobile_disclosure,
            .st-key-wardlume_mobile_scope {
                display: flex !important;
            }

            .st-key-wardlume_desktop_disclosure,
            .st-key-wardlume_desktop_caption,
            .st-key-wardlume_scope_caption,
            .st-key-wardlume_scope_grid,
            .st-key-wardlume_modules {
                display: none !important;
            }

            .st-key-wardlume_mobile_menu details {
                background: #DFE6EE !important;
                border: none !important;
                border-radius: 8px !important;
            }

            .st-key-wardlume_mobile_menu summary {
                min-height: 44px;
                font-weight: 700 !important;
                color: #10263B !important;
            }

            .st-key-wardlume_mobile_menu a {
                min-height: 44px;
                border-radius: 6px;
            }

            .wardlume-hero {
                background: #10545B !important;
                padding: 18px !important;
                margin: 0 !important;
                border-radius: 14px !important;
            }

            .wardlume-hero h1 {
                font-size: 2.2rem !important;
                font-weight: 800 !important;
                line-height: 1.15 !important;
                margin: 0 0 8px !important;
            }

            .wardlume-hero p {
                font-size: 0.85rem !important;
                line-height: 1.45 !important;
                margin: 5px 0 !important;
            }

            .wardlume-hero p:last-child {
                font-size: 0.75rem !important;
                margin-top: 10px !important;
            }

            .st-key-wardlume_mobile_disclosure
            [data-testid="stAlert"] {
                border-radius: 6px;
            }

            .st-key-wardlume_mobile_disclosure p {
                font-size: 0.8rem !important;
                line-height: 1.4 !important;
            }

            .block-container h2,
            .block-container h3 {
                font-size: 1.3rem !important;
                font-weight: 700 !important;
                line-height: 1.25 !important;
            }

            .wardlume-mobile-kpis {
                display: grid;
                grid-template-columns:
                    repeat(2, minmax(0, 1fr));
                gap: 10px;
            }

            .wardlume-mobile-kpi {
                background: #FFFFFF;
                border: 1px solid #D5E0EB;
                border-radius: 10px;
                padding: 10px 14px;
                min-width: 0;
            }

            .wardlume-mobile-kpi-label {
                font-size: 0.85rem;
                color: #10263B;
                line-height: 1.3;
            }

            .wardlume-mobile-kpi-value {
                font-size: 1.95rem;
                color: #0F766E;
                line-height: 1.2;
                font-weight: 400;
            }

            .st-key-wardlume_mobile_modules
            [data-testid="stPageLink"] a {
                display: flex !important;
                align-items: center;
                box-sizing: border-box;
                width: 100%;
                min-height: 44px;
                background: #FFFFFF;
                border: 1px solid #D5E0EB;
                border-radius: 8px;
                padding: 8px 14px;
                color: #10263B !important;
                font-weight: 700 !important;
            }

            .st-key-wardlume_mobile_modules
            [data-testid="stPageLink"] a::after {
                content: "›";
                color: #0F766E;
                font-size: 1.2rem;
                margin-left: auto;
            }

            .st-key-wardlume_mobile_modules
            [data-testid="stVerticalBlock"] {
                gap: 6px !important;
            }
        }

        </style>
        """,
        unsafe_allow_html=True,
    )

    mobile_navigation()

    if title == "Overview":
        with st.container(key="wardlume_desktop_disclosure"):
            data_disclosure()
    else:
        data_disclosure()

    with st.sidebar:
        st.title("WardLume")
        st.caption("HEALTHCARE INTELLIGENCE")
        st.divider()

        if os.getenv("WARDLUME_MOCK") == "1":
            st.markdown(
                """
                <div class="wardlume-demo-sidebar">
                    ● DEMONSTRATION MODE
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.caption("10Alytics Global Data Hackathon 2026")
        st.caption(
            "SDG 12 — Responsible Consumption and Production"
        )


def page_header(title: str, description: str):
    st.title(title)
    st.caption(description)

    if os.getenv("WARDLUME_MOCK") == "1":
        st.markdown(
            """
            <div class="wardlume-demo-banner">
                <strong>Demonstration Mode:</strong>
                Synthetic demonstration data.
                Displayed results are not actual
                healthcare performance findings.
            </div>
            """,
            unsafe_allow_html=True,
        )


def footer():
    st.divider()

    st.markdown(
        """
        <div class="wardlume-footer">
            WardLume · Healthcare Resilience &amp;
            Sustainable Resource Intelligence<br>
            Better Care. Less Waste. Greater Resilience.<br>Synthetic data | Modelled estimates | Not for clinical or policy decisions.
        </div>
        """,
        unsafe_allow_html=True,
    )
