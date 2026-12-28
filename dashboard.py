
import requests
import pandas as pd
import streamlit as st
import plotly.express as px


# ==================================================
# 1. CONFIGURATION
# ==================================================

API_URL = "http://127.0.0.1:8000"
BATCH_SIZE = 200

JOB_ROLES = [
    "Data Analyst",
    "Business Analyst",
    "Product Analyst",
    "Software Engineer",
    "Python Developer",
    "Data Scientist",
    "Machine Learning Engineer",
    "Backend Developer",
    "Database Developer",
    "BI Analyst"
]

COLORS = [
    "#1E3A8A",
    "#0F766E",
    "#3B82F6",
    "#14B8A6",
    "#64748B",
    "#6366F1",
    "#0891B2"
]

st.set_page_config(
    page_title="Job Market Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. CUSTOM STYLING
# ==================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #F8FAFC;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    [data-testid="stSidebar"] {
        background-color: #172554;
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    [data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #E2E8F0;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.03);
    }

    h1, h2, h3 {
        color: #172554;
    }

    .main-header {
        background: linear-gradient(
            110deg,
            #172554,
            #1E40AF
        );
        padding: 28px 32px;
        border-radius: 14px;
        margin-bottom: 25px;
    }

    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 30px;
    }

    .main-header p {
        color: #CBD5E1;
        margin-top: 8px;
        margin-bottom: 0;
    }

    .section-description {
        color: #64748B;
        font-size: 14px;
        margin-top: -8px;
        margin-bottom: 20px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 3. API HELPER FUNCTIONS
# ==================================================

def get_api_data(endpoint, params=None):

    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


def load_all_jobs():

    jobs = []
    offset = 0

    while True:

        batch = get_api_data(
            "/jobs",
            params={
                "limit": BATCH_SIZE,
                "offset": offset
            }
        )

        if isinstance(batch, dict):
            batch = batch.get(
                "items",
                batch.get("jobs", [])
            )

        if not isinstance(batch, list):
            raise ValueError(
                "Unexpected response format from jobs API."
            )

        jobs.extend(batch)

        if len(batch) < BATCH_SIZE:
            break

        offset += BATCH_SIZE

    return pd.DataFrame(jobs)


def create_bar_chart(
    dataframe,
    x,
    y,
    title,
    horizontal=False
):

    if horizontal:

        fig = px.bar(
            dataframe,
            x=x,
            y=y,
            orientation="h",
            title=title,
            text=x,
            color_discrete_sequence=COLORS
        )

        fig.update_layout(
            yaxis={
                "categoryorder": "total ascending"
            }
        )

    else:

        fig = px.bar(
            dataframe,
            x=x,
            y=y,
            title=title,
            text=y,
            color_discrete_sequence=COLORS
        )

    fig.update_layout(
        template="plotly_white",
        font=dict(
            family="Arial",
            color="#334155"
        ),
        title_font_size=17,
        margin=dict(l=15, r=15, t=55, b=15),
        plot_bgcolor="white",
        paper_bgcolor="white"
    )

    return fig


def show_error(message, error):

    st.error(f"{message}: {error}")


# ==================================================
# 4. SIDEBAR NAVIGATION
# ==================================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding: 15px 0 25px 0;">
            <h2 style="color:white; margin-bottom:0;">
                📊 JM Intelligence
            </h2>
            <p style="color:#CBD5E1; font-size:13px;">
                Job Market Analytics Platform
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Skills Intelligence",
            "Salary & Hiring",
            "Job Explorer"
        ],
        label_visibility="visible"
    )

    st.markdown("---")

    st.caption("PROJECT INFORMATION")

    st.markdown(
        """
        **Job Market Intelligence System**

        Python · FastAPI · SQLite · Streamlit

        Analytics powered by Plotly.
        """
    )


# ==================================================
# 5. MAIN HEADER
# ==================================================

