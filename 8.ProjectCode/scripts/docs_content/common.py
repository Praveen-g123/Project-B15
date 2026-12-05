"""Shared constants for all document generators (names, paths, references)."""
from pathlib import Path

BATCH = Path(__file__).resolve().parents[3]
ROOT = BATCH / "8.ProjectCode"
DG = ROOT / "docs" / "diagrams"
CH = ROOT / "docs" / "charts"
SS = ROOT / "docs" / "screenshots"

TITLE = "AI-Driven Distributed OP Booking System with Intelligent Disease Severity Analysis and Dynamic Queue Position System"
PRODUCT = "MediQueue"
STUDENTS = [("G. PRAVEEN KUMAR", "23K91A6768"), ("K. AKSHAYA", "23K91A6784"), ("G. AKSHAYA", "23K91A6767"), ("N. DHEERAJ KUMAR", "23K91A67C4")]
GUIDE = "MRS J. ASHWINI REDDY"
GUIDE_DESIG = "[DESIGNATION]"
DEPT = "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE)"
COLLEGE = "[COLLEGE NAME]"
ADDRESS = "[COLLEGE ADDRESS / AFFILIATING UNIVERSITY]"
YEAR = "[ACADEMIC YEAR, e.g. 2026-2027]"
BATCH_NAME = "Batch B15 (CSDS-B)"


def dg(n):
    return str(DG / f"{n}.png")


def ch(n):
    return str(CH / f"{n}.png")


def ss(n):
    return str(SS / f"{n}.png")


# numbered IEEE reference list (order fixed; documents cite by these numbers)
REFS = [
    'C. Valenzuela-Núñez, G. Latorre-Núñez, and F. Troncoso-Espinosa, "Smart medical appointment scheduling: Optimization, machine learning, and overbooking to enhance resource utilization," *IEEE Access*, vol. 12, 2024, doi: 10.1109/ACCESS.2024.3349953.',
    '"Using machine learning techniques to reduce uncertainty for outpatient appointment scheduling practices in outpatient clinics," *Omega*, 2023.',
    '"Smart healthcare appointment scheduling using machine learning," *Iconic Research and Engineering Journals*, 2026.',
    '"Simulation-based optimization of outpatient appointment scheduling in a Vietnam\'s oncology hospital," *Int. J. Sci. Res. (IJSR)*, 2025.',
    '"Artificial intelligence machine learning-driven outpatient appointment management: A qualitative study on acceptability," *Digital Health*, 2025.',
    'T. Cayirli and E. Veral, "Outpatient scheduling in health care: A review of literature," *Prod. Oper. Manage.*, vol. 12, no. 4, pp. 519-549, Dec. 2003.',
    'L. R. LaGanga and S. R. Lawrence, "Clinic overbooking to improve patient access and increase provider productivity," *Decis. Sci.*, vol. 38, no. 2, pp. 251-276, May 2007.',
    'D. A. Hanauer and Y. Huang, "Patient no-show predictive model development using multiple data sources for an effective overbooking approach," *Appl. Clin. Informat.*, vol. 5, no. 3, pp. 836-860, 2014.',
    'C. Zacharias and M. Pinedo, "Appointment scheduling with no-shows and overbooking," *Prod. Oper. Manage.*, vol. 23, no. 5, pp. 788-801, May 2014.',
    'M. Samorani and L. R. LaGanga, "Outpatient appointment scheduling given individual day-dependent no-show predictions," *Eur. J. Oper. Res.*, vol. 240, no. 1, pp. 245-257, Jan. 2015.',
    'S. L. Harris and M. Samorani, "On selecting a probabilistic classifier for appointment no-show prediction," *Decis. Support Syst.*, vol. 142, Mar. 2021, Art. no. 113472.',
    'Y.-H. Kuo, H. Balasubramanian, and Y. Chen, "Medical appointment overbooking and optimal scheduling: Tradeoffs between schedule efficiency and accessibility to service," *Flexible Services Manuf. J.*, vol. 32, no. 1, pp. 72-101, Mar. 2020.',
    'J. Sun et al., "Reducing waiting time and raising outpatient satisfaction in a Chinese public tertiary general hospital - An interrupted time series study," *BMC Public Health*, vol. 17, no. 1, pp. 1-11, Dec. 2017.',
    'E. Kaplan-Lewis and S. Percac-Lima, "No-show to primary care appointments: Why patients do not come," *J. Primary Care Community Health*, vol. 4, no. 4, pp. 251-255, Oct. 2013.',
    'A. S. Hwang et al., "Appointment \'no-shows\' are an independent predictor of subsequent quality of care and resource utilization outcomes," *J. Gen. Internal Med.*, vol. 30, pp. 1426-1433, Mar. 2015.',
    'R. Alizadeh, J. Rezaeian, M. Abedi, and R. Chiong, "A modified genetic algorithm for non-emergency outpatient appointment scheduling with highly demanded medical services considering patient priorities," *Comput. Ind. Eng.*, vol. 139, Jan. 2020, Art. no. 106106.',
    'F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *J. Mach. Learn. Res.*, vol. 12, pp. 2825-2830, 2011.',
    'B. Zadrozny and C. Elkan, "Transforming classifier scores into accurate multiclass probability estimates," in *Proc. 8th ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining*, 2002, pp. 694-699.',
    'N. Gilboy, P. Tanabe, D. Travers, and A. M. Rosenau, *Emergency Severity Index (ESI): A Triage Tool for Emergency Department Care, Version 4*, AHRQ Pub. No. 12-0014, Rockville, MD, USA, 2012.',
    'M. Haklay and P. Weber, "OpenStreetMap: User-generated street maps," *IEEE Pervasive Comput.*, vol. 7, no. 4, pp. 12-18, Oct. 2008.',
    'S. Mitchell, M. O\'Sullivan, and I. Dunning, "PuLP: A linear programming toolkit for Python," Univ. of Auckland, 2011.',
    '"Disease Symptom Prediction," Kaggle dataset (CC BY-SA 4.0). [Online]. Available: https://www.kaggle.com/datasets/itachi9604/disease-symptom-description-dataset',
    '"Medical Appointment No Shows," Kaggle dataset (CC BY-NC-SA 4.0). [Online]. Available: https://www.kaggle.com/datasets/joniarroba/noshowappointments',
    '"Doctor\'s Specialty Recommendation System," Kaggle dataset (CC BY-SA 4.0). [Online]. Available: https://www.kaggle.com/datasets/ebrahimelgazar/doctor-specialist-recommendation-system',
]
REF_NOTE = ("Authors, volumes and pages of references [2]-[5] were not recorded in the batch literature survey, so only the title, venue "
            "and year are given; entries [6]-[16] are taken from the reference list of the base paper [1].")
