# Dengue Rescue

Two educational games that teach dengue prevention to school-aged youth and families in Karachi. Built for the Cell Biology final project at Habib University.

**[Play Dengue Rescue Run in your browser](https://ashh-kumar.itch.io/dengue-rescue-run)** (free, hosted on itch.io by teammate Ashish Kumar)

> Educational games only. They do not diagnose or treat dengue. The nutrition meter in Dengue Rescue Run is a game score, not a medical measure.

## Why this project

Dengue has no direct cure, so prevention matters most. Sindh had the highest estimated dengue incidence of any province in 2022 (45.6 cases per 1,000 people) [1], yet passive banners and ads often fail to change daily habits. A game lets players practise prevention instead of just reading about it. A school game in Peru raised dengue knowledge among 98 students aged 10 to 17 [4].

We surveyed 22 people and interviewed a doctor. 20 of the 22 survey respondents agreed that games help students remember health facts.

## The games

### Dengue Rescue Run

A four-stage game, built with Python and Pygame.

1. **Find the breeding places:** search inside and outside a house and tap whatever holds still water. 8 breeding places are hidden, and a flashcard explains each one.
2. **Nutrition run and boss fight:** run for 60 seconds collecting fluids and foods while dodging mosquitoes, then fight the Mosquito Queen.
3. **Clean up and build a habit:** cover it, empty or clean it, or throw it away, then make a pledge card with 3 habits and a weekly clean-up day.
4. **Protect yourself:** choose clothing and nets, answer 5 true-or-false myth questions, then take a 7-question quiz.

Controls: mouse for most screens, arrow keys or W A S D for the run, Space to shoot, Esc to quit.

### Dengue Dash

A runner-style game, also built with Python and Pygame. Ali runs along 3 lanes while a dengue mosquito chases him. Health decisions appear as gates, and Ali picks an answer by running through a gate in his lane. A correct choice speeds him up and a wrong one slows him down. Survive all 5 days to win.

Controls: Up/Down or W/S to change lane, Space to start or continue, R to restart, Esc to quit.

## How to run

You need Python 3 and Pygame.

```bash
pip install -r requirements.txt
python3 dengue-rescue-run/dengue_rescue_run_final.py
python3 dengue-dash/dengue_dash.py
```

Each game also has a browser version: open `dengue-rescue-run/web/index.html` or `dengue-dash/web/index.html` in any modern browser.

## Project documents

| File | What it is |
| --- | --- |
| `docs/poster.pdf` | Project poster |
| `docs/abstract.pdf` | One-page project abstract |
| `docs/group-presentation-slides.pdf` | Final presentation slides |
| `docs/project-overview.pdf` | Student research brief given to interview participants |
| `docs/research/doctor-interview-questionnaire.pdf` | Questions for the doctor and patient interviews |
| `docs/research/public-and-patient-survey.pdf` | The public survey we ran |

## Team

Habib University, Karachi. Instructor: Javeria Samad.

- Ashish Kumar
- Kausarali Mustafa Cochinwala
- Sahil Kumar

## How we worked

The three of us worked on every part together: the literature research, the doctor interview and survey, the games, the poster and the final presentation.

## References

1. Nasim Z, Reiner RC, Sheikh S, et al. Incidence of dengue fever in Pakistan. PLoS One. 2026;21(7):e0352938.
2. Langerman SD, Ververs M. Micronutrient supplementation and clinical outcomes in patients with dengue fever. Am J Trop Med Hyg. 2021;104(1):45-51.
3. Iqbal NT, Ahmed K, Khalid A, et al. Clinical characteristics and serotype association of dengue and dengue like illness in Pakistan. PLoS Negl Trop Dis. 2025;19(5):e0012978.
4. Lijarza-Ushinahua K, Arteaga-Livias K, Panduro-Correa V, et al. Impact of a digital game-based intervention on dengue knowledge and prevention in students from an endemic region of Peru. IJID Regions. 2026;18:100819.
5. Khan S, Muqtadir J, Abbas SA, et al. Efficacy of human interleukin-11 analogs for treating dengue fever-associated thrombocytopenia: a prospective cohort. Eur J Med Res. 2024;29:492.
