"""
Icon Manager

Returns an icon based on the topic or keyword.
"""

ICON_MAP = {

    "database": "🗄️",
    "sql": "🗄️",
    "mysql": "🗄️",
    "oracle": "🗄️",

    "python": "🐍",
    "java": "☕",
    "javascript": "🟨",
    "html": "🌐",
    "css": "🎨",

    "network": "🌐",
    "cloud": "☁️",

    "ai": "🧠",
    "machine learning": "🤖",
    "deep learning": "🧠",

    "security": "🔒",
    "cybersecurity": "🛡️",

    "api": "🔗",

    "server": "🖥️",

    "data": "📊",

    "graph": "📈",

    "algorithm": "⚙️",

    "code": "💻",

    "file": "📄",

    "image": "🖼️",

    "video": "🎬",

    "audio": "🎧",

    "document": "📚",

    "default": "📘"

}


def get_icon(keyword):

    if not keyword:
        return ICON_MAP["default"]

    keyword = keyword.lower()

    for key in ICON_MAP:

        if key in keyword:
            return ICON_MAP[key]

    return ICON_MAP["default"]