import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Task Manager",
    page_icon="📝",
    layout="centered"
)

# Custom Styling
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 850px;
    }

    .task-title {
        font-size: 20px;
        font-weight: 600;
        margin-bottom: 5px;
    }

    .task-description {
        color: #888888;
        font-size: 14px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# Session State
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "token" not in st.session_state:
    st.session_state.token = None


# Header
st.title("Task Manager")
st.caption("Organize your work. Stay productive.")
st.divider()


# Dashboard
if st.session_state.logged_in:

    headers = {
        "Authorization": f"Bearer {st.session_state.token}"
    }

    # Sidebar
    with st.sidebar:
        st.title("Account")
        st.write("You are logged in.")

        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.token = None
            st.rerun()

    # Fetch Tasks
    try:
        response = requests.get(
            f"{API_URL}/tasks/",
            headers=headers
        )

        if response.status_code == 200:
            tasks = response.json()

            completed_count = sum(
                1 for task in tasks if task["completed"]
            )
            pending_count = len(tasks) - completed_count

            # Task Summary
            st.subheader("Dashboard")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Tasks", len(tasks))
            col2.metric("Completed", completed_count)
            col3.metric("Pending", pending_count)

            st.divider()

            # Add Task
            st.subheader("Add New Task")

            with st.container(border=True):
                with st.form("task_form"):
                    title = st.text_input("Task Title")
                    description = st.text_area("Task Description")

                    submitted = st.form_submit_button(
                        "Add Task",
                        use_container_width=True
                    )

                    if submitted:
                        if not title.strip():
                            st.warning("Please enter a task title.")
                        else:
                            try:
                                add_response = requests.post(
                                    f"{API_URL}/tasks/",
                                    json={
                                        "title": title,
                                        "description": description
                                    },
                                    headers=headers
                                )

                                if add_response.status_code in (200, 201):
                                    st.success("Task added successfully!")
                                    st.rerun()
                                else:
                                    st.error(
                                        add_response.json().get(
                                            "detail",
                                            "Could not add task."
                                        )
                                    )

                            except requests.exceptions.ConnectionError:
                                st.error("Backend is not running.")

            st.divider()

            # View Tasks
            st.subheader("Your Tasks")

            if tasks:
                for task in tasks:

                    with st.container(border=True):

                        col1, col2 = st.columns([3, 1])

                        with col1:
                            st.markdown(
                                f'<div class="task-title">{task["title"]}</div>',
                                unsafe_allow_html=True
                            )

                        with col2:
                            if task["completed"]:
                                st.success("Completed")
                            else:
                                st.warning("Pending")

                        description = task.get("description")

                        if description:
                            st.write(description)
                        else:
                            st.caption("No description")

                        st.divider()

                        # Update Task
                        with st.expander("Edit Task"):

                            with st.form(f"edit_task_{task['id']}"):

                                updated_title = st.text_input(
                                    "Title",
                                    value=task["title"]
                                )

                                updated_description = st.text_area(
                                    "Description",
                                    value=task.get("description") or ""
                                )

                                updated_completed = st.checkbox(
                                    "Mark as Completed",
                                    value=task["completed"]
                                )

                                update_submitted = st.form_submit_button(
                                    "Save Changes",
                                    use_container_width=True
                                )

                                if update_submitted:

                                    if not updated_title.strip():
                                        st.warning("Title cannot be empty.")
                                    else:
                                        try:
                                            update_response = requests.put(
                                                f"{API_URL}/tasks/{task['id']}",
                                                json={
                                                    "title": updated_title,
                                                    "description": updated_description,
                                                    "completed": updated_completed
                                                },
                                                headers=headers
                                            )

                                            if update_response.status_code == 200:
                                                st.success("Task updated!")
                                                st.rerun()
                                            else:
                                                st.error("Could not update task.")

                                        except requests.exceptions.ConnectionError:
                                            st.error("Backend is not running.")

                        # Delete Task
                        if st.button(
                            "Delete Task",
                            key=f"delete_{task['id']}"
                        ):
                            try:
                                delete_response = requests.delete(
                                    f"{API_URL}/tasks/{task['id']}",
                                    headers=headers
                                )

                                if delete_response.status_code in (200, 204):
                                    st.success("Task deleted!")
                                    st.rerun()
                                else:
                                    st.error("Could not delete task.")

                            except requests.exceptions.ConnectionError:
                                st.error("Backend is not running.")

            else:
                st.info("No tasks found. Add your first task!")

        else:
            st.error("Could not fetch tasks.")

    except requests.exceptions.ConnectionError:
        st.error("Backend is not running. Please start FastAPI.")


# Authentication
else:

    st.info("Please login or create an account to continue.")

    page = st.radio(
        "Choose an option",
        ["Login", "Register"],
        horizontal=True
    )

    if page == "Register":

        st.subheader("Create Account")

        with st.container(border=True):

            with st.form("register_form"):

                username = st.text_input("Username")
                email = st.text_input("Email")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                register_submitted = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if register_submitted:

                    if not username or not email or not password:
                        st.warning("Please fill all fields.")

                    elif password != confirm_password:
                        st.error("Passwords do not match.")

                    else:
                        try:
                            response = requests.post(
                                f"{API_URL}/auth/register",
                                json={
                                    "username": username,
                                    "email": email,
                                    "password": password
                                }
                            )

                            if response.status_code in (200, 201):
                                st.success(
                                    "Account created successfully! Please login."
                                )
                            else:
                                st.error(
                                    response.json().get(
                                        "detail",
                                        "Registration failed."
                                    )
                                )

                        except requests.exceptions.ConnectionError:
                            st.error("Backend is not running.")

    else:

        st.subheader("Welcome Back")

        with st.container(border=True):

            with st.form("login_form"):

                username = st.text_input("Username")

                password = st.text_input(
                    "Password",
                    type="password"
                )

                login_submitted = st.form_submit_button(
                    "Login",
                    use_container_width=True
                )

                if login_submitted:

                    if username and password:

                        try:
                            response = requests.post(
                                f"{API_URL}/auth/login",
                                json={
                                    "username": username,
                                    "password": password
                                }
                            )

                            if response.status_code == 200:

                                data = response.json()

                                st.session_state.token = data["access_token"]
                                st.session_state.logged_in = True

                                st.rerun()

                            else:
                                st.error(
                                    response.json().get(
                                        "detail",
                                        "Login failed."
                                    )
                                )

                        except requests.exceptions.ConnectionError:
                            st.error("Backend is not running.")

                    else:
                        st.warning("Please enter username and password.")