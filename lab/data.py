"""Made-up job boards and postings.

Every board, company and posting here is fictional. The data is built
from a fixed seed, so it comes out the same on every computer, every run.
"""
import random

SEED = 2026
NUM_BOARDS = 40
POSTINGS_PER_BOARD = 25

# How long each board takes to answer, in seconds. Real websites are
# slow because they make you wait, not because your laptop is busy.
DELAYS = (0.3, 0.5, 0.7)

_BOARD_FIRST = ("Harbor", "Juniper", "Copper", "Lantern", "Meadow", "Quarry", "Willow", "Saffron")
_BOARD_SECOND = ("Jobs", "Careers", "Board", "Roles", "Openings")

_COMPANY_FIRST = ("Pebble", "Fern", "Orbit", "Tidal", "Quill", "Maple", "Signal", "Ember", "Cobalt", "Thistle")
_COMPANY_SECOND = ("loop", "works", "field", "stack", "yard", "craft", "base", "line")

_TITLE_FIRST = ("Customer", "Technical", "Learning", "Product", "Partner", "Developer", "Support", "Sales")
_TITLE_SECOND = ("Enablement", "Education", "Onboarding", "Success", "Operations", "Experience", "Training", "Programs")
_TITLE_THIRD = ("Manager", "Specialist", "Lead", "Designer", "Engineer", "Analyst", "Partner", "Coordinator")
_LOCATIONS = ("Remote", "Remote (Europe)", "Remote (Americas)", "Hybrid", "Remote (worldwide)")

_SENTENCES = (
    "You will onboard new customers and help them reach their first win quickly.",
    "Our learners range from first-time users to experienced administrators.",
    "You will design trainings, short videos and hands-on labs for our platform.",
    "The team owns the academy, the help center and the certification program.",
    "You will work closely with product managers, engineers and support.",
    "We measure adoption, completion and the questions customers still ask.",
    "Experience with instructional design or curriculum planning is a plus.",
    "You will run live sessions and turn the best ones into self-paced courses.",
    "We care about clear writing, accessible design and honest feedback.",
    "You will help sales and partners explain the product to technical buyers.",
    "Comfort with APIs, command lines or simple scripts will help you here.",
    "You will keep the documentation, examples and release notes up to date.",
    "Our customers are small teams, large enterprises and the public sector.",
    "You will interview users to find out where they get stuck and why.",
    "This role reports to the head of customer experience.",
    "We offer flexible hours, a learning budget and a calm, kind team.",
    "You will build onboarding journeys that people actually finish.",
    "You will coach colleagues who teach, so their sessions land better.",
    "We ship every week, so the training has to keep up with the product.",
    "You will use data to decide which course to fix first.",
    "Educational background in teaching, design or engineering is welcome.",
    "You will plan the curriculum for new hires in the field team.",
    "Some travel to customer sites may be needed a few times a year.",
    "You will test every lab yourself before a customer ever sees it.",
    "You will write clear guides that a busy administrator can follow alone.",
    "Our product helps teams plan, track and automate their daily work.",
    "You will turn common support tickets into short, searchable answers.",
    "We look for someone who enjoys explaining hard ideas in simple words.",
    "You will review new features early and plan how customers will learn them.",
    "Experience with a learning management system is helpful but not required.",
    "You will host office hours where customers bring their real questions.",
    "We work across time zones and write things down so nobody is left out.",
    "You will build a library of templates that customers can copy and adapt.",
    "You will help customer success managers run better kickoff calls.",
    "We are a small company, so you will shape how the team works.",
    "You will collect feedback after every session and act on what you hear.",
)


def _board_names():
    names = [f"{a} {b}" for a in _BOARD_FIRST for b in _BOARD_SECOND]
    random.Random(SEED).shuffle(names)
    return names[:NUM_BOARDS]


def _posting(rng, board_id, number):
    title = f"{rng.choice(_TITLE_FIRST)} {rng.choice(_TITLE_SECOND)} {rng.choice(_TITLE_THIRD)}"
    company = rng.choice(_COMPANY_FIRST) + rng.choice(_COMPANY_SECOND)
    description = " ".join(rng.sample(_SENTENCES, 20))
    return {
        "id": f"{board_id}-{number:02d}",
        "title": title,
        "company": company,
        "location": rng.choice(_LOCATIONS),
        "description": description,
    }


def make_boards():
    """Return all boards with their postings, the same every time."""
    boards = []
    for index, name in enumerate(_board_names()):
        board_id = f"b{index + 1:02d}"
        rng = random.Random(f"{SEED}-{board_id}")
        boards.append({
            "id": board_id,
            "name": name,
            "delay": DELAYS[index % len(DELAYS)],
            "postings": [_posting(rng, board_id, n + 1) for n in range(POSTINGS_PER_BOARD)],
        })
    return boards


def make_postings():
    """All postings from all boards, without going through the server."""
    return [posting for board in make_boards() for posting in board["postings"]]
