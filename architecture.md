# Interview Prep Planner -- Architecture

## How It Works

```
User types interview role + preparedness level
        |
        v
[understand_interview_context] -- extracts role, urgency, preparedness
        |
        +---> [technical_specialist]    \
        |                                |
        +---> [behavioral_specialist]    +--> run in PARALLEL
        |                                |
        +---> [confidence_specialist]   /
        |
        v
[decide_prep_path] -- reads all 3 outputs, decides quick vs deep
        |
        +-- HIGH urgency / last-minute ----------> [quick_prep_plan] --> 1-hour focused drill
        |
        +-- LOW/MEDIUM urgency + underprepared -> [deep_prep_plan]  --> 3-hour structured plan
        |
        v
Final interview prep plan printed to user
```

## Interactive Mode

```
$ python interview_prep_graph.py

  ============================================================
    INTERVIEW PREP PLANNER
  ============================================================

    Tell me your interview role and how prepared you feel.
    Example: I have a senior backend engineer interview tomorrow and I feel underprepared.
    Type 'quit' to exit.

    Interview situation > I have a senior backend engineer interview tomorrow and I feel underprepared
    ...graph runs...
    YOUR PERSONALIZED INTERVIEW PREP PLAN
    ...

    Interview situation > quit
    All the best for your interview. Goodbye!
```

## Graph Structure (Detailed)

```
                    +-------+
                    | START |
                    +---+---+
                        |
                        v
        +---------------+----------------+
        | understand_interview_context   |
        |                                |
        | Extracts:                      |
        |  - job_role                    |
        |  - urgency_level               |
        |    LOW / MEDIUM / HIGH         |
        |  - preparedness_level          |
        |    CONFIDENT / MODERATE /      |
        |    UNDERPREPARED               |
        +---------------+----------------+
                        |
          PARALLEL FAN-OUT (3 edges from one node)
          /              |                \
         v               v                 v
+--------+---------+ +---+-------------+ +--+----------------+
| technical_       | | behavioral_     | | confidence_       |
| specialist       | | specialist      | | specialist        |
|                  | |                 | |                   |
| Suggests key     | | Suggests STAR   | | Suggests mindset, |
| technical topics | | story prompts   | | breathing, and    |
| to review        | | and examples    | | confidence habits |
+--------+---------+ +---+-------------+ +--+----------------+
         \               |                 /
          FAN-IN (all 3 must finish)
                        |
                        v
        +---------------+----------------+
        |       decide_prep_path         |
        |                                |
        | Reads all 3 specialist outputs |
        | Returns JSON:                  |
        | {needs_deep_prep, reason}      |
        +---------------+----------------+
                        |
                CONDITIONAL EDGE
              route_after_decision()
                   /              \
      false       /                \       true
   (quick prep)  /                  \   (deep prep)
                v                    v
+---------------+---------+   +------+----------------+
| quick_prep_plan         |   | deep_prep_plan        |
|                         |   |                       |
| 1-hour focused drill    |   | 3-hour structured     |
| Top 3 gaps only         |   | study plan            |
| Last-minute revision    |   | Timed blocks across   |
|                         |   | technical, behavioral |
|                         |   | and confidence areas  |
+---------------+---------+   +------+----------------+
                \                    /
                 \                  /
                  v                v
                    +------+------+
                    |     END     |
                    +-------------+
```

## State Fields

```
InterviewPrepState
|
|-- user_input                <-- set by user input
|-- job_role                  <-- written by understand_interview_context
|-- urgency_level             <-- written by understand_interview_context
|-- preparedness_level        <-- written by understand_interview_context
|-- technical_suggestion      <-- written by technical_specialist
|-- behavioral_suggestion     <-- written by behavioral_specialist
|-- confidence_suggestion     <-- written by confidence_specialist
|-- needs_deep_prep           <-- written by decide_prep_path
|-- prep_reason               <-- written by decide_prep_path
|-- final_plan                <-- written by quick_prep_plan OR deep_prep_plan
|-- messages                  <-- appended by ALL nodes (operator.add)
```

## LangGraph Concepts Used

