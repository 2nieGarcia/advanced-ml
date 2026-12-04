# Advanced Machine Learning (CCADMACL)

**Student:** Antonio B. Garcia Jr.
**Section:** COM242
**School Year:** 2026-2027

Laboratory activities and exercises for the Advanced Machine Learning course.

## Repository Structure

```
.
├── activities/          Laboratory activities
├── exercises/           CCADMACL exercises, one folder per exercise
├── webinar/             Class Exchange Webinar reflection
├── notes/               Course notes
└── requirements.txt     Python dependencies
```

## Activities

| No. | Topic | Notebook | Output |
|---|---|---|---|
| 1 | K-Means Clustering | [Garcia_COM242_Activity_1.ipynb](activities/Activity_1/Garcia_COM242_Activity_1.ipynb) | [Screenshot](activities/Activity_1/Garcia_COM242_Activity_1.png) |

## Exercises

| No. | Topic | Notebook | Output |
|---|---|---|---|
| 1 | Generative vs. Discriminative Models | [Garcia_Exercise_1_CCADMACL.ipynb](exercises/Exercise_1/Garcia_Exercise_1_CCADMACL.ipynb) | [PDF](exercises/Exercise_1/Garcia_Exercise_1_CCADMACL.pdf) |
| 2 | Feature Selection | [Garcia_Exercise_2_CCADMACL.ipynb](exercises/Exercise_2/Garcia_Exercise_2_CCADMACL.ipynb) | [Explainer](exercises/Exercise_2/Feature_Selection_80-20.html) |
| 3 | Feature Engineering | [Exercise_3_Garcia_COM242.ipynb](exercises/Exercise_3/Exercise_3_Garcia_COM242.ipynb) | [ex3_output/](exercises/Exercise_3/ex3_output/) |
| 4 | Unsupervised Learning | [Exercise_4_Garcia_COM242.ipynb](exercises/Exercise_4/Exercise_4_Garcia_COM242.ipynb) | [ex4_output/](exercises/Exercise_4/ex4_output/) |

## Other Requirements

- [Class Exchange Webinar reflection](webinar/Garcia_COM242_Class-Exchange-Webinar.pdf)
- [Course notes](notes/Garcia_COM242_Notes.docx)

## Running the Notebooks

Requires Python 3.11 or later.

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

Open any notebook and run all cells. Datasets are downloaded automatically from Kaggle through `kagglehub`. Exercises 3 and 4 write their CSV results to an output folder next to the notebook.
