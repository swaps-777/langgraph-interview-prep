# Interview Prep Planner -- Learn LangGraph Step by Step

A beginner-friendly project to learn the LangGraph framework by building an interview preparation assistant.

This project takes a user's interview situation, runs multiple specialist interview-prep agents in parallel, and generates a personalized prep plan based on urgency and preparedness level.

---

## Understanding LangGraph Through the Tiffin Box Analogy

Before diving into code, let us understand how LangGraph works using the **Tiffin Box** (Indian lunch box) analogy.

A tiffin box has multiple compartments. Imagine a kitchen where 3 cooks prepare different compartments at the same time, a supervisor checks the quality, and then either packs the tiffin or sends it back for fixing.

LangGraph works the same way -- but instead of food, we pass **data (state)** through **nodes (functions)** connected by **edges (arrows)**.

```
    THE TIFFIN BOX ANALOGY FOR LANGGRAPH
    =====================================

    Think of LangGraph as a kitchen assembly line:

    +----------------------------------------------------------+
    |                                                          |
    |   TIFFIN BOX = STATE (Pydantic Model)                   |
    |   The box travels through the kitchen.                   |
    |   Each station fills one compartment.                    |
    |                                                          |
    |   +-------------+  +-------------+  +-------------+     |
    |   | Compartment |  | Compartment |  | Compartment |     |
    |   | technical   |  | behavioral  |  | confidence  |     |
    |   +-------------+  +-------------+  +-------------+     |
    |                                                          |
    +----------------------------------------------------------+

    NODES = Interview prep stations
    EDGES = Conveyor belts connecting stations
    PARALLEL NODES = Multiple specialists working at the same time
    CONDITIONAL EDGE = Decision coach deciding: "Quick prep or deep prep?"

    How data flows:

    [User Interview Situation]              <-- START node
          |
          v
    +----------------+
    | Understand     |                       <-- Node 1
    | Context        |
    +----------------+
          |
     _____|_____________________
    |            |              |
    v            v              v
+-----------+ +------------+ +------------+
| Technical | | Behavioral | | Confidence |      <-- Parallel Nodes
| Specialist| | Specialist | | Specialist |          (Fan-Out)
+-----------+ +------------+ +------------+
    |            |              |
    |____________|______________|
                 |
                 v                             (Fan-In)
        +----------------+
        | Decide Prep    |                    <-- Decision Node
        | Path           |
        +----------------+
                 |
           ______|______
          |             |
     [QUICK]        [DEEP]                    <-- Conditional Edge
          |             |
          v             v
   +-------------+ +-------------+
   | 1-Hour      | | 3-Hour      |
   | Quick Drill | | Deep Plan   |
   +-------------+ +-------------+
          |             |
          v             v
        [END]         [END]


    KEY LANGGRAPH CONCEPTS:
    -----------------------
    1. STATE    = The tiffin box itself (holds all interview prep data)
    2. NODE     = A specialist station (a function that does one thing)
    3. EDGE     = A conveyor belt (connects one node to the next)
    4. PARALLEL = Multiple specialists working at the same time
    5. FAN-IN   = Waiting for all parallel specialists to finish
    6. CONDITIONAL EDGE = A decision node choosing quick or deep prep
```

---

## Our Project: Interview Prep Planner

Now we apply the same pattern to a real use case.

A user types the role they are interviewing for and how prepared they feel.

Example:

```text
I have a senior backend engineer interview tomorrow and I feel underprepared.
```

The graph understands the interview context, runs three specialist nodes in parallel, then generates either a 1-hour quick prep plan or a 3-hour deep prep plan.

```
    INTERVIEW PREP PLANNER -- GRAPH ARCHITECTURE
    =============================================

              +------------------+
              |      START       |
              +--------+---------+
                       |
              +--------v----------------------+
              | understand_interview_context  |
              +--------+----------------------+ 
                       |
                       | User input is analyzed:
                       | - job role
                       | - urgency level
                       | - preparedness level
                       |
          _____________|________________
         |              |               |
         v              v               v
+----------------+ +----------------+ +----------------+
| technical_     | | behavioral_    | | confidence_    |    3 PARALLEL NODES
| specialist     | | specialist     | | specialist     |    (Fan-Out)
|                | |                | |                |
| Suggests       | | Suggests STAR  | | Suggests       |
| technical      | | story prompts  | | confidence     |
| topics         | | and examples   | | habits         |
+----------------+ +----------------+ +----------------+
         |              |               |
         |______________|_______________|
                       |
              +--------v---------+
              | decide_prep_path |                    FAN-IN:
              +--------+---------+                    Waits for all 3 specialists.
                       |                              Reads all suggestions.
                       |                              Decides quick or deep prep.
                 ______|______
                |             |
           [QUICK]        [DEEP]                     CONDITIONAL EDGE:
                |             |                       route_after_decision()
                v             v                       returns "quick" or "deep"
       +----------------+ +----------------+
       | quick_prep_    | | deep_prep_     |
       | plan           | | plan           |
       +-------+--------+ +-------+--------+
               |                  |
               v                  v
             [END]              [END]


    STATE FIELDS (Pydantic Model):
    ==============================
    user_input                --> Input: role and preparedness situation
    job_role                  --> Filled by: understand_interview_context
    urgency_level             --> Filled by: understand_interview_context
    preparedness_level        --> Filled by: understand_interview_context
    technical_suggestion      --> Filled by: technical_specialist
    behavioral_suggestion     --> Filled by: behavioral_specialist
    confidence_suggestion     --> Filled by: confidence_specialist
    needs_deep_prep           --> Filled by: decide_prep_path
    prep_reason               --> Filled by: decide_prep_path
    final_plan                --> Filled by: quick_prep_plan OR deep_prep_plan
    messages                  --> Accumulated by ALL nodes (uses operator.add)
```

