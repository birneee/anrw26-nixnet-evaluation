import matplotlib
matplotlib.rcParams["font.family"] = "serif"
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42

TOOLS = [
    "bash",
    "nixnet",
    "mininet",
    "containerlab",
]

TOOL_MARKERS = {
    "bash": "s",
    "nixnet": "o",
    "mininet": "D",
    "containerlab": "v",
}

TOOL_COLORS = {
    "bash": "#e07c4f",
    "nixnet": "#77b4df",
    "mininet": "#f7cb3f",
    "containerlab": "#1c60e6",
}

TOOL_NAMES = {
    "bash": "Bash",
    "nixnet": "NixNet",
    "mininet": "Mininet",
    "containerlab": "containerlab",
}