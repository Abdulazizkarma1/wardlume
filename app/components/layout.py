
"""Shared WardLume application layout."""

import os
import streamlit as st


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
                padding-top: 1rem !important;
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

        </style>
        """,
        unsafe_allow_html=True,
    )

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
