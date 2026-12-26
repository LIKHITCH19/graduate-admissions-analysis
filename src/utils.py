"""
Small helpers shared across the notebooks.

Mostly here so I don't have to fix the column names in every notebook -
the original Kaggle csv has trailing spaces in a couple of headers
('LOR ', 'Chance of Admit ') which breaks things like df['LOR'].
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_PATH = DATA_DIR / "Admission_Predict.csv"
IMG_DIR = Path(__file__).resolve().parents[1] / "images"

# colors I'm using for all the charts so they look consistent in the README
BLUE = "#2a78d6"
ORANGE = "#eb6834"
GREY = "#8a8985"

RENAME = {
    "Serial No.": "serial_no",
    "Serial No": "serial_no",
    "GRE Score": "gre",
    "TOEFL Score": "toefl",
    "University Rating": "univ_rating",
    "SOP": "sop",
    "LOR": "lor",
    "CGPA": "cgpa",
    "Research": "research",
    "Chance of Admit": "chance_of_admit",
}


def load_data(path=DATA_PATH):
    """Read the admissions csv and return it with clean snake_case columns."""
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip()
    df = df.rename(columns=RENAME)
    return df


def set_plot_style():
    plt.rcParams.update({
        "figure.figsize": (8, 4.5),
        "figure.dpi": 110,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "axes.titleweight": "bold",
        "axes.titlesize": 12,
        "font.size": 10,
    })


def save_fig(fig, name):
    IMG_DIR.mkdir(exist_ok=True)
    fig.savefig(IMG_DIR / name, bbox_inches="tight", dpi=130)
