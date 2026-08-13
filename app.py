# Import Streamlit
import streamlit as st

# import Ollama client
from ollama import Client
# import base64 to convert the image

# import json
import json

# Connect to Ollama Cloud
# The API key is stored safely in Streamlit Secrets.
try:
    ollama_api_key = st.secrets["OLLAMA_API_KEY"]
    print("OLLAMA_API_KEY found in Streamlit Secrets.", ollama_api_key)
except Exception:
    st.error(
        "OLLAMA_API_KEY was not found. "
        "Add it to .streamlit/secrets.toml."
    )
    st.stop()

client = Client(
    host="https://ollama.com",
    headers={
        "Authorization": f"Bearer {ollama_api_key}"
    }
)
#--------------------------------------------------------------
#title ALSO HOME SCREEN STARTS HERE
#^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^------------------------

st.title("🌿 LeafLogic AI")

#short intro
st.write(
    "Wsp, I'm LeafLogic AI! Upload a photo of a sick "
    "plant leaf and I'll try to find the problem."
)
# photo upload
image = st.file_uploader(
    "Upload smth (leaf photo)",
    type=["jpg", "jpeg", "png"]
)
# Only continue if an image was uploaded
if image:

    # Show the image
    st.image(image, width=400)

    # Analyze button
    if st.button("🔍 Analyze Leaf"):

        # Show loading message
        with st.spinner("Analyzing leaf..."):

#---------------------
#HOME SCREEN ENDS HERE
#^^^^^^^^^^^^^^^^^^^^^

            try:

                # Read the uploaded image as raw bytes.
                # Ollama's Python SDK can send raw image bytes directly.
                image_data = image.getvalue()

                # Tell the AI what to do
                prompt = f"""
You are LeafLogic AI, an intelligent plant health assistant.

Your goal is to help users understand what may be wrong
with their potted houseplant.

Rules:

- Only analyze the uploaded leaf photo.
- Only identify common plant problems.
- These may include overwatering, underwatering, 
fungal infection, or pests.
- Do not identify the plant species.
- Do not diagnose rare or exotic conditions.
- Do not make up symptoms that cannot be seen.
- Give simple and safe treatment instructions.
- Give a confidence score from 0 to 100.
- Return ONLY valid JSON.

Return exactly this format:

{{
    "problem": "",
    "confidence": 0,
    "description": "",
    "treatment": []
}}

If you are unsure about the problem, give a confidence
score below 40.
"""

                # Send the image to an Ollama Cloud vision model.
                # No local model download is required.
                response = client.chat(
                    model="gemma4:31b-cloud",
                    messages=[
                        {
                            "role": "system",
                            "content": prompt
                        },
                        {
                            "role": "user",
                            "content": "Analyze this leaf.",
                            "images": [image_data]
                        }
                    ],
                    stream=False,
                    options={
                        "temperature": 0
                    }
                )

                # Ollama Cloud does not currently support structured-output
                # enforcement, so we ask for JSON in the prompt and clean
                # possible Markdown fences before parsing.
                raw_result = response["message"]["content"].strip()

                if raw_result.startswith("```json"):
                    raw_result = raw_result[7:]
                elif raw_result.startswith("```"):
                    raw_result = raw_result[3:]

                if raw_result.endswith("```"):
                    raw_result = raw_result[:-3]

                raw_result = raw_result.strip()

                # If the model adds a short explanation around the JSON,
                # keep only the JSON object.
                first_brace = raw_result.find("{")
                last_brace = raw_result.rfind("}")

                if first_brace != -1 and last_brace != -1:
                    raw_result = raw_result[first_brace:last_brace + 1]

                result = json.loads(raw_result)

                #get info
                problem = result["problem"]
                confidence = result["confidence"]
                description = result["description"]
                treatment = result["treatment"]

#________________________
#RESULTSS CREEN STARTS
#^^^^^^^^^^^^^^^^^^^^^^^

                #results
                st.divider()
                st.header("🌱 Results")

                # Low confidence
                if confidence < 40:

                    st.error(
                        "Unknown condition. "
                        "Please upload a clearer image."
                    )

                # Medium confidence
                elif confidence < 80:

                    st.warning(
                        " ⚠️Please double-check this result.⚠️"
                    )

                    st.subheader(problem)
                    st.write(description)

                # High confidence
                else:

                    st.success(problem)
                    st.write(description)


                # confidence score
                st.write(
                    f"Confidence: {confidence}%"
                )


                # Show treatment
                st.subheader("🛠️ What to do")

                for step in treatment:
                    st.write("•", step)

##RESULTS SCREEN CODE ENDS
#^^^^^^^^^^^^^^^^^^^^^^^^

#ERROR CODE BEGINS
#🌲🌲🌲+💣➡️💥➡️☢️ + 🪾☠️🪾
            #  errors
            except Exception as mifalta:

                st.error(
                    "⚠️ Something went wrong while analyzing the image."
                )

                st.write("Error details:", mifalta)
                st.info(
                    "Check your internet connection and make sure "
                    "OLLAMA_API_KEY is valid in Streamlit Secrets."
                )


#  disclaimer
st.caption(
    "LeafLogic AI provides general plant-care guidance "
    "and may not always be correct."
)