| Concept | Where in Code | What It Does |
|---------|---------------|--------------|
| State (Pydantic) | `InterviewPrepState` class | Typed data that flows through every node |
| Nodes | `understand_interview_context`, `technical_specialist`, etc. | Functions that read state, perform one responsibility, and return updates |
| Parallel Execution | 3 edges from `understand_interview_context` | LangGraph runs all specialist nodes simultaneously |
| Fan-In | 3 edges into `decide_prep_path` | Waits for all parallel specialist outputs before making a decision |
| Conditional Edge | `route_after_decision()` | Routes to quick or deep prep based on `needs_deep_prep` |
| Graph Compilation | `graph.compile()` | Turns graph definition into runnable `app` |
| Invocation | `app.invoke({...})` | Runs the graph with initial state |
| Message Accumulation | `Annotated[list, operator.add]` | Allows parallel nodes to append logs without overwriting each other |

## Decision Logic

The decision node chooses between two preparation paths:

| Condition | Route | Reason |
|-----------|-------|--------|
| Interview is today/tomorrow or urgency is HIGH | `quick_prep_plan` | User needs a focused last-minute drill rather than a long study plan |
| User is underprepared but has some time | `deep_prep_plan` | User needs structured improvement across technical, behavioral, and confidence areas |
| User is moderately prepared with limited time | `quick_prep_plan` | Best use of time is to focus on top gaps |
| User has low urgency and wants stronger preparation | `deep_prep_plan` | More time allows deeper practice and review |

## Specialist Node Responsibilities

| Specialist Node | Purpose | Example Output |
|-----------------|---------|----------------|
| `technical_specialist` | Identifies high-probability technical topics for the target role | Data structures, system design, APIs, database concepts, hands-on practice tasks |
| `behavioral_specialist` | Suggests role-specific behavioral questions and STAR prompts | Conflict handling, ownership, leadership, failure, stakeholder management |
| `confidence_specialist` | Suggests habits to reduce nervousness and improve interview confidence | Breathing, self-talk, posture, grounding, pre-call routine |

## Final Output Paths

### Quick Prep Plan

Used when the user has limited time or very high urgency.

```
QUICK INTERVIEW PREP PLAN - 1 HOUR
|
|-- Top 3 gaps to focus on
|-- 60-minute timed schedule
|-- One technical drill
|-- One behavioral STAR story drill
|-- One confidence routine before the call
```

### Deep Prep Plan

Used when the user has enough time and needs structured preparation.

```
DEEP INTERVIEW PREP PLAN - 3 HOURS
|
|-- Technical revision block
|-- Hands-on/system-design/problem-solving block
|-- Behavioral STAR story preparation block
|-- Mock interview/self-review block
|-- Confidence and closing routine
```

## Tech Stack

| Component | Purpose |
|-----------|---------|
| LangGraph | Graph orchestration -- nodes, edges, parallel execution, fan-in, and conditional routing |
| LangChain | OpenAI LLM wrapper using `ChatOpenAI` |
| OpenAI | `gpt-4o-mini` -- fast and cost-effective for demo projects |
| Pydantic | State validation and type safety |
| python-dotenv | Loads `OPENAI_API_KEY` from `.env` |

## File Structure

```
LangGraph_Interview_Prep_Assistant/
|-- interview_prep_graph.py      Main code (graph + interactive loop)
|-- architecture.md              This file
|-- architecture.drawio          Optional visual diagram (open with draw.io extension)
|-- requirements.txt             Project dependencies
|-- .env                         OPENAI_API_KEY (not committed)
|-- .env.example                 Template for .env
|-- .gitignore                   Ignores .env, venv, __pycache__
```

## Example Input and Output Flow

### Example Input

```
I have a senior backend engineer interview tomorrow and I feel underprepared.
```

### Expected Internal Flow

```
understand_interview_context
    job_role = Senior Backend Engineer
    urgency_level = HIGH
    preparedness_level = UNDERPREPARED

technical_specialist
    Suggests backend fundamentals, APIs, databases, system design, scalability

behavioral_specialist
    Suggests STAR stories on ownership, production issues, conflict, leadership

confidence_specialist
    Suggests breathing, grounding, and pre-interview confidence routine

decide_prep_path
    needs_deep_prep = false
    reason = Interview is tomorrow, so a focused 1-hour drill is more useful

quick_prep_plan
    Generates 1-hour focused interview prep plan
```

## Why This Architecture Is Useful

This architecture is useful because it separates the interview preparation problem into focused expert responsibilities:

1. The intake node understands the user's interview context.
2. Specialist nodes independently analyze the same input from different angles.
3. The decision node combines the specialist outputs and chooses the right preparation depth.
4. Conditional routing ensures the final plan matches the user's urgency and preparedness.
5. The final answer is personalized, structured, and practical.