---

## How LangGraph State Works

```
    HOW STATE FLOWS THROUGH THE GRAPH
    =================================

    Initial State (before graph runs):
    +-------------------------------------------------------------+
    | user_input: "I have a senior backend engineer interview..." |
    | job_role: ""                                                |
    | urgency_level: ""                                           |
    | preparedness_level: ""                                      |
    | technical_suggestion: ""                                    |
    | behavioral_suggestion: ""                                   |
    | confidence_suggestion: ""                                   |
    | needs_deep_prep: False                                      |
    | final_plan: ""                                              |
    | messages: []                                                |
    +-------------------------------------------------------------+
                    |
                    v
        [understand_interview_context runs]
                    |
                    v
    After understand_interview_context:
    +-------------------------------------------------------------+
    | job_role: "Senior Backend Engineer"                         |
    | urgency_level: "HIGH"                                       |
    | preparedness_level: "UNDERPREPARED"                         |
    | messages: ["[understand_interview_context]..."]             |
    +-------------------------------------------------------------+
                    |
        ____________|____________
       |            |            |
       v            v            v
    [3 parallel specialist nodes run, each fills ONE field]
                    |
                    v
    After parallel nodes:
    +-------------------------------------------------------------+
    | technical_suggestion: "Review APIs, DB design, system..."   |
    | behavioral_suggestion: "Prepare STAR stories on..."         |
    | confidence_suggestion: "Use breathing, grounding..."        |
    | messages: [..., technical, behavioral, confidence messages] |
    +-------------------------------------------------------------+
                    |
                    v
    After decide_prep_path:
    +-------------------------------------------------------------+
    | needs_deep_prep: False                                      |
    | prep_reason: "Interview is tomorrow, so use quick prep."    |
    +-------------------------------------------------------------+
                    |
           [conditional edge]
           needs_deep_prep = False
                    |
                    v
    After quick_prep_plan:
    +-------------------------------------------------------------+
    | final_plan: "QUICK INTERVIEW PREP PLAN - 1 HOUR..."         |
    +-------------------------------------------------------------+
```

---

## Setup and Run

### Prerequisites

- Python 3.10 or higher
- An OpenAI API key

### Steps

```bash
# 1. Create or open your project folder
mkdir LangGraph_Interview_Prep_Assistant
cd LangGraph_Interview_Prep_Assistant

# 2. Create a virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up your API key
copy .env.example .env        # Windows
# OR
cp .env.example .env          # Mac/Linux

# Edit .env and add your OpenAI API key
OPENAI_API_KEY=your_api_key_here

# 5. Run the interview prep planner
python interview_prep_graph.py
```

---

## Requirements File

Create a `requirements.txt` file with:

```text
langgraph
langchain-openai
python-dotenv
pydantic
```

---

## Expected Output

```
============================================================
  INTERVIEW PREP PLANNER
  You said: "I have a senior backend engineer interview tomorrow and I feel underprepared"
============================================================

...graph runs...

============================================================
  YOUR PERSONALIZED INTERVIEW PREP PLAN
============================================================

QUICK INTERVIEW PREP PLAN - 1 HOUR
==================================================

1. Top 3 gaps to focus on
   - Backend fundamentals
   - System design basics
   - STAR story preparation

2. 60-minute schedule
   - 0-15 min: Revise APIs, databases, and scalability basics
   - 15-35 min: Practice one backend design question
   - 35-50 min: Prepare one strong STAR story
   - 50-60 min: Confidence routine and final revision

3. Technical drill
   Design a simple URL shortener or order-processing API.

4. Behavioral drill
   Prepare a STAR answer for: "Tell me about a time you handled a production issue."

5. Confidence routine
   Take 3 slow breaths, sit upright, and remind yourself:
   "I do not need to know everything. I need to think clearly and communicate well."

------------------------------------------------------------
  MESSAGE LOG
------------------------------------------------------------
  [understand_interview_context] role=Senior Backend Engineer, urgency=HIGH, preparedness=UNDERPREPARED
  [technical_specialist] Done
  [behavioral_specialist] Done
  [confidence_specialist] Done
  [decide_prep_path] deep_prep=False
  [quick_prep_plan] Generated 1-hour quick plan
```

