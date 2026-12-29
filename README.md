# AI Meeting Minutes Generator

A Python and Streamlit web application that converts rough, unstructured meeting notes into clear, structured, professional meeting minutes using the Groq API (via the OpenAI-compatible Python SDK).

## Features

- **Structured Meeting Minutes**: Automatically organizes rough notes into five consistent sections:
  1. Meeting Summary
  2. Key Discussion Points
  3. Decisions Made
  4. Action Items (including responsible person and deadline when provided)
  5. Next Meeting
- **No Hallucinated Details**: Instructs the model not to invent missing information and to mark unavailable details as `Not specified`.
- **Selectable Groq Models**: Choose between `openai/gpt-oss-20b` (default), `openai/gpt-oss-120b`, and `qwen/qwen3.8-27b`.
- **Token Usage & Cost Tracking**: Displays input tokens, output tokens, total tokens, and an estimated USD cost based on the selected model's Groq list pricing.
- **Input Validation & Error Handling**: Politely prompts for input when notes are empty and displays clear messages for authentication, permission, model availability, rate-limit/quota, or connection errors.
- **Secure Key Management**: Loads `GROQ_API_KEY` from a local `.env` file via environment variables without hardcoding secrets.

## Technologies Used

- **Python 3**
- **Streamlit** — Interactive web interface
- **OpenAI Python SDK** — Configured with Groq's OpenAI-compatible endpoint (`https://api.groq.com/openai/v1`)
- **python-dotenv** — Loads environment variables from `.env`

## How the Application Works

1. On startup, `app.py` loads `GROQ_API_KEY` from `.env` using `python-dotenv` and initializes a cached `OpenAI` client pointing to `https://api.groq.com/openai/v1`.
2. You select a Groq model from the dropdown and paste your rough meeting notes into the text area.
3. Clicking **Generate Meeting Minutes** validates that the input is non-empty, then sends the notes and a structured system prompt to Groq's Chat Completions API (`client.chat.completions.create`).
4. The generated Markdown minutes are displayed on the page along with token metrics and the estimated API cost.

## Project Structure

```text
ai-meeting-minutes-generator/
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .env.example        # Example environment variable template
├── .gitignore          # Files and directories excluded from Git
└── README.md           # Project documentation
```

## Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/<your-username>/ai-meeting-minutes-generator.git
   cd ai-meeting-minutes-generator
   ```

2. **Create and activate a virtual environment**

   On Windows (PowerShell):

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   On macOS / Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

## Environment Variable Setup

1. Copy `.env.example` to `.env`:

   On Windows (PowerShell):

   ```powershell
   Copy-Item .env.example .env
   ```

   On macOS / Linux:

   ```bash
   cp .env.example .env
   ```

2. Open `.env` and replace `your_groq_api_key_here` with your actual Groq API key from the [Groq Console](https://console.groq.com/):

   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

   > **Note:** Never commit `.env` to Git. It is already listed in `.gitignore`.

## How to Run the Application

With your virtual environment activated, run:

```bash
streamlit run app.py
```

Streamlit will start a local server and open the app in your browser (typically at `http://localhost:8501`).

## Example Input and Output

### Example Input

```text
Product sync on Dec 29. Attendees: Priya, Sam, Alex.
Discussed Q1 onboarding redesign and mobile bug fixes.
Decided to ship onboarding redesign on Jan 15 and freeze new features on Jan 10.
Action items: Priya to update Figma mocks by Jan 3; Sam to fix login timeout by Jan 6.
Next meeting: Jan 5 at 10:00 AM.
```

### Example Output

```markdown
### 1. Meeting Summary
Product sync held on December 29 with Priya, Sam, and Alex to review the Q1 onboarding redesign and mobile bug fixes.

### 2. Key Discussion Points
- Q1 onboarding redesign
- Mobile bug fixes

### 3. Decisions Made
- Ship the onboarding redesign on January 15
- Freeze new features starting January 10

### 4. Action Items
- **Priya:** Update Figma mocks (Deadline: January 3)
- **Sam:** Fix login timeout (Deadline: January 6)

### 5. Next Meeting
January 5 at 10:00 AM
```

## Token Usage and Cost Tracking

After each generation, the app reads the `usage` object returned by the Groq API (`prompt_tokens`, `completion_tokens`, and `total_tokens`) and displays them using three Streamlit metric cards:

- **Input Tokens**
- **Output Tokens**
- **Total Tokens**

Estimated cost in USD is calculated as:

```text
Estimated Cost = (Input Tokens × Input Price per Token) + (Output Tokens × Output Price per Token)
```

Using Groq's standard list pricing per 1M tokens configured in `app.py`:

| Model | Input / 1M Tokens | Output / 1M Tokens |
| :--- | :---: | :---: |
| `openai/gpt-oss-20b` | \$0.17 | \$0.36 |
| `openai/gpt-oss-120b` | \$0.33 | \$0.71 |
| `qwen/qwen3.8-27b` | \$0.80 | \$4.00 |

If the API does not return usage metadata, the app informs the user instead of inventing numbers.

## GitHub Topics

`python` `streamlit` `groq` `groq-api` `openai-sdk` `llm` `ai` `meeting-minutes` `productivity` `nlp`
