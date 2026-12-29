
import os
from textwrap import dedent

import streamlit as st
from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    APIStatusError,
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    OpenAI,
    PermissionDeniedError,
    RateLimitError,
)

load_dotenv()

GROQ_BASE_URL = "https://api.groq.com/openai/v1"

# Standard Groq list pricing in USD per 1M tokens for available models.
MODEL_PRICING = {
    "openai/gpt-oss-20b": {"input": 0.17 / 1_000_000, "output": 0.36 / 1_000_000},
    "openai/gpt-oss-120b": {"input": 0.33 / 1_000_000, "output": 0.71 / 1_000_000},
    "qwen/qwen3.8-27b": {"input": 0.80 / 1_000_000, "output": 4.00 / 1_000_000},
}

st.set_page_config(
    page_title="AI Meeting Minutes",
    page_icon="📝",
    layout="centered",
)

st.title("📝 AI Meeting Minutes Generator")
st.write("Turn rough meeting notes into professional meeting minutes.")

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("GROQ_API_KEY not found. Please configure your .env file.")
    st.stop()


@st.cache_resource
def get_groq_client(key: str) -> OpenAI:
    return OpenAI(api_key=key, base_url=GROQ_BASE_URL)


client = get_groq_client(api_key)

selected_model = st.selectbox(
    "Select Groq model",
    options=list(MODEL_PRICING.keys()),
    index=0,
)

notes = st.text_area(
    "Enter your rough meeting notes",
    placeholder="Paste your meeting notes here...",
    height=250,
)

if st.button("Generate Meeting Minutes", type="primary"):
    if not notes.strip():
        st.warning("Please enter some meeting notes first.")
    else:
        try:
            with st.spinner("Generating meeting minutes..."):
                instructions = dedent(
                    """
                    You are a professional meeting secretary.

                    Convert rough meeting notes into clear,
                    structured and professional meeting minutes.

                    Use these sections:
                    1. Meeting Summary
                    2. Key Discussion Points
                    3. Decisions Made
                    4. Action Items (include responsible person
                       and deadline when provided)
                    5. Next Meeting

                    Do not invent missing information.
                    Mark unavailable information as Not specified.
                    """
                ).strip()

                response = client.chat.completions.create(
                    model=selected_model,
                    messages=[
                        {"role": "system", "content": instructions},
                        {"role": "user", "content": notes},
                    ],
                )

            output_text = (
                response.choices[0].message.content
                if response.choices and response.choices[0].message
                else None
            )

            if not output_text:
                st.warning("The AI service returned an empty response. Please try again.")
            else:
                st.success("Meeting minutes generated successfully!")
                st.markdown(output_text)

                st.divider()
                st.subheader("API Usage")

                usage = response.usage
                if usage and usage.prompt_tokens is not None and usage.completion_tokens is not None:
                    input_tokens = usage.prompt_tokens
                    output_tokens = usage.completion_tokens
                    total_tokens = (
                        usage.total_tokens
                        if usage.total_tokens is not None
                        else input_tokens + output_tokens
                    )

                    col1, col2, col3 = st.columns(3)
                    col1.metric("Input Tokens", input_tokens)
                    col2.metric("Output Tokens", output_tokens)
                    col3.metric("Total Tokens", total_tokens)

                    pricing = MODEL_PRICING.get(selected_model)
                    if pricing:
                        cost = (
                            input_tokens * pricing["input"]
                            + output_tokens * pricing["output"]
                        )
                        st.caption(
                            f"Estimated API cost ({selected_model}): ${cost:.6f}"
                        )
                    else:
                        st.caption(
                            f"Pricing unavailable for {selected_model}; estimated cost not calculated."
                        )
                else:
                    st.info("Token usage metadata was not returned by the API.")

        except AuthenticationError:
            st.error(
                "Authentication failed. Please verify that your GROQ_API_KEY "
                "in the .env file is valid."
            )
        except PermissionDeniedError:
            st.error(
                f"Permission denied for model '{selected_model}'. "
                "Your Groq account may not have access to this model."
            )
        except NotFoundError:
            st.error(
                f"Model '{selected_model}' was not found or is unavailable on Groq. "
                "Please select a different model."
            )
        except RateLimitError as exc:
            detail = getattr(exc, "message", None) or str(exc)
            if "quota" in detail.lower() or "credit" in detail.lower() or "billing" in detail.lower():
                st.error(
                    "Groq API quota or billing limit reached. "
                    "Please check your Groq console plan and usage limits."
                )
            else:
                st.error(
                    "Groq API rate limit reached. Please wait a moment and try again."
                )
        except BadRequestError as exc:
            detail = getattr(exc, "message", None) or str(exc)
            st.error(f"Invalid API request: {detail}")
        except APIConnectionError:
            st.error(
                "Could not connect to the Groq API. "
                "Please check your internet connection and try again."
            )
        except APIStatusError as exc:
            st.error(
                f"Groq API returned an error (status {exc.status_code}). "
                "Please try again later."
            )
        except Exception:
            st.error(
                "An unexpected error occurred while generating meeting minutes. "
                "Please try again."
            )
