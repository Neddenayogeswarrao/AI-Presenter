"""
Theme Manager
Handles slide themes for the AI Learning Assistant.
"""


THEMES = {

    "education": {

        "name": "Education",

        "background": (248, 250, 252),

        "card": (255, 255, 255),

        "title": (30, 41, 59),

        "text": (71, 85, 105),

        "accent": (79, 70, 229)

    },

    "modern": {

        "name": "Modern",

        "background": (239, 246, 255),

        "card": (255, 255, 255),

        "title": (37, 99, 235),

        "text": (75, 85, 99),

        "accent": (59, 130, 246)

    },

    "dark": {

        "name": "Dark",

        "background": (17, 24, 39),

        "card": (31, 41, 55),

        "title": (255, 255, 255),

        "text": (209, 213, 219),

        "accent": (99, 102, 241)

    }

}


def get_theme(name="education"):
    """
    Return a theme dictionary.
    Defaults to 'education' if the theme is not found.
    """
    return THEMES.get(name.lower(), THEMES["education"])


def list_themes():
    """
    Return all available theme names.
    """
    return list(THEMES.keys())