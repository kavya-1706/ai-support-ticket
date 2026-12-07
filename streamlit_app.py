import requests
import streamlit as st
import os

# flask app
API_URL=os.getenv(
    "SUPPORT_API_URL", "http://127.0.0.1:5000/assist",)

st.set_page_config(page_title="SBI Card Support Assistant",page_icon="💳",layout="centered",)

st.title("💳 SBI Card Support Assistant")

st.write(
    "Ask a question about SBI Card services. "
    "The AI assistant searches public SBI Card FAQs to suggest an answer."
)

st.caption(
    "Prototype: responses are based on the FAQs collected for this project. "
    "Check the linked official source for current information."
)

# form- request is sent when the button is clicked
with st.form("question_form"):
    question=st.text_area( "Enter your question",  placeholder="Example: How do I replace a lost SBI credit card?", height=120,)
    submitted=st.form_submit_button("Get assistance")

if submitted:
    cleaned_question=question.strip()

    if not cleaned_question:
        st.warning("Please enter a question first.")

    else:
        try:
            with st.spinner("Searching the FAQs and generating a response..."):
                response=requests.post( API_URL,json={"text": cleaned_question},timeout=180,)

                response.raise_for_status()
                result =response.json()

            st.subheader("Suggested answer")
            st.write(result.get("suggested_answer", "No answer was returned."))

            source=result.get("source")
            if source:
                st.markdown(f"**Source:** [{source}]({source})")

            st.divider()

            st.subheader("Ticket analysis")
            if result.get("alert_created"):
                st.warning("A high-priority ticket was added to the simulated support alert queue.")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Category",
                    str(result.get("category", "Not available"))
                    .replace("_", " ")
                    .title(),
                )

            with col2:
                st.metric(
                    "Sentiment",
                    str(result.get("sentiment", "Not available")).title(),
                )

            with col3:
                st.metric(
                    "Priority",
                    str(result.get("priority", "Not available")).title(),
                )

            st.caption(
                "Category, sentiment and priority are automated estimates "
                "and may be incorrect."
            )

            with st.expander("See the FAQ used"):
                st.write(result.get("retrieved_faq", "No FAQ was returned."))

                score = result.get("similarity_score")
                if score is not None:
                    st.caption(
                        f"Retrieval similarity score: {score:.3f}. "
                        "This is not a probability of correctness."
                    )

        except requests.exceptions.ConnectionError:
            st.error(
                "Could not connect to the Flask API. "
                "Make sure `python app.py` is running in another terminal."
            )

        except requests.exceptions.Timeout:
            st.error(
                "The request took too long. "
                "The model may still be loading; please try again."
            )

        except requests.exceptions.HTTPError as error:
            st.error(
                f"The Flask API returned an error: {error}. "
                "Check the Flask terminal for details."
            )

        except requests.exceptions.RequestException as error:
            st.error(f"Could not complete the request: {error}")