st.markdown(
    """
    <div class="main-header">
        <h1>Job Market Intelligence System</h1>
        <p>
            Explore hiring trends, discover in-demand skills,
            analyse salaries and understand the job market.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 6. OVERVIEW PAGE
# ==================================================

if page == "Overview":

    st.subheader("Market Overview")

    st.markdown(
        '<p class="section-description">'
        'A snapshot of the current job market dataset.'
        '</p>',
        unsafe_allow_html=True
    )

    try:

        overview = get_api_data("/analytics/overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Job Listings",
            f"{overview['total_jobs']:,}"
        )

        col2.metric(
            "Unique Job Roles",
            overview["distinct_roles"]
        )

        col3.metric(
            "Locations",
            overview["distinct_locations"]
        )

        col4.metric(
            "Jobs with Salary Data",
            overview["jobs_with_salary_data"]
        )

    except (requests.RequestException, KeyError, ValueError) as error:

        show_error("Unable to load market overview", error)


    # Job distribution and locations

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### Jobs by Role")

        try:

            roles_df = pd.DataFrame(
                get_api_data("/analytics/roles")
            )

            if not roles_df.empty:

                fig = create_bar_chart(
                    roles_df.sort_values("count"),
                    "count",
                    "role",
                    "Job Distribution by Role",
                    horizontal=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No role data available.")

        except (requests.RequestException, ValueError, KeyError) as error:

            show_error("Unable to load role data", error)


    with col2:

        st.markdown("### Jobs by Location")

        try:

            locations_df = pd.DataFrame(
                get_api_data("/analytics/locations")
            )

            if not locations_df.empty:

                fig = create_bar_chart(
                    locations_df.sort_values("count"),
                    "count",
                    "location",
                    "Job Distribution by Location",
                    horizontal=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No location data available.")

        except (requests.RequestException, ValueError, KeyError) as error:

            show_error("Unable to load location data", error)


    # Hiring companies and experience

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### Top Hiring Companies")

        try:

            companies_df = pd.DataFrame(
                get_api_data(
                    "/analytics/companies",
                    params={"limit": 10}
                )
            )

            if not companies_df.empty:

                fig = create_bar_chart(
                    companies_df.sort_values("job_count"),
                    "job_count",
                    "company",
                    "Top 10 Hiring Companies",
                    horizontal=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No company data available.")

        except (requests.RequestException, ValueError, KeyError) as error:

            show_error("Unable to load company data", error)


    with col2:

        st.markdown("### Experience Distribution")

        try:

            experience_df = pd.DataFrame(
                get_api_data("/analytics/experience")
            )

            if not experience_df.empty:

                fig = create_bar_chart(
                    experience_df.sort_values("job_count"),
                    "job_count",
                    "experience",
                    "Jobs by Experience Level",
                    horizontal=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No experience data available.")

        except (requests.RequestException, ValueError, KeyError) as error:

            show_error("Unable to load experience data", error)


# ==================================================
# 7. SKILLS INTELLIGENCE PAGE
# ==================================================

elif page == "Skills Intelligence":

    st.subheader("Skills Intelligence")

    st.markdown(
        '<p class="section-description">'
        'Understand which technical and professional skills '
        'are most frequently required by employers.'
        '</p>',
        unsafe_allow_html=True
    )

    # Individual role skill demand

    st.markdown("### Skill Demand by Job Role")

    selected_role = st.selectbox(
        "Choose a job role",
        ["All Roles"] + JOB_ROLES
    )

    try:

        params = {}

        if selected_role != "All Roles":
            params["role"] = selected_role

        skills_df = pd.DataFrame(
            get_api_data(
                "/analytics/skills",
                params=params
            )
        )

        if not skills_df.empty:

            fig = px.bar(
                skills_df,
                x="count",
                y="skill",
                orientation="h",
                title=f"Most In-Demand Skills - {selected_role}",
                text="count",
                color="count",
                color_continuous_scale=[
                    "#BFDBFE",
                    "#1E3A8A"
                ]
            )

            fig.update_layout(
                template="plotly_white",
                yaxis={
                    "categoryorder": "total ascending"
                },
                xaxis_title="Number of Job Listings",
                yaxis_title="Skill"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("No skill data available.")

    except (requests.RequestException, ValueError, KeyError) as error:

        show_error("Unable to load skill demand", error)


    # Skill comparison

    st.divider()

    st.markdown("### Compare Skills Across Job Roles")

    st.write(
        "Select multiple roles to identify common skills "
        "and differences in skill requirements."
    )

    comparison_roles = st.multiselect(
        "Select roles for comparison",
        options=JOB_ROLES,
        default=[
            "Data Analyst",
            "Software Engineer"
        ],
        max_selections=5
    )

    if len(comparison_roles) < 2:

        st.info("Select at least two roles to compare.")

    else:

        try:

            comparison_params = [
                ("roles", role)
                for role in comparison_roles
            ]

            comparison_df = pd.DataFrame(
                get_api_data(
                    "/analytics/skill-comparison",
                    params=comparison_params
                )
            )

            if not comparison_df.empty:

                fig = px.bar(
                    comparison_df,
                    x="count",
                    y="skill",
                    color="role",
                    barmode="group",
                    orientation="h",
                    text="count",
                    title="Skill Demand Across Selected Roles",
                    color_discrete_sequence=COLORS
                )

                fig.update_layout(
                    template="plotly_white",
                    yaxis={
                        "categoryorder": "total ascending"
                    },
                    xaxis_title="Number of Job Listings",
                    yaxis_title="Skill",
                    legend_title="Job Role"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    "No comparison data available for these roles."
                )

        except (requests.RequestException, ValueError, KeyError) as error:

            show_error("Unable to load skill comparison", error)


# ==================================================
# 8. SALARY & HIRING PAGE
# ==================================================

elif page == "Salary & Hiring":

    st.subheader("Salary & Hiring Analytics")

    st.markdown(
        '<p class="section-description">'
        'Explore salary patterns, hiring companies, '
        'locations and experience requirements.'
        '</p>',
        unsafe_allow_html=True
    )

    # Salary comparison

    st.markdown("### Salary Comparison Across Roles")

    try:

        salary_df = pd.DataFrame(
            get_api_data("/analytics/salaries")
        )

        if not salary_df.empty:

            salary_df = salary_df.dropna(
                subset=["average_midpoint"]
            )

        if not salary_df.empty:

            fig = px.bar(
                salary_df,
                x="role",
                y="average_midpoint",
                color="currency",
                text_auto=",.0f",
                title="Average Salary by Job Role",
                labels={
                    "role": "Job Role",
                    "average_midpoint": "Average Salary",
                    "currency": "Currency"
                },
                color_discrete_sequence=COLORS
            )

            fig.update_layout(
                template="plotly_white",
                xaxis_title="Job Role",
                yaxis_title="Average Salary"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info("No salary information available.")

    except (requests.RequestException, ValueError, KeyError) as error:

        show_error("Unable to load salary data", error)


    # Companies and experience

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### Top Hiring Companies")

        try:

            companies_df = pd.DataFrame(
                get_api_data(
                    "/analytics/companies",
                    params={"limit": 10}
                )
            )

            if not companies_df.empty:

                fig = create_bar_chart(
                    companies_df.sort_values("job_count"),
                    "job_count",
                    "company",
                    "Companies by Job Listings",
                    horizontal=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No company information available.")

        except (requests.RequestException, ValueError, KeyError) as error:

            show_error("Unable to load companies", error)


    with col2:

        st.markdown("### Experience Requirements")

        try:

            experience_df = pd.DataFrame(
                get_api_data("/analytics/experience")
            )

            if not experience_df.empty:

                fig = create_bar_chart(
                    experience_df.sort_values("job_count"),
                    "job_count",
                    "experience",
                    "Experience Distribution",
                    horizontal=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:
                st.info("No experience data available.")

        except (requests.RequestException, ValueError, KeyError) as error:

            show_error("Unable to load experience data", error)


    # Location insights

    st.divider()

    st.markdown("### Hiring Across Locations")

    try:

        locations_df = pd.DataFrame(
            get_api_data("/analytics/locations")
        )

        if not locations_df.empty:

            fig = create_bar_chart(
                locations_df.sort_values("count"),
                "count",
                "location",
                "Job Listings by City",
                horizontal=True
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            st.info("No location data available.")

    except (requests.RequestException, ValueError, KeyError) as error:

        show_error("Unable to load location data", error)


# ==================================================
# 9. JOB EXPLORER PAGE
# ==================================================

elif page == "Job Explorer":

    st.subheader("Job Listings Explorer")

    st.markdown(
        '<p class="section-description">'
        'Search, filter and explore individual job opportunities.'
        '</p>',
        unsafe_allow_html=True
    )

    try:

        with st.spinner("Loading job listings..."):

            jobs_df = load_all_jobs()

        if jobs_df.empty:

            st.info("No job listings found.")

        else:

            st.success(
                f"{len(jobs_df):,} job listings loaded successfully."
            )

            # Search and filters

            st.markdown("### Search and Filters")

            col1, col2 = st.columns(2)

            with col1:

                search_term = st.text_input(
                    "Search by title or company",
                    placeholder="e.g. Data Analyst or Infosys"
                )

            with col2:

                available_roles = sorted(
                    jobs_df["title"].dropna().unique().tolist()
                )

                selected_job_role = st.selectbox(
                    "Job Role",
                    ["All Roles"] + available_roles
                )

            col3, col4 = st.columns(2)

            with col3:

                available_locations = sorted(
                    jobs_df["location"].dropna().unique().tolist()
                )

                selected_location = st.selectbox(
                    "Location",
                    ["All Locations"] + available_locations
                )

            with col4:

                experience_values = sorted(
                    jobs_df["experience"].dropna().unique().tolist()
                )

                selected_experience = st.selectbox(
                    "Experience Level",
                    ["All Levels"] + experience_values
                )


            # Salary filter

            st.markdown("### Salary Filter")

            salary_jobs = jobs_df.copy()

            salary_jobs["salary_min"] = pd.to_numeric(
                salary_jobs["salary_min"],
                errors="coerce"
            )

            salary_jobs["salary_max"] = pd.to_numeric(
                salary_jobs["salary_max"],
                errors="coerce"
            )

            salary_jobs = salary_jobs.dropna(
                subset=["salary_min", "salary_max"]
            )

            salary_range = None

            if not salary_jobs.empty:

                min_salary = int(
                    salary_jobs["salary_min"].min()
                )

                max_salary = int(
                    salary_jobs["salary_max"].max()
                )

                if min_salary < max_salary:

                    salary_range = st.slider(
                        "Annual salary range (INR)",
                        min_value=min_salary,
                        max_value=max_salary,
                        value=(min_salary, max_salary),
                        step=50000,
                        format="₹%d"
                    )

                else:

                    salary_range = (
                        min_salary,
                        max_salary
                    )

            else:

                st.info("Salary information is unavailable.")


            # Apply filters

            filtered_jobs = jobs_df.copy()

            if search_term:

                search_mask = (
                    filtered_jobs["title"].astype(str).str.contains(
                        search_term,
                        case=False,
                        na=False
                    )
                    |
                    filtered_jobs["company"].astype(str).str.contains(
                        search_term,
                        case=False,
                        na=False
                    )
                )

                filtered_jobs = filtered_jobs[search_mask]


            if selected_job_role != "All Roles":

                filtered_jobs = filtered_jobs[
                    filtered_jobs["title"] == selected_job_role
                ]


            if selected_location != "All Locations":

                filtered_jobs = filtered_jobs[
                    filtered_jobs["location"] == selected_location
                ]


            if selected_experience != "All Levels":

                filtered_jobs = filtered_jobs[
                    filtered_jobs["experience"] == selected_experience
                ]


            if salary_range is not None:

                filtered_jobs["salary_min"] = pd.to_numeric(
                    filtered_jobs["salary_min"],
                    errors="coerce"
                )

                filtered_jobs["salary_max"] = pd.to_numeric(
                    filtered_jobs["salary_max"],
                    errors="coerce"
                )

                filtered_jobs = filtered_jobs[
                    filtered_jobs["salary_min"].notna()
                    & filtered_jobs["salary_max"].notna()
                    & (
                        filtered_jobs["salary_min"]
                        >= salary_range[0]
                    )
                    & (
                        filtered_jobs["salary_max"]
                        <= salary_range[1]
                    )
                ]


            # Results

            st.divider()

            result_col1, result_col2 = st.columns(2)

            result_col1.metric(
                "Matching Jobs",
                len(filtered_jobs)
            )

            result_col2.metric(
                "Total Jobs",
                len(jobs_df)
            )


            display_columns = [
                column for column in [
                    "title",
                    "company",
                    "location",
                    "experience",
                    "salary_min",
                    "salary_max",
                    "currency",
                    "skills"
                ]
                if column in filtered_jobs.columns
            ]

            st.dataframe(
                filtered_jobs[display_columns],
                use_container_width=True,
                hide_index=True
            )


            # Individual job details

            if not filtered_jobs.empty:

                st.divider()

                st.markdown("### Individual Job Details")

                selected_index = st.selectbox(
                    "Select a job listing",
                    filtered_jobs.index,
                    format_func=lambda index: (
                        f"{filtered_jobs.loc[index, 'title']} - "
                        f"{filtered_jobs.loc[index, 'company']}"
                    )
                )

                selected_job = filtered_jobs.loc[selected_index]

                with st.container(border=True):

                    st.markdown(
                        f"#### {selected_job.get('title', 'N/A')}"
                    )

                    st.write(
                        f"**Company:** "
                        f"{selected_job.get('company', 'N/A')}"
                    )

                    st.write(
                        f"**Location:** "
                        f"{selected_job.get('location', 'N/A')}"
                    )

                    st.write(
                        f"**Experience:** "
                        f"{selected_job.get('experience', 'N/A')}"
                    )

                    st.write(
                        f"**Skills:** "
                        f"{selected_job.get('skills', 'N/A')}"
                    )

                    st.write(
                        f"**Description:** "
                        f"{selected_job.get('description', 'N/A')}"
                    )

                    job_url = selected_job.get("url")

                    if (
                        pd.notna(job_url)
                        and str(job_url).startswith("https://")
                    ):

                        st.link_button(
                            "Visit Job Listing",
                            str(job_url)
                        )

            else:

                st.warning(
                    "No jobs match the selected filters. "
                    "Try changing your search criteria."
                )

    except requests.RequestException as error:

        show_error("Unable to load job listings", error)

    except (ValueError, KeyError) as error:

        show_error("Problem processing job data", error)


# ==================================================
# 10. FOOTER
# ==================================================

st.divider()

st.caption(
    "Job Market Intelligence System | "
    "Built with Python, FastAPI, SQLite and Streamlit"
)

st.caption(
    "Note: The current demonstration dataset contains "
    "synthetic job listings and illustrative salary figures."
)
