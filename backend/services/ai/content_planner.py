"""
Smart Content Planner

Chooses the best slide style before rendering.
"""


class ContentPlanner:

    def __init__(self):
        pass

    def plan(self, storyboard):

        slides = []

        for index, scene in enumerate(storyboard, start=1):

            slide = scene.copy()

            # ---------------------------------
            # Always use numeric scene numbers
            # ---------------------------------

            slide["scene"] = index

            title = scene.get("title", "").lower()

            narration = scene.get("narration", "").lower()

            bullets = scene.get("bullets", [])

            text = title + " " + narration

            # ---------------------------------
            # Hero
            # ---------------------------------

            if index == 1:

                slide["layout"] = "hero"

            # ---------------------------------
            # Timeline
            # ---------------------------------

            elif any(word in text for word in [

                "history",

                "timeline",

                "evolution",

                "year",

                "generation"

            ]):

                slide["layout"] = "timeline"

            # ---------------------------------
            # Process
            # ---------------------------------

            elif any(word in text for word in [

                "step",

                "process",

                "workflow",

                "algorithm",

                "procedure"

            ]):

                slide["layout"] = "process"

            # ---------------------------------
            # Comparison
            # ---------------------------------

            elif any(word in text for word in [

                "difference",

                "compare",

                "vs",

                "advantages",

                "disadvantages"

            ]):

                slide["layout"] = "comparison"

            # ---------------------------------
            # Mindmap
            # ---------------------------------

            elif len(bullets) >= 5:

                slide["layout"] = "mindmap"

            # ---------------------------------
            # Default
            # ---------------------------------

            else:

                if index % 2 == 0:

                    slide["layout"] = "image_left"

                else:

                    slide["layout"] = "image_right"

            slides.append(slide)

        return slides