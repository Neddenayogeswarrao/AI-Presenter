import os
import json
import uuid
import shutil


BASE_PROJECT_DIR = "outputs/projects"


def create_project(filename):

    """
    Creates a new project folder.

    Returns:
        project dictionary
    """

    project_id = uuid.uuid4().hex

    project_path = os.path.join(
        BASE_PROJECT_DIR,
        project_id
    )

    os.makedirs(project_path, exist_ok=True)

    os.makedirs(
        os.path.join(project_path, "slides"),
        exist_ok=True
    )

    os.makedirs(
        os.path.join(project_path, "images"),
        exist_ok=True
    )

    project = {

        "id": project_id,

        "name": filename,

        "path": project_path,

        "analysis": {},

        "storyboard": [],

        "frames": [],

        "script": "",

        "audio": "",

        "video": ""

    }

    save_project(project)

    return project


def save_project(project):

    """
    Save project.json
    """

    project_file = os.path.join(

        project["path"],

        "project.json"

    )

    with open(project_file, "w", encoding="utf-8") as f:

        json.dump(

            project,

            f,

            indent=4,

            ensure_ascii=False

        )


def load_project(project_id):

    """
    Load project.json
    """

    project_file = os.path.join(

        BASE_PROJECT_DIR,

        project_id,

        "project.json"

    )

    if not os.path.exists(project_file):

        return None

    with open(project_file, "r", encoding="utf-8") as f:

        return json.load(f)


def list_projects():

    """
    List all saved projects.
    """

    if not os.path.exists(BASE_PROJECT_DIR):

        return []

    projects = []

    for project in os.listdir(BASE_PROJECT_DIR):

        project_file = os.path.join(

            BASE_PROJECT_DIR,

            project,

            "project.json"

        )

        if os.path.exists(project_file):

            with open(project_file, "r", encoding="utf-8") as f:

                projects.append(json.load(f))

    return projects


def delete_project(project_id):

    """
    Delete project folder.
    """

    folder = os.path.join(

        BASE_PROJECT_DIR,

        project_id

    )

    if os.path.exists(folder):

        shutil.rmtree(folder)

        return True

    return False