---

## Code Walkthrough

| Step | What Happens | File Location |
|------|--------------|---------------|
| 1 | Define `InterviewPrepState` with Pydantic | `interview_prep_graph.py` |
| 2 | Initialize OpenAI LLM | `interview_prep_graph.py` |
| 3 | Define node functions | `interview_prep_graph.py` |
| 4 | Define routing function | `interview_prep_graph.py` |
| 5 | Build graph using nodes and edges | `interview_prep_graph.py` |
| 6 | Compile and run graph | `interview_prep_graph.py` |
| 7 | Print final personalized prep plan | `interview_prep_graph.py` |

---

## Node-by-Node Explanation

### 1. `understand_interview_context`

Reads the user's input and extracts:

- `job_role`
- `urgency_level`
- `preparedness_level`

Example:

```text
Input:
I have a senior backend engineer interview tomorrow and I feel underprepared.

Output:
job_role = Senior Backend Engineer
urgency_level = HIGH
preparedness_level = UNDERPREPARED
```

---

### 2. `technical_specialist`

Suggests technical topics to review for the target role.

For a backend engineer role, it may suggest:

- Data structures and algorithms
- REST APIs
- Database design
- System design basics
- Scalability and caching
- Error handling and observability

---

### 3. `behavioral_specialist`

Suggests role-specific behavioral prompts using the STAR method.

Example prompts:

- Tell me about a time you solved a difficult technical problem.
- Tell me about a time you handled conflict with a teammate.
- Tell me about a time you took ownership of a production issue.
- Tell me about a time you had to learn something quickly.

---

### 4. `confidence_specialist`

Suggests confidence-building habits before the interview.

Example:

- 2-minute breathing exercise
- Positive self-talk
- Grounding routine
- How to handle nervousness during the call
- Final pre-call checklist

---

### 5. `decide_prep_path`

Reads all three specialist outputs and decides whether the user needs:

- `quick_prep_plan`
- `deep_prep_plan`

Decision examples:

| Situation | Route |
|----------|-------|
| Interview is tomorrow and user is underprepared | Quick prep |
| Interview is today | Quick prep |
| Interview is next week and user is underprepared | Deep prep |
| Interview is in a few days and user is moderately prepared | Quick prep |
| User has enough time and wants structured preparation | Deep prep |

---

### 6. `quick_prep_plan`

Generates a **1-hour focused drill**.

Best for:

- Last-minute preparation
- Interview today/tomorrow
- High urgency
- Focusing only on the top 3 gaps

---

### 7. `deep_prep_plan`

Generates a **3-hour structured plan**.

Best for:

- User has enough time
- User feels underprepared
- User needs structured improvement
- Technical + behavioral + confidence preparation

---

## Key Takeaways for Beginners

1. **State is just a data class**  
   Define what data your graph needs using Pydantic fields with defaults.

2. **Nodes are just functions**  
   Each function takes state, does one thing, and returns a dictionary of updated fields.

3. **Parallel is automatic**  
   Add multiple edges from one node to many nodes, and LangGraph runs them in parallel.

4. **Fan-in is simple**  
   Add edges from all parallel nodes into one decision node. LangGraph waits for the required state updates before continuing.

5. **Conditional edges need a routing function**  
   Write a function that returns a string key, then map keys to node names.

6. **The graph is just a flowchart**  
   Define it in code the same way you would draw it on paper.

7. **LLM prompts make nodes intelligent**  
   Instead of hard-coded rules, each node can use an LLM prompt to analyze, suggest, decide, or generate output.

---

## Project Files

```text
LangGraph_Interview_Prep_Assistant/
|
|-- interview_prep_graph.py      Main LangGraph code
|-- README.md                    This file
|-- architecture.md              Architecture explanation
|-- architecture.drawio          Optional visual diagram
|-- requirements.txt             Python dependencies
|-- .env                         API key file, not committed
|-- .env.example                 API key template
|-- .gitignore                   Files/folders ignored by Git
```

---

## Sample Test Inputs

Try these prompts after running the project:

```text
I have a senior backend engineer interview tomorrow and I feel underprepared.
```

```text
I have a product manager interview next week and I feel somewhat prepared.
```

```text
I have an AI automation QA lead interview in 3 days and I am nervous about system design and leadership questions.
```

```text
I have a data engineer interview today and I only have 1 hour to revise.
```

```text
I have an agentic AI engineer interview next week and I need a structured preparation plan.
```

---

## Final Note

This project is designed for learning LangGraph through a practical interview-preparation scenario.

The same pattern can be reused for many real-world assistant workflows:

- Resume improvement assistant
- Career coaching assistant
- Study planner
- Fitness planner
- Technical interview mock evaluator
- Product management interview